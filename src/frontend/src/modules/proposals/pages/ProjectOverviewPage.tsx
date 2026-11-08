import {
  ArrowRight,
  CalendarDays,
  Check,
  FileText,
  Plus,
  RefreshCw,
  Send,
  Sparkles,
} from "lucide-react";
import { useEffect, useRef, useState, type FormEvent, type ReactNode } from "react";
import { Link, useParams } from "react-router";

import { useAuth } from "@/shared/auth/AuthProvider";
import { formatShortDate } from "@/shared/lib/dates";
import { formatCents } from "@/shared/lib/money";
import { cn } from "@/shared/lib/utils";
import {
  Badge,
  ConfirmDialog,
  ErrorState,
  FoxStack,
  ScreenTabs,
  Spinner,
  StatusPill,
  TextArea,
  Tip,
  initialsOf,
  colorOf,
  shortNameOf,
  type FoxMood,
} from "@/shared/ui";

import {
  useApproveProject,
  useCancelProject,
  useChatMessages,
  useChatSessions,
  useProject,
  useProjectDocumentList,
  useProjectVersions,
  useRequestChanges,
  useSendTestMessage,
  type ChatMessage,
  type Project,
} from "../api";
import "./project.css";

const STATUS_WORDS: Record<Project["status"], string> = {
  IN_PROGRESS: "In progress",
  SUBMITTED: "Ready for review",
  REVISION_REQUESTED: "Changes requested",
  APPROVED: "Approved",
  CANCELLED: "Cancelled",
  DISPUTED: "Disputed",
};

const SECTIONS = ["agent", "documents", "chat", "delivery", "report"] as const;

function stepsFor(p: Project) {
  // 0 hired · 1 in progress · 2 ready for review · 3 approved · 4 live
  const cur =
    p.status === "APPROVED"
      ? 4
      : p.status === "SUBMITTED"
        ? 2
        : p.status === "IN_PROGRESS" || p.status === "REVISION_REQUESTED"
          ? 1
          : -1;
  const labels = [
    { label: "Builder hired", when: formatShortDate(p.createdAt) },
    { label: p.status === "REVISION_REQUESTED" ? "Making changes" : "In progress", when: "" },
    {
      label: "Ready for review",
      when: p.latestVersionNo > 0 ? `Version ${p.latestVersionNo}` : "",
    },
    { label: "Approved", when: p.approvedAt ? formatShortDate(p.approvedAt) : "" },
    { label: "Live", when: p.status === "APPROVED" ? "Set it up" : "" },
  ];
  return labels.map((s, i) => ({
    ...s,
    cls: cur < 0 ? "" : i < cur ? "done" : i === cur ? "cur" : "",
    when: s.when || (cur >= 0 && i === cur + 1 ? "Next" : ""),
  }));
}

