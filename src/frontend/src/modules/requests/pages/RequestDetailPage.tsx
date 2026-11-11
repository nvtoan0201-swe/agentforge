import { zodResolver } from "@hookform/resolvers/zod";
import { CalendarDays, FilePlus2, Pencil, Send, Users, Wallet } from "lucide-react";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { Link, useParams } from "react-router";

import { isApiError, traceIdOf } from "@/shared/api/errors";
import { useAuth } from "@/shared/auth/AuthProvider";
import { formatShortDate } from "@/shared/lib/dates";
import { applyServerErrors } from "@/shared/lib/forms";
import {
  Button,
  ConfirmDialog,
  EmptyState,
  ErrorState,
  FactPill,
  Form,
  FormError,
  FormSection,
  Page,
  ScreenHeader,
  Spinner,
  StatusPill,
  Tip,
  dollars,
  shortNameOf,
  toast,
  Avatar,
} from "@/shared/ui";

import {
  useCancelRequest,
  usePublishRequest,
  useRequest,
  useRequestProposals,
  useUpdateRequest,
} from "../api";
import { RequestBriefFields } from "../components/RequestBriefFields";
import {
  briefFormSchema,
  briefFormValues,
  briefUpdateBody,
  defaultDeadline,
  EMPTY_BRIEF,
  type BriefFormValues,
} from "../schemas";
import "./request-detail.css";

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
      brief: EMPTY_BRIEF,
      budgetCents: null,
      deadline: defaultDeadline(),
    },
  });

  const request = query.data;
  const isOwnerEarly = user?.role === "CLIENT" && request?.client.id === user.id;
  const proposals = useRequestProposals(
    id,
    Boolean(request && isOwnerEarly && request.status !== "DRAFT" && request.proposalCount > 0),
  );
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
          traceId={traceIdOf(query.error)}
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
  const canCompare = (isOwner || user?.role === "ADMIN") && request.status !== "DRAFT";

  function startEditing() {
    if (!request) return;
    editForm.reset(briefFormValues(request));
    setActionError(null);
    setEditing(true);
  }

  function handleActionError(error: unknown) {
    if (!applyServerErrors(editForm, error)) {
      setActionError(isApiError(error) ? error.message : "Something went wrong. Please try again.");
    }
  }

  const saveEdit = editForm.handleSubmit((values) => {
    setActionError(null);
    update.mutate(briefUpdateBody(values), {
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

  const title = request.title ?? "Draft request";
  const STATUS_WORDS = {
    DRAFT: "Draft",
    PUBLISHED: "Published",
    ASSIGNED: "Builder hired",
    CANCELLED: "Cancelled",
  } as const;

  return (
    <Page>
      <ScreenHeader
        above={
          <nav aria-label="Breadcrumb" className="crumb2">
            <Link to="/requests">{isBuilder ? "Find work" : "My requests"}</Link>
            <span aria-hidden>/</span>
            <b aria-current="page">{title}</b>
          </nav>
        }
        title={title}
        facts={
          <>
            <StatusPill status={request.status}>{STATUS_WORDS[request.status]}</StatusPill>
            {request.deadline && (
              <FactPill icon={CalendarDays}>Due {formatShortDate(request.deadline)}</FactPill>
            )}
            {request.budgetCents !== null && (
              <FactPill icon={Wallet}>{dollars(request.budgetCents)} budget</FactPill>
            )}
            {!isOwner && <FactPill icon={Users}>{request.client.displayName}</FactPill>}
          </>
        }
        tip={
          request.status === "PUBLISHED" && isOwner ? (
            request.proposalCount > 0 ? (
              <Tip mood="happy">
                <b>
                  {request.proposalCount} {request.proposalCount === 1 ? "builder" : "builders"}
                </b>{" "}
                sent a proposal. Compare them side by side.
              </Tip>
            ) : (
              <Tip mood="waiting">
                Builders usually reply <b>within a day</b>.
              </Tip>
            )
          ) : request.status === "DRAFT" && isOwner ? (
            <Tip mood="idle">
              Set a <b>budget and a deadline</b>, then publish.
            </Tip>
          ) : undefined
        }
        actions={
          <>
            {canEdit && (
              <button
                type="button"
                className="btn btn-sec"
                onClick={editing ? () => setEditing(false) : startEditing}
              >
                <Pencil aria-hidden width={15} height={15} />
                {editing ? "Stop editing" : "Edit brief"}
              </button>
            )}
            {canCancel && (
              <button
                type="button"
                className="btn btn-sec"
                disabled={pending}
                onClick={() => setCancelOpen(true)}
              >
                Cancel request
              </button>
            )}
            {canPublish && !editing && (
              <button
                type="button"
                className="btn btn-primary"
                disabled={pending}
                onClick={publishRequest}
              >
                <Send aria-hidden width={15} height={15} />
                Publish request
              </button>
            )}
            {isBuilder && request.status === "PUBLISHED" && (
              <Link className="btn btn-primary" to={`/requests/${request.id}/propose`}>
                <FilePlus2 aria-hidden width={15} height={15} />
                Send proposal
              </Link>
            )}
            {canCompare && (
              <Link
                className={request.status === "PUBLISHED" ? "btn btn-primary" : "btn btn-sec"}
                to={`/requests/${request.id}/proposals`}
              >
                <Users aria-hidden width={15} height={15} />
                Compare proposals
              </Link>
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
        <div className="g2">
          <section
            className="card pad"
            style={{ display: "flex", flexDirection: "column", gap: 4 }}
            aria-label="Brief"
          >
            <h2 className="st-t" style={{ marginBottom: 8 }}>
              Brief
            </h2>
            {request.brief ? (
              <>
                <div
                  className="kv"
                  style={{ flexDirection: "column", alignItems: "flex-start", gap: 6 }}
                >
                  <span>Goal</span>
                  <b style={{ fontWeight: 500, fontSize: 15 }}>{request.brief.goal}</b>
                </div>
                <div
                  className="kv"
                  style={{ flexDirection: "column", alignItems: "flex-start", gap: 6 }}
                >
                  <span>Scope</span>
                  <b style={{ fontWeight: 500, fontSize: 15, whiteSpace: "pre-wrap" }}>
                    {request.brief.scope}
                  </b>
                </div>
                {request.brief.requiredDocuments.length > 0 && (
                  <div
                    className="kv"
                    style={{ flexDirection: "column", alignItems: "flex-start", gap: 8 }}
                  >
                    <span>Documents to prepare</span>
                    <div className="rd-chips">
                      {request.brief.requiredDocuments.map((d) => (
                        <span key={d} className="opt2">
                          {d}
                        </span>
                      ))}
                    </div>
                  </div>
                )}
                {request.brief.sampleQuestions.length > 0 && (
                  <div
                    className="kv"
                    style={{ flexDirection: "column", alignItems: "flex-start", gap: 8 }}
                  >
                    <span>Customers ask</span>
                    <div className="rd-asks">
                      {request.brief.sampleQuestions.map((q) => (
                        <span key={q} className="bub a">
                          {q}
                        </span>
                      ))}
                    </div>
                  </div>
                )}
                {request.brief.outOfScope.length > 0 && (
                  <div
                    className="kv"
                    style={{ flexDirection: "column", alignItems: "flex-start", gap: 8 }}
                  >
                    <span>Not included</span>
                    <div className="rd-chips">
                      {request.brief.outOfScope.map((d) => (
                        <span key={d} className="opt2">
                          {d}
                        </span>
                      ))}
                    </div>
                  </div>
                )}
              </>
            ) : (
              <EmptyState
                title="No brief yet"
                description="Answer the follow-up questions to generate the brief."
              />
            )}
            <div
              className="kv"
              style={{ flexDirection: "column", alignItems: "flex-start", gap: 10 }}
            >
              <span>What {isOwner ? "you" : "the client"} said</span>
              <p style={{ margin: 0, fontSize: 15, lineHeight: "22px", whiteSpace: "pre-wrap" }}>
                {request.description}
              </p>
              {request.followUp.map((item, index) => (
                <div key={`${item.question}-${index}`} className="rd-qa">
                  <b>{item.question}</b>
                  <span style={{ color: "#57534e" }}>{item.answer ?? "Not answered yet."}</span>
                </div>
              ))}
            </div>
          </section>

          <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
            {isOwner && request.status !== "DRAFT" && (
              <section className="card" style={{ overflow: "hidden" }} aria-label="Proposals">
                <div
                  className="pad"
                  style={{ paddingBottom: 8, display: "flex", alignItems: "center" }}
                >
                  <h2 className="st-t">Proposals</h2>
                  <span className="rd-count">{request.proposalCount}</span>
                </div>
                {(proposals.data?.data ?? []).map((p) => (
                  <div key={p.id} className="li">
                    <Avatar name={p.builder.user.displayName} id={p.builder.user.id} />
                    <div className="t">
                      <b>{shortNameOf(p.builder.user.displayName)}</b>
                      <span>
                        {p.estimatedDays} days · ★ {p.builder.ratingAvg.toFixed(1)}
                      </span>
                    </div>
                    <span className="money">{dollars(p.priceCents)}</span>
                  </div>
                ))}
                {request.proposalCount === 0 && (
                  <div className="li">
                    <div className="t">
                      <span>No proposals yet.</span>
                    </div>
                  </div>
                )}
              </section>
            )}
            <section className="card pad" aria-label="Next step">
              <h2 className="st-t" style={{ marginBottom: 8 }}>
                Next step
              </h2>
              {request.status === "DRAFT" && isOwner && (
                <p className="rd-next">
                  Review the brief, set a budget and a deadline, then publish so builders can send
                  proposals.
                </p>
              )}
              {request.status === "PUBLISHED" && isOwner && (
                <p className="rd-next">
                  Builders can read this brief and send proposals. Compare them when they arrive.
                </p>
              )}
              {isBuilder && request.status === "PUBLISHED" && (
                <p className="rd-next">
                  Fits your skills? Send a proposal with your price and delivery time.
                </p>
              )}
              {request.status === "ASSIGNED" && (
                <p className="rd-next">
                  A builder is working on this request.{" "}
                  <Link to="/projects">Open your projects</Link>
                </p>
              )}
              {request.status === "CANCELLED" && <p className="rd-next">This request is closed.</p>}
            </section>
          </div>
        </div>
      )}

      <ConfirmDialog
        open={cancelOpen}
        onOpenChange={setCancelOpen}
        title="Cancel this request?"
        description={
          <p>
            Open proposals will be rejected. You cannot reopen this request; create a new one if you
            still need a builder.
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
