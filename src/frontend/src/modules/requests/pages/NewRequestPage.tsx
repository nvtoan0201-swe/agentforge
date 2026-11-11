import { zodResolver } from "@hookform/resolvers/zod";
import { ArrowRight, FileText } from "lucide-react";
import { useEffect, useRef, useState, type KeyboardEvent } from "react";
import { useForm } from "react-hook-form";
import { useNavigate } from "react-router";

import { isApiError } from "@/shared/api/errors";
import { useAuth } from "@/shared/auth/AuthProvider";
import { applyServerErrors } from "@/shared/lib/forms";
import { cn } from "@/shared/lib/utils";
import { Badge, FormError, FoxStack, Page, ScreenHeader, toast, type FoxMood } from "@/shared/ui";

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
  briefFormSchema,
  briefFormValues,
  briefUpdateBody,
  defaultDeadline,
  descriptionFormSchema,
  EMPTY_BRIEF,
  tomorrowIso,
  type BriefFormValues,
} from "../schemas";
import "./new-request.css";

function messageFor(error: unknown): string {
  return isApiError(error)
    ? error.message
    : "We could not reach the AI service. Check your connection and try again.";
}

type Phase = "describe" | "answer" | "brief";

/**
 * The request is written as a chat: the client describes the need, the AI asks its follow-up
 * questions one by one, then the brief appears on the right to edit and publish.
 */