export function ProjectOverviewPage() {
  const { id = "" } = useParams();
  const { user } = useAuth();
  const query = useProject(id);
  const project = query.data;
  const hasVersion = Boolean(project && project.latestVersionNo > 0);
  const versions = useProjectVersions(id, hasVersion);
  const documents = useProjectDocumentList(id);
  const cancel = useCancelProject(id);
  const approve = useApproveProject(id);
  const changes = useRequestChanges(id);
  const [confirmCancel, setConfirmCancel] = useState(false);
  const [confirmApprove, setConfirmApprove] = useState(false);
  const [changesOpen, setChangesOpen] = useState(false);
  const [feedback, setFeedback] = useState("");
  const [feedbackError, setFeedbackError] = useState<string | null>(null);

  if (query.isPending)
    return (
      <main className="pc">
        <Spinner label="Loading project..." />
      </main>
    );
  if (!project)
    return (
      <main className="pc">
        <ErrorState
          title="Project unavailable"
          description={query.error?.message}
          onRetry={() => void query.refetch()}
        />
      </main>
    );

  const isClient = user?.id === project.client.id;
  const canCancel = isClient && project.status === "IN_PROGRESS" && project.latestVersionNo === 0;
  const canReview = isClient && project.status === "SUBMITTED";
  const paid = project.status === "APPROVED";
  const builderShare = Math.round(project.priceCents * 0.9);
  const fee = project.priceCents - builderShare;
  const other = isClient ? project.builder : project.client;
  const builderFirst = project.builder.displayName.split(/\s+/)[0];

  const tip: { mood: FoxMood; text: ReactNode } | null = canReview
    ? {
        mood: "waiting",
        text: (
          <>
            <b>Version {project.latestVersionNo} is ready.</b> Try it, then approve.
          </>
        ),
      }
    : paid
      ? {
          mood: "happy",
          text: (
            <>
              Paid. Put the agent <b>on your website</b>.
            </>
          ),
        }
      : project.status === "IN_PROGRESS" || project.status === "REVISION_REQUESTED"
        ? {
            mood: "building",
            text: isClient ? (
              <>
                {shortNameOf(project.builder.displayName)} is <b>building</b> your agent.
              </>
            ) : (
              <>
                Submit a version when it <b>answers well</b>.
              </>
            ),
          }
        : null;

  async function doCancel() {
    try {
      await cancel.mutateAsync();
    } finally {
      setConfirmCancel(false);
    }
  }
  async function doApprove() {
    try {
      await approve.mutateAsync();
    } finally {
      setConfirmApprove(false);
    }
  }
  function sendChanges(e: FormEvent) {
    e.preventDefault();
    if (feedback.trim().length < 10) {
      setFeedbackError("Write at least 10 characters so the builder knows what to change.");
      return;
    }
    setFeedbackError(null);
    changes.mutate(feedback.trim(), {
      onSuccess: () => {
        setChangesOpen(false);
        setFeedback("");
      },
    });
  }

  const docs = documents.data ?? [];
  const versionList = versions.data?.versions ?? [];
  const actionError = cancel.error ?? approve.error;

  return (
    <main className="pg-project">
      <div style={{ padding: "24px 28px 0" }}>
        <section className="card head" aria-label="Project">
          <div
            style={{
              display: "flex",
              flexWrap: "wrap",
              justifyContent: "space-between",
              alignItems: "flex-start",
              gap: 16,
            }}
          >
            <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
              <nav aria-label="Breadcrumb" className="crumb2">
                <Link to="/projects">Projects</Link>
                <span aria-hidden>/</span>
                <b aria-current="page">{project.title}</b>
              </nav>
              <div style={{ display: "flex", flexWrap: "wrap", alignItems: "center", gap: 12 }}>
                <h1 className="h-hero">{project.title}</h1>
                <StatusPill status={project.status}>{STATUS_WORDS[project.status]}</StatusPill>
              </div>
              <div className="facts-row">
                <span className="fact">
                  <span className="fav" style={{ background: colorOf(other.id) }}>
                    {initialsOf(other.displayName)}
                  </span>
                  {shortNameOf(other.displayName)}
                </span>
                <span className="fact">
                  <CalendarDays aria-hidden width={14} height={14} />
                  Started {formatShortDate(project.createdAt)}
                </span>
                <span className="fact">
                  <RefreshCw aria-hidden width={14} height={14} />
                  {project.revisionsLeft} of 2 changes left
                </span>
              </div>
            </div>
            <div className="head-acts">
              {tip && <Tip mood={tip.mood}>{tip.text}</Tip>}
              {canCancel && (
                <button
                  type="button"
                  className="btn btn-sec"
                  onClick={() => {
                    cancel.reset();
                    setConfirmCancel(true);
                  }}
                >
                  Cancel project
                </button>
              )}
            </div>
          </div>
          <div className="timeline" aria-label="Project progress">
            {stepsFor(project).map((s, i, all) => (
              <div
                key={s.label}
                className={cn("step", s.cls)}
                aria-current={s.cls === "cur" ? "step" : undefined}
              >
                <div className="row">
                  <span className="dot">
                    <Check aria-hidden strokeWidth={3} />
                  </span>
                  {i < all.length - 1 && <span className="seg" />}
                </div>
                <span className="lbl">{s.label}</span>
                <span className="when">{s.when}</span>
              </div>
            ))}
          </div>
          <ScreenTabs
            label="Project sections"
            tabs={[
              { label: "Overview", to: `/projects/${id}`, active: true },
              ...SECTIONS.map((s) => ({
                label: s.charAt(0).toUpperCase() + s.slice(1),
                to: `/projects/${id}/${s}`,
                active: false,
              })),
            ]}
          />
        </section>
      </div>

      {actionError && (
        <p role="alert" className="chat-err" style={{ padding: "12px 28px 0" }}>
          {actionError.message}
        </p>
      )}

      <div className="pj-grid">
        <div className="left">
          <TestChat project={project} />
        </div>

        <div className="right">
          <section className="card escrow" aria-label="Payment">
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <span style={{ fontSize: 14, fontWeight: 600 }}>Payment</span>
              {paid ? <Badge kind="ok">Paid</Badge> : <Badge kind="hold">On hold</Badge>}
            </div>
            <MoneyXL cents={project.priceCents} />
            <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
              <div style={{ display: "flex", justifyContent: "space-between", fontSize: 13 }}>
                <span style={{ color: "var(--ink-2)" }}>
                  Sent to {shortNameOf(project.builder.displayName)}
                </span>
                <span className="num" style={{ color: "var(--teal-ink)", fontWeight: 600 }}>
                  +{formatCents(paid ? builderShare : 0)}
                </span>
              </div>
              <div className="track" role="img" aria-label={paid ? "Paid in full" : "Not sent yet"}>
                <span className="fill" style={{ width: paid ? "100%" : "0%" }} />
              </div>
            </div>
            <div>
              <div className="kv">
                <span>{shortNameOf(project.builder.displayName)} receives</span>
                <span className="num">{formatCents(builderShare)}</span>
              </div>
              <div className="kv" style={{ borderBottom: "1px solid var(--border)" }}>
                <span>Service fee</span>
                <span className="num">{formatCents(fee)}</span>
              </div>
            </div>
            {canReview && (
              <>
                <button
                  type="button"
                  className="btn btn-money"
                  disabled={approve.isPending}
                  onClick={() => {
                    approve.reset();
                    setConfirmApprove(true);
                  }}
                >
                  Approve and pay {formatCents(project.priceCents)}
                </button>
                <button
                  type="button"
                  className="btn btn-sec"
                  disabled={project.revisionsLeft === 0}
                  onClick={() => {
                    changes.reset();
                    setChangesOpen(true);
                  }}
                >
                  {project.revisionsLeft === 0 ? "No changes left" : "Request changes"}
                </button>
              </>
            )}
            {paid && (
              <Link
                className="btn btn-primary"
                to={`/projects/${id}/delivery`}
                style={{ height: 46 }}
              >
                Put it on your website
                <ArrowRight aria-hidden width={16} height={16} />
              </Link>
            )}
          </section>

          <section className="card vd" aria-label="Versions">
            <div className="vd-h">
              <h2>Versions</h2>
              <Link className="vd-link" to={`/projects/${id}/agent`}>
                {isClient ? "See setup" : "Open editor"}
              </Link>
            </div>
            {versionList.length === 0 ? (
              <p className="vd-empty">
                {hasVersion
                  ? "Loading versions…"
                  : "No version yet. The builder submits one to review."}
              </p>
            ) : (
              <ol className="tl">
                {versionList.map((v, i) => (
                  <li
                    key={v.versionNo}
                    className={cn("tl-i", i === 0 && "cur", i === versionList.length - 1 && "last")}
                  >
                    <span className="tl-node" aria-hidden />
                    <div className="tl-card">
                      <div className="tl-top">
                        <span className="vchip">V{v.versionNo}</span>
                        <b>
                          {v.status === "APPROVED"
                            ? "Approved"
                            : v.status === "CHANGES_REQUESTED"
                              ? "Changes requested"
                              : "Sent for review"}
                        </b>
                        {i === 0 && <span className="now">Current</span>}
                      </div>
                      <div className="tl-meta">{formatShortDate(v.submittedAt)}</div>
                    </div>
                  </li>
                ))}
              </ol>
            )}
          </section>

          <section className="card vd" aria-label="Documents">
            <div className="vd-h">
              <h2>Documents</h2>
              <span className="vd-count">
                {docs.length} {docs.length === 1 ? "file" : "files"}
              </span>
            </div>
            {docs.length > 0 && (
              <ul className="docs">
                {docs.map((d) => (
                  <li key={d.id} className="doc">
                    <span className="ficon" aria-hidden>
                      <FileText width={28} height={28} color="#c2410c" />
                    </span>
                    <div className="doc-b">
                      <div className="doc-t">
                        <b>{d.fileName}</b>
                        {d.status === "READY" ? (
                          <span className="ok-chip">
                            <Check aria-hidden width={11} height={11} />
                            Ready
                          </span>
                        ) : (
                          <Badge kind={d.status === "FAILED" ? "bad" : "hold"}>
                            {d.status === "FAILED" ? "Failed" : "Reading"}
                          </Badge>
                        )}
                      </div>
                      <div className="doc-bar" aria-hidden>
                        <i style={{ width: d.status === "READY" ? "100%" : "45%" }} />
                      </div>
                    </div>
                  </li>
                ))}
              </ul>
            )}
            <Link className="drop" to={`/projects/${id}/documents`}>
              <Plus aria-hidden width={16} height={16} />
              {docs.length ? "Manage documents" : "Add documents"}
              <span>PDF, DOCX, TXT</span>
            </Link>
          </section>
        </div>
      </div>

      <ConfirmDialog
        open={confirmCancel}
        onOpenChange={setConfirmCancel}
        title="Cancel this project?"
        description={`${formatCents(project.priceCents)} will be refunded to your wallet. This cannot be undone.`}
        confirmLabel="Cancel and refund"
        cancelLabel="Keep project"
        tone="danger"
        pending={cancel.isPending}
        onConfirm={() => void doCancel()}
      />
      <ConfirmDialog
        open={confirmApprove}
        onOpenChange={setConfirmApprove}
        title={`Approve version ${project.latestVersionNo} and pay?`}
        description={`${formatCents(builderShare)} goes to ${project.builder.displayName} and ${formatCents(fee)} is the service fee. This cannot be undone.`}
        confirmLabel={`Approve and pay ${formatCents(project.priceCents)}`}
        cancelLabel="Keep testing"
        tone="money"
        pending={approve.isPending}
        onConfirm={() => void doApprove()}
      />
      {changesOpen && (
        <ConfirmDialog
          open={changesOpen}
          onOpenChange={setChangesOpen}
          title={`Ask ${builderFirst} for changes`}
          description={
            <form id="changes-form" onSubmit={sendChanges} className="flex flex-col gap-2">
              <TextArea
                label="What should change?"
                rows={4}
                maxLength={2000}
                value={feedback}
                onChange={(e) => setFeedback(e.target.value)}
                help={`${project.revisionsLeft} of 2 change rounds left. Be specific.`}
                error={feedbackError ?? changes.error?.message}
              />
            </form>
          }
          confirmLabel="Send to builder"
          cancelLabel="Back"
          pending={changes.isPending}
          onConfirm={() =>
            (document.getElementById("changes-form") as HTMLFormElement | null)?.requestSubmit()
          }
        />
      )}
    </main>
  );
}

