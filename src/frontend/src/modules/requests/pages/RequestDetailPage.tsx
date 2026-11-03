import { zodResolver } from "@hookform/resolvers/zod";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { Link, useParams } from "react-router";

import { isApiError } from "@/shared/api/errors";
import type { components } from "@/shared/api/schema";
import { useAuth } from "@/shared/auth/AuthProvider";
import { formatDate, formatDateTime } from "@/shared/lib/dates";
import { applyServerErrors } from "@/shared/lib/forms";
import {
  Button,
  Card,
  ConfirmDialog,
  Detail,
  DetailSection,
  EmptyState,
  ErrorState,
  Form,
  FormError,
  FormSection,
  MoneyText,
  Page,
  PageHeader,
  Spinner,
  toast,
} from "@/shared/ui";

import {
  useCancelRequest,
  usePublishRequest,
  useRequest,
  useUpdateRequest,
} from "../api";
import { RequestBriefFields } from "../components/RequestBriefFields";
import { briefFormSchema, defaultDeadline, type BriefFormValues } from "../schemas";

export function RequestDetailPage() {
  const { id = "" } = useParams<{ id: string }>();
  const { user } = useAuth();
  const query = useRequest(id);
  const publish = usePublishRequest(id);
  const cancel = useCancelRequest(id);
  const update = useUpdateRequest(id);
  const [editing, setEditing] = useState(false);
  const [cancelOpen, setCancelOpen] = useState(false);
  const [actionError, setActionError] = useState<string | null>(null);

  const editForm = useForm<BriefFormValues>({
    resolver: zodResolver(briefFormSchema),
    defaultValues: {
      title: "",
      brief: {
        goal: "",
        requiredDocuments: [],
        sampleQuestions: [],
        scope: "",
        outOfScope: [],
      },
      budgetCents: null,
      deadline: defaultDeadline(),
    },
  });

  const request = query.data;
  if (query.isPending) {
    return (
      <Page>
        <Spinner size="lg" label="Loading the request..." />
      </Page>
    );
  }

  if (query.isError || !request) {
    const notFound = isApiError(query.error) && query.error.code === "NOT_FOUND";
    return (
      <Page>
        <ErrorState
          title={notFound ? "Request not found" : "We could not load the request"}
          description={
            notFound
              ? "This request does not exist, or you do not have access to it."
              : "Check your connection and try again."
          }
          traceId={isApiError(query.error) ? (query.error.traceId ?? undefined) : undefined}
          onRetry={() => void query.refetch()}
        />
      </Page>
    );
  }

  const isOwner = user?.role === "CLIENT" && user.id === request.client.id;
  const isBuilder = user?.role === "BUILDER";
  const canEdit = isOwner && request.status === "DRAFT";
  const canPublish = canEdit;
  const canCancel = isOwner && (request.status === "DRAFT" || request.status === "PUBLISHED");

  function startEditing() {
    if (!request) return;
    editForm.reset({
      title: request.title ?? "",
      brief: request.brief ?? {
        goal: "",
        requiredDocuments: [],
        sampleQuestions: [],
        scope: "",
        outOfScope: [],
      },
      budgetCents: request.budgetCents,
      deadline: request.deadline ?? defaultDeadline(),
    });
    setActionError(null);
    setEditing(true);
  }

  function requestBody(values: BriefFormValues) {
    const body: components["schemas"]["RequestUpdate"] = { brief: values.brief };
    if (values.title.trim()) body.title = values.title.trim();
    if (values.budgetCents !== null) body.budgetCents = values.budgetCents;
    if (values.deadline) body.deadline = values.deadline;
    return body;
  }

  function handleActionError(error: unknown) {
    if (!applyServerErrors(editForm, error)) {
      setActionError(
        isApiError(error) ? error.message : "Something went wrong. Please try again.",
      );
    }
  }

  const saveEdit = editForm.handleSubmit((values) => {
    setActionError(null);
    update.mutate(requestBody(values), {
      onSuccess: () => {
        setEditing(false);
        toast.success("Draft saved");
      },
      onError: handleActionError,
    });
  });

  function publishRequest() {
    setActionError(null);
    publish.mutate(undefined, {
      onSuccess: () => toast.success("Request published"),
      onError: handleActionError,
    });
  }

  function cancelRequest() {
    setActionError(null);
    cancel.mutate(undefined, {
      onSuccess: () => {
        setCancelOpen(false);
        toast.success("Request cancelled");
      },
      onError: (error) => {
        setCancelOpen(false);
        handleActionError(error);
      },
    });
  }

  const pending = publish.isPending || cancel.isPending || update.isPending;

  return (
    <Page>
      <PageHeader
        title={request.title ?? "Draft request"}
        description={`Posted by ${request.client.displayName}`}
        status={request.status}
        breadcrumb={[
          <Link key="requests" to="/requests">
            {isBuilder ? "Browse requests" : "My requests"}
          </Link>,
          request.title ?? "Draft request",
        ]}
        actions={
          <>
            {canEdit && (
              <Button variant="secondary" onClick={editing ? () => setEditing(false) : startEditing}>
                {editing ? "Stop editing" : "Edit draft"}
              </Button>
            )}
            {canPublish && !editing && (
              <Button disabled={pending} onClick={publishRequest}>
                Publish request
              </Button>
            )}
            {canCancel && (
              <Button variant="danger" disabled={pending} onClick={() => setCancelOpen(true)}>
                Cancel request
              </Button>
            )}
            {isBuilder && request.status === "PUBLISHED" && (
              <Button asChild>
                <Link to={`/requests/${request.id}/propose`}>Send proposal</Link>
              </Button>
            )}
          </>
        }
      />

      {actionError && <FormError errors={[actionError]} />}

      {editing ? (
        <Form
          onSubmit={saveEdit}
          actions={
            <>
              <Button variant="secondary" disabled={pending} onClick={() => setEditing(false)}>
                Discard changes
              </Button>
              <Button type="submit" disabled={pending}>
                Save draft
              </Button>
            </>
          }
        >
          <FormSection
            title="Edit draft"
            description="A published request cannot be edited. Cancel it and create a new one instead."
          >
            <RequestBriefFields form={editForm} />
          </FormSection>
        </Form>
      ) : (
        <Detail
          facts={[
            {
              label: "Budget",
              value:
                request.budgetCents !== null ? (
                  <MoneyText cents={request.budgetCents} />
                ) : (
                  "Not set"
                ),
            },
            {
              label: "Deadline",
              value: request.deadline ? formatDate(request.deadline) : "Not set",
            },
            { label: "Proposals", value: request.proposalCount },
            {
              label: "Published",
              value: request.publishedAt ? formatDateTime(request.publishedAt) : "Not published",
            },
            { label: "Created", value: formatDateTime(request.createdAt) },
          ]}
          aside={
            <Card title="Next step">
              {request.status === "DRAFT" && isOwner && (
                <p className="text-body text-ink-muted">
                  Review the brief, set a budget and a deadline, then publish the request so
                  builders can send proposals.
                </p>
              )}
              {request.status === "PUBLISHED" && isOwner && (
                <p className="text-body text-ink-muted">
                  Builders can now read this brief and send proposals. Compare them when they
                  arrive.
                </p>
              )}
              {isBuilder && request.status === "PUBLISHED" && (
                <p className="text-body text-ink-muted">
                  This request fits your skills? Send a proposal with your price and estimated
                  delivery time.
                </p>
              )}
              {request.status === "ASSIGNED" && (
                <p className="text-body text-ink-muted">
                  A builder has been selected and is working on this request.
                </p>
              )}
              {request.status === "CANCELLED" && (
                <p className="text-body text-ink-muted">This request is closed.</p>
              )}
            </Card>
          }
        >
          <DetailSection title="Your need">
            <p className="whitespace-pre-wrap text-body text-ink">{request.description}</p>
          </DetailSection>

          <DetailSection title="Follow-up questions">
            <ol className="flex flex-col gap-3">
              {request.followUp.map((item, index) => (
                <li key={`${item.question}-${index}`} className="flex flex-col gap-1">
                  <p className="text-body font-medium text-ink">{item.question}</p>
                  <p className="text-body text-ink-muted">
                    {item.answer ?? "Not answered yet."}
                  </p>
                </li>
              ))}
            </ol>
          </DetailSection>

          <DetailSection title="Project brief">
            {request.brief ? (
              <div className="flex flex-col gap-4">
                <BriefText title="Goal" text={request.brief.goal} />
                <BriefText title="Scope" text={request.brief.scope} />
                <BriefList title="Documents to prepare" items={request.brief.requiredDocuments} />
                <BriefList title="Sample questions" items={request.brief.sampleQuestions} />
                <BriefList title="Out of scope" items={request.brief.outOfScope} />
              </div>
            ) : (
              <EmptyState
                title="No brief yet"
                description="Answer the follow-up questions in the wizard to generate the brief."
              />
            )}
          </DetailSection>
        </Detail>
      )}

      <ConfirmDialog
        open={cancelOpen}
        onOpenChange={setCancelOpen}
        title="Cancel this request?"
        description={
          <p>
            Open proposals will be rejected. You cannot reopen this request; create a new one if
            you still need a builder.
          </p>
        }
        confirmLabel="Cancel request"
        cancelLabel="Keep request"
        pending={cancel.isPending}
        onConfirm={cancelRequest}
      />
    </Page>
  );
}

function BriefText({ title, text }: { title: string; text: string }) {
  return (
    <div className="flex flex-col gap-1">
      <h3 className="text-label text-ink">{title}</h3>
      <p className="whitespace-pre-wrap text-body text-ink-muted">{text}</p>
    </div>
  );
}

function BriefList({ title, items }: { title: string; items: string[] }) {
  return (
    <div className="flex flex-col gap-1">
      <h3 className="text-label text-ink">{title}</h3>
      {items.length > 0 ? (
        <ul className="list-disc pl-5 text-body text-ink-muted">
          {items.map((item) => (
            <li key={item}>{item}</li>
          ))}
        </ul>
      ) : (
        <p className="text-body text-ink-muted">None</p>
      )}
    </div>
  );
}
