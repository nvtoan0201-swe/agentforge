import { zodResolver } from "@hookform/resolvers/zod";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { useNavigate } from "react-router";

import { isApiError } from "@/shared/api/errors";
import { applyServerErrors } from "@/shared/lib/forms";
import { Button, FormError, Page, PageHeader, Spinner, TextArea, toast, Wizard } from "@/shared/ui";

import {
  useAnswerQuestions,
  useCancelRequest,
  useCreateRequest,
  usePublishRequest,
  useUpdateRequest,
  type RequestRecord,
} from "../api";
import { RequestBriefFields } from "../components/RequestBriefFields";
import {
  answersFormSchema,
  briefFormSchema,
  briefFormValues,
  briefUpdateBody,
  defaultDeadline,
  EMPTY_BRIEF,
  descriptionFormSchema,
  tomorrowIso,
  type AnswersFormValues,
  type BriefFormValues,
  type DescriptionFormValues,
} from "../schemas";

const STEPS = [
  { id: "describe", label: "Describe your need" },
  { id: "questions", label: "Answer questions" },
  { id: "brief", label: "Review the brief" },
];

function messageFor(error: unknown): string {
  return isApiError(error)
    ? error.message
    : "We could not reach the AI service. Check your connection and try again.";
}

function sameAnswers(request: RequestRecord, answers: string[]): boolean {
  return (
    request.brief !== null &&
    request.followUp.length === answers.length &&
    request.followUp.every((item, index) => item.answer === answers[index]?.trim())
  );
}