function MoneyXL({ cents }: { cents: number }) {
  const [whole, frac] = formatCents(cents).split(".");
  return (
    <div className="money-xl num">
      {whole}
      <span className="cents">.{frac}</span>
    </div>
  );
}

/* ---------------- Test chat ---------------- */

function TestChat({ project }: { project: Project }) {
  const id = project.id;
  const canTry = project.latestVersionNo > 0 && project.status !== "CANCELLED";
  const sessions = useChatSessions(id, canTry);
  const session = sessions.data?.find(
    (s) => s.status === "OPEN" && s.versionNo === project.latestVersionNo,
  );
  const [sessionId, setSessionId] = useState<string | undefined>();
  const activeId = sessionId ?? session?.id;
  const messages = useChatMessages(id, activeId);
  const send = useSendTestMessage(id);
  const [text, setText] = useState("");
  const [pendingText, setPendingText] = useState<string | null>(null);
  const log = useRef<HTMLDivElement>(null);
  const list: ChatMessage[] = messages.data ?? [];

  useEffect(() => {
    const el = log.current;
    if (el) el.scrollTop = el.scrollHeight;
  }, [list.length, pendingText]);

  const used = session?.messageCount ?? list.filter((m) => m.role === "USER").length;
  const limit = session?.messageLimit ?? 50;
  const mood: FoxMood = send.isPending
    ? "thinking"
    : send.error
      ? "oops"
      : list.at(-1)?.role === "AGENT"
        ? "happy"
        : canTry
          ? "idle"
          : "building";

  function submit(e: FormEvent) {
    e.preventDefault();
    const content = text.trim();
    if (!content || send.isPending) return;
    setPendingText(content);
    setText("");
    send.mutate(
      { sessionId: activeId, content },
      {
        onSuccess: ({ sessionId: sid }) => setSessionId(sid),
        onSettled: () => setPendingText(null),
      },
    );
  }

  return (
    <section className="card chat" aria-label="Try your agent">
      <div className="chat-h">
        <FoxStack mood={mood} fh={53} />
        <div style={{ flex: 1, display: "flex", alignItems: "center", gap: 10 }}>
          <h2>Try your agent</h2>
          <Badge kind="neu" icon={Sparkles}>
            Uses your documents
          </Badge>
        </div>
        {canTry && (
          <span className="num" style={{ fontSize: 13, color: "var(--muted)" }}>
            {used} / {limit}
          </span>
        )}
      </div>
      <div className="log" role="log" aria-label="Conversation" ref={log}>
        {!canTry ? (
          <div className="chat-empty">
            <FoxStack mood="building" fh={90} />
            <b>Nothing to try yet</b>
            <span>The first version appears here when the builder sends it for review.</span>
          </div>
        ) : list.length === 0 && !pendingText ? (
          <div className="chat-empty">
            <b>Ask what your customers ask</b>
            <span>Every answer shows the document it came from.</span>
          </div>
        ) : (
          <>
            <span className="note">Version {project.latestVersionNo}</span>
            {list.map((m) => (
              <ChatBubble key={m.id} message={m} />
            ))}
            {pendingText && (
              <>
                <div className="bubble b-user">{pendingText}</div>
                <div className="typing" aria-label="The agent is typing">
                  <i />
                  <i />
                  <i />
                </div>
              </>
            )}
          </>
        )}
      </div>
      {send.error && (
        <p className="chat-err" role="alert">
          {send.error.message}
        </p>
      )}
      <form className="composer" onSubmit={submit}>
        <input
          aria-label="Message"
          placeholder={canTry ? "Ask anything your customers would ask…" : "Waiting for a version"}
          value={text}
          disabled={!canTry || used >= limit}
          onChange={(e) => setText(e.target.value)}
        />
        <button
          className="btn btn-primary"
          type="submit"
          aria-label="Send message"
          disabled={!canTry || !text.trim() || send.isPending}
          style={{ width: 42, height: 42, padding: 0 }}
        >
          <Send aria-hidden width={16} height={16} />
        </button>
      </form>
    </section>
  );
}

function ChatBubble({ message: m }: { message: ChatMessage }) {
  if (m.role === "USER") return <div className="bubble b-user">{m.content}</div>;
  return (
    <>
      <div className="bubble b-agent">{m.content}</div>
      {m.citations.slice(0, 2).map((c) => (
        <span key={`${c.documentId}-${c.chunkIndex}`} className="src" title={c.excerpt}>
          <FileText aria-hidden width={13} height={13} />
          {c.fileName}
        </span>
      ))}
      {m.handoff && <span className="note">Handed off to a person</span>}
    </>
  );
}