export function NewRequestPage() {
  const navigate = useNavigate();
  const { user } = useAuth();
  const firstName = user?.displayName.split(/\s+/)[0];

  const [phase, setPhase] = useState<Phase>("describe");
  const [created, setCreated] = useState<RequestRecord | null>(null);
  const [answers, setAnswers] = useState<string[]>([]);
  const [text, setText] = useState("");
  const [inputError, setInputError] = useState<string | null>(null);
  const [aiError, setAiError] = useState<{ message: string; retry: () => void } | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);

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
  const asking = createRequest.isPending || cancelDraft.isPending;
  const drafting = answerQuestions.isPending;
  const saving = updateRequest.isPending || publishRequest.isPending;

  const questions = created?.followUp ?? [];
  const current = phase === "answer" ? questions[answers.length] : undefined;
  const inputLabel = phase === "describe" ? "Your need" : (current?.question ?? "Message");

  const scroller = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const el = scroller.current;
    if (el) el.scrollTop = el.scrollHeight;
  }, [answers.length, phase, asking, drafting, aiError, created]);

  function sendDescription(description: string) {
    const parsed = descriptionFormSchema.safeParse({ description });
    if (!parsed.success) {
      setInputError(parsed.error.issues[0]?.message ?? "Describe your need.");
      return;
    }
    setInputError(null);
    setAiError(null);
    const value = parsed.data.description;
    if (created && value === created.description) {
      setText("");
      setPhase(created.brief && answers.length >= questions.length ? "brief" : "answer");
      return;
    }
    const createDraft = () =>
      createRequest.mutate(value, {
        onSuccess: (request) => {
          setCreated(request);
          setAnswers([]);
          setText("");
          setPhase("answer");
        },
        onError: (error) =>
          setAiError({ message: messageFor(error), retry: () => sendDescription(value) }),
      });
    if (!created) {
      createDraft();
      return;
    }
    // The description changed: the old draft's questions no longer apply, so cancel it instead
    // of leaving an orphan draft behind.
    cancelDraft.mutate(undefined, {
      onSuccess: () => {
        setCreated(null);
        createDraft();
      },
      onError: (error) =>
        setAiError({ message: messageFor(error), retry: () => sendDescription(value) }),
    });
  }

  function submitAnswers(all: string[]) {
    if (!created) return;
    setAiError(null);
    answerQuestions.mutate(all, {
      onSuccess: (request) => {
        setCreated(request);
        briefForm.reset(briefFormValues(request));
        setPhase("brief");
      },
      onError: (error) =>
        setAiError({ message: messageFor(error), retry: () => submitAnswers(all) }),
    });
  }

  function sendAnswer(answer: string) {
    const value = answer.trim();
    if (!value) {
      setInputError("Answer this question.");
      return;
    }
    if (value.length > 1000) {
      setInputError("Use at most 1,000 characters.");
      return;
    }
    setInputError(null);
    const next = [...answers, value];
    setAnswers(next);
    setText("");
    if (next.length >= questions.length) submitAnswers(next);
  }

  function send() {
    if (asking || drafting) return;
    if (phase === "describe") sendDescription(text);
    else if (phase === "answer") sendAnswer(text);
  }

  function editDescription() {
    setText(created?.description ?? "");
    setPhase("describe");
  }

  function onKey(e: KeyboardEvent<HTMLTextAreaElement>) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      send();
    }
  }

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
      onSuccess: () =>
        publishRequest.mutate(undefined, {
          onSuccess: (request) => {
            toast.success("Request published");
            navigate(`/requests/${request.id}`);
          },
          onError: handleActionError,
        }),
      onError: handleActionError,
    });
  });

  const step = phase === "describe" ? 1 : phase === "answer" ? 2 : 3;
  const mood: FoxMood = aiError
    ? "oops"
    : asking || drafting
      ? "thinking"
      : phase === "brief"
        ? "happy"
        : phase === "answer"
          ? "waiting"
          : "idle";
  const showDescription = created && phase !== "describe";

  return (
    <Page>
      <ScreenHeader title="New request" />
      <div className="nrw">
        <section className="nr-chat card" aria-label="Chat with the AI">
          <div className="nr-h">
            <FoxStack mood={mood} fh={44} />
            <b>New request</b>
            <Badge kind={step === 3 ? "ok" : "wait"}>
              {step === 3 ? "Brief ready" : `Step ${step} of 3`}
            </Badge>
          </div>

          <div className="nr-m" ref={scroller} role="log" aria-live="polite">
            <div className="bub a">
              Hi{firstName ? ` ${firstName}` : ""}! What should your agent do for your business?
            </div>
            {showDescription && (
              <div className="bub u">
                {created.description}
                {!drafting && (
                  <button type="button" className="edit" onClick={editDescription}>
                    Edit
                  </button>
                )}
              </div>
            )}
            {showDescription &&
              questions.map((q, i) =>
                i <= answers.length ? (
                  <QuestionPair
                    key={`${q.question}-${i}`}
                    question={q.question}
                    answer={answers[i]}
                  />
                ) : null,
              )}
            {asking && (
              <div className="bub a" role="status">
                <span className="dots3" aria-hidden>
                  <i />
                  <i />
                  <i />
                </span>{" "}
                <span className="sr-only">Asking the AI for follow-up questions...</span>
              </div>
            )}
            {drafting && (
              <div className="bub a" role="status">
                <span className="dots3" aria-hidden>
                  <i />
                  <i />
                  <i />
                </span>{" "}
                Drafting your brief...
              </div>
            )}
            {aiError && (
              <div className="bub a err" role="alert">
                <b>The AI could not finish</b>
                <div>{aiError.message}</div>
                <button
                  type="button"
                  className="btn btn-sec"
                  style={{ height: 32, marginTop: 10 }}
                  onClick={aiError.retry}
                >
                  Try again
                </button>
              </div>
            )}
            {phase === "brief" && !drafting && (
              <div className="bub a">Your brief is ready. Check it on the right, then publish.</div>
            )}
          </div>

          {phase !== "brief" && (
            <>
              <div className="nr-in">
                <textarea
                  aria-label={inputLabel}
                  rows={1}
                  maxLength={phase === "describe" ? 5000 : 1000}
                  placeholder={
                    phase === "describe" ? "Describe it in your own words…" : "Type your answer…"
                  }
                  value={text}
                  disabled={drafting}
                  onChange={(e) => setText(e.target.value)}
                  onKeyDown={onKey}
                />
                <button
                  type="button"
                  className={cn("nr-s", text.trim() && !asking && !drafting && "on")}
                  aria-label="Send"
                  disabled={asking || drafting}
                  onClick={send}
                >
                  <ArrowRight aria-hidden width={18} height={18} strokeWidth={2.4} />
                </button>
              </div>
              {inputError ? (
                <p className="nr-err" role="alert">
                  {inputError}
                </p>
              ) : (
                phase === "describe" && (
                  <p className="nr-hint">
                    Say what the agent should answer and who will use it. Enter to send.
                  </p>
                )
              )}
            </>
          )}
        </section>

        <aside className="card pad nr-b" aria-label="Brief">
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <h2 className="st-t">Brief</h2>
            {phase === "brief" ? (
              <Badge kind="ok">Ready to publish</Badge>
            ) : drafting ? (
              <Badge kind="hold">Drafting</Badge>
            ) : (
              <Badge kind="wait">Waiting for you</Badge>
            )}
          </div>

          {phase === "brief" ? (
            <form
              className="flex flex-col gap-4 pt-3"
              onSubmit={(e) => {
                e.preventDefault();
                void publish();
              }}
            >
              {actionError && <FormError errors={[actionError]} />}
              <RequestBriefFields form={briefForm} />
              <div className="flex flex-wrap justify-end gap-2 pt-1">
                <button
                  type="button"
                  className="btn btn-sec"
                  disabled={saving}
                  onClick={() => void saveDraft()}
                >
                  Save draft
                </button>
                <button type="submit" className="btn btn-primary" disabled={saving}>
                  Publish request
                </button>
              </div>
            </form>
          ) : (
            <>
              <div className="kv" style={{ flexDirection: "column", alignItems: "flex-start" }}>
                <span>Goal</span>
                <b style={{ fontWeight: 500, color: created ? undefined : "#a8a29e" }}>
                  {created ? created.description : "Appears after your first message."}
                </b>
              </div>
              {questions.map((q, i) => (
                <div
                  key={`${q.question}-${i}`}
                  className="kv"
                  style={{ flexDirection: "column", alignItems: "flex-start" }}
                >
                  <span>{q.question}</span>
                  <b style={{ fontWeight: 500, color: answers[i] ? undefined : "#a8a29e" }}>
                    {answers[i] ?? "Waiting for your answer"}
                  </b>
                </div>
              ))}
              <div className="kv" style={{ flexDirection: "column", alignItems: "flex-start" }}>
                <span>Documents</span>
                <span className="fact">
                  <FileText aria-hidden width={14} height={14} />
                  You add them after hiring
                </span>
              </div>
            </>
          )}
        </aside>
      </div>
    </Page>
  );
}

function QuestionPair({ question, answer }: { question: string; answer?: string }) {
  return (
    <>
      <div className="bub a">{question}</div>
      {answer !== undefined && <div className="bub u">{answer}</div>}
    </>
  );
}