export function NewRequestPage() {
  const navigate = useNavigate();
  const [step, setStep] = useState(0);
  const [created, setCreated] = useState<RequestRecord | null>(null);
  const [aiError, setAiError] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);

  const descriptionForm = useForm<DescriptionFormValues>({
    resolver: zodResolver(descriptionFormSchema),
    defaultValues: { description: "" },
  });
  const answersForm = useForm<AnswersFormValues>({
    resolver: zodResolver(answersFormSchema),
    defaultValues: { answers: [] },
  });
  const briefForm = useForm<BriefFormValues>({
    resolver: zodResolver(briefFormSchema),
    defaultValues: {
      title: "",
      brief: EMPTY_BRIEF,
      budgetCents: null,
      deadline: defaultDeadline(),
    },
  });

  const createRequest = useCreateRequest();
  const cancelDraft = useCancelRequest(created?.id ?? "");
  const answerQuestions = useAnswerQuestions(created?.id ?? "");
  const updateRequest = useUpdateRequest(created?.id ?? "");
  const publishRequest = usePublishRequest(created?.id ?? "");
  const pending =
    createRequest.isPending ||
    cancelDraft.isPending ||
    answerQuestions.isPending ||
    updateRequest.isPending ||
    publishRequest.isPending;

  const submitDescription = descriptionForm.handleSubmit(({ description }) => {
    setAiError(null);
    if (created && description === created.description) {
      setStep(1);
      return;
    }
    const createDraft = () =>
      createRequest.mutate(description, {
        onSuccess: (request) => {
          setCreated(request);
          answersForm.reset({ answers: request.followUp.map(() => "") });
          setStep(1);
        },
        onError: (error) => setAiError(messageFor(error)),
      });
    if (!created) {
      createDraft();
      return;
    }
    // The description changed: the old draft's questions no longer apply, so cancel it instead of
    // leaving an orphan draft behind.
    cancelDraft.mutate(undefined, {
      onSuccess: () => {
        setCreated(null);
        createDraft();
      },
      onError: (error) => setAiError(messageFor(error)),
    });
  });

  const submitAnswers = answersForm.handleSubmit(({ answers }) => {
    if (!created) {
      setStep(0);
      return;
    }
    setAiError(null);
    if (sameAnswers(created, answers)) {
      // Nothing changed since the brief was generated; keep the client's edits.
      setStep(2);
      return;
    }
    answerQuestions.mutate(answers, {
      onSuccess: (request) => {
        setCreated(request);
        briefForm.reset(briefFormValues(request));
        setStep(2);
      },
      onError: (error) => setAiError(messageFor(error)),
    });
  });

  function handleActionError(error: unknown) {
    if (!applyServerErrors(briefForm, error)) {
      setActionError(isApiError(error) ? error.message : messageFor(error));
    }
  }

  const saveDraft = briefForm.handleSubmit((values) => {
    if (!created) return;
    setActionError(null);
    updateRequest.mutate(briefUpdateBody(values), {
      onSuccess: () => toast.success("Draft saved"),
      onError: handleActionError,
    });
  });

  const publish = briefForm.handleSubmit((values) => {
    if (!created) return;
    setActionError(null);
    briefForm.clearErrors();
    let valid = true;
    if (!values.title.trim()) {
      briefForm.setError("title", { message: "Add a title before publishing." });
      valid = false;
    }
    if (values.budgetCents === null) {
      briefForm.setError("budgetCents", { message: "Enter a budget before publishing." });
      valid = false;
    }
    if (!values.deadline) {
      briefForm.setError("deadline", { message: "Choose a deadline before publishing." });
      valid = false;
    } else if (values.deadline < tomorrowIso()) {
      briefForm.setError("deadline", { message: "Choose tomorrow or a later date." });
      valid = false;
    }
    if (!valid) return;

    updateRequest.mutate(briefUpdateBody(values), {
      onSuccess: () => {
        publishRequest.mutate(undefined, {
          onSuccess: (request) => {
            toast.success("Request published");
            navigate(`/requests/${request.id}`);
          },
          onError: handleActionError,
        });
      },
      onError: handleActionError,
    });
  });

  return (
    <Page width="narrow">
      <PageHeader
        title="Describe your need"
        description="Tell us what you want an AI agent to do. The AI asks a few questions, then turns your answers into a project brief."
      />
      <Wizard
        steps={STEPS}
        current={step}
        onNext={step === 0 ? submitDescription : step === 1 ? submitAnswers : publish}
        onBack={step > 0 ? () => setStep(step - 1) : undefined}
        onCancel={() => navigate("/requests")}
        finishLabel="Publish request"
        pending={pending}
      >
        {step === 0 && (
          <>
            {aiError && <AskAgainError message={aiError} onRetry={submitDescription} />}
            <TextArea
              label="Your need"
              help="Describe the problem, who will use the agent, and what it should answer."
              maxLength={5000}
              rows={8}
              error={descriptionForm.formState.errors.description?.message}
              {...descriptionForm.register("description")}
            />
            {createRequest.isPending && (
              <Spinner label="Asking the AI for follow-up questions..." />
            )}
          </>
        )}

        {step === 1 && (
          <>
            {aiError && <AskAgainError message={aiError} onRetry={submitAnswers} />}
            {created?.followUp.map((item, index) => (
              <TextArea
                key={`${item.question}-${index}`}
                label={item.question}
                rows={3}
                maxLength={1000}
                error={answersForm.formState.errors.answers?.[index]?.message}
                {...answersForm.register(`answers.${index}` as const)}
              />
            ))}
            {answerQuestions.isPending && <Spinner label="Drafting your brief..." />}
          </>
        )}

        {step === 2 && (
          <>
            {actionError && <FormError errors={[actionError]} />}
            <RequestBriefFields form={briefForm} />
            <div className="flex justify-end">
              <Button variant="secondary" disabled={pending} onClick={() => void saveDraft()}>
                Save draft
              </Button>
            </div>
          </>
        )}
      </Wizard>
    </Page>
  );
}

function AskAgainError({ message, onRetry }: { message: string; onRetry: () => void }) {
  return (
    <div className="flex flex-col items-start gap-2">
      <FormError title="The AI could not finish" errors={[message]} />
      <Button variant="secondary" size="sm" onClick={onRetry}>
        Try again
      </Button>
    </div>
  );
}
