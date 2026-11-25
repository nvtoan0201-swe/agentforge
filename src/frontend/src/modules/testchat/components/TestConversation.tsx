import { ArrowRight, ChevronDown, FileText, Wrench } from "lucide-react";
import { useEffect, useRef, useState, type FormEvent } from "react";
import { Link } from "react-router";

import { isApiError, NETWORK_ERROR_MESSAGE, traceIdOf } from "@/shared/api/errors";
import { formatShortDate } from "@/shared/lib/dates";
import { cn } from "@/shared/lib/utils";
import { Badge, ErrorState, FoxStack, Spinner } from "@/shared/ui";

import type { ChatMessage, ChatSession, TestChatProject } from "../api";
import { chatMessageSchema } from "../schemas";

export interface TestConversationProps {
  project: TestChatProject;
  sessions: ChatSession[];
  sessionsLoading: boolean;
  sessionsError: unknown;
  onRetrySessions: () => void;
  activeSession: ChatSession | undefined;
  onSelectSession: (sessionId: string) => void;
  messages: ChatMessage[];
  messagesLoading: boolean;
  messagesError: unknown;
  onRetryMessages: () => void;
  onOpenSession: () => Promise<ChatSession>;
  openSessionPending: boolean;
  openSessionError: unknown;
  onSendMessage: (content: string) => Promise<void>;
  sendPending: boolean;
  sendError: unknown;
  onClearSendError: () => void;
}

const UNCOUNTED_ERROR_CODES = new Set(["AI_PROVIDER_ERROR", "AI_PROVIDER_TIMEOUT", "RATE_LIMITED"]);

function formatMockResponse(value: unknown): string {
  if (typeof value === "string") return value;
  return JSON.stringify(value, null, 2) ?? String(value);
}

function sendErrorMessageFor(error: unknown): string | null {
  if (!error) return null;
  if (!isApiError(error)) return NETWORK_ERROR_MESSAGE;
  if (UNCOUNTED_ERROR_CODES.has(error.code)) {
    return `${error.message} Your message was not counted.`;
  }
  return error.message;
}

function AgentTurn({ message }: { message: ChatMessage }) {
  const [sourcesOpen, setSourcesOpen] = useState(false);

  return (
    <div className="tc-msg-group">
      <div className="bub a">{message.content}</div>
      {(message.skillKey || message.citations.length > 0) && (
        <div className="tc-meta-row">
          {message.skillKey && <Badge kind="info">Skill: {message.skillKey}</Badge>}
          {message.citations.length > 0 && (
            <button
              type="button"
              className="srcc tc-src-btn"
              aria-expanded={sourcesOpen}
              onClick={() => setSourcesOpen((prev) => !prev)}
            >
              <FileText aria-hidden width={12} height={12} />
              Sources ({message.citations.length})
              <ChevronDown
                aria-hidden
                width={12}
                height={12}
                className={cn("tc-chevron", sourcesOpen && "tc-chevron-open")}
              />
            </button>
          )}
        </div>
      )}
      {sourcesOpen && message.citations.length > 0 && (
        <div className="tc-sources" role="region" aria-label="Sources">
          {message.citations.map((citation) => (
            <div key={`${citation.documentId}-${citation.chunkIndex}`} className="tc-source-item">
              <span className="tc-source-title">
                {citation.fileName} · Passage {citation.chunkIndex + 1}
              </span>
              <p className="tc-source-excerpt">{citation.excerpt}</p>
            </div>
          ))}
        </div>
      )}
      {message.actions.map((action, index) => (
        <div key={`${message.id}-action-${index}`} className="tc-action-card">
          <div
            className="tc-action-title"
            style={{ display: "flex", alignItems: "center", gap: 6 }}
          >
            <Wrench aria-hidden width={12} height={12} />
            Action used: {action.actionKey} (mock)
          </div>
          <pre className="tc-action-json">{formatMockResponse(action.mockResponse)}</pre>
        </div>
      ))}
      {message.handoff && <div className="note2">Handed off to a person</div>}
    </div>
  );
}

export function TestConversation({
  project,
  sessions,
  sessionsLoading,
  sessionsError,
  onRetrySessions,
  activeSession,
  onSelectSession,
  messages,
  messagesLoading,
  messagesError,
  onRetryMessages,
  onOpenSession,
  openSessionPending,
  openSessionError,
  onSendMessage,
  sendPending,
  sendError,
  onClearSendError,
}: TestConversationProps) {
  const [draft, setDraft] = useState("");
  const [pendingContent, setPendingContent] = useState<string | null>(null);
  const [validationError, setValidationError] = useState<string | null>(null);
  const logRef = useRef<HTMLDivElement>(null);

  const hasSubmittedVersion = project.latestVersionNo > 0;
  const canOpenSession = hasSubmittedVersion && project.status === "SUBMITTED";
  const isClosed = activeSession?.status === "CLOSED";
  const isLimitReached = activeSession
    ? activeSession.messageCount >= activeSession.messageLimit
    : false;
  const isBusy = sendPending || openSessionPending;
  const sendErrorText = sendErrorMessageFor(sendError);
  const openSessionErrorText = openSessionError
    ? isApiError(openSessionError)
      ? openSessionError.message
      : NETWORK_ERROR_MESSAGE
    : null;

  useEffect(() => {
    const el = logRef.current;
    if (el) el.scrollTop = el.scrollHeight;
  }, [messages.length, pendingContent, activeSession?.id]);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    if (isBusy) return;

    const parsed = chatMessageSchema.safeParse({ content: draft });
    if (!parsed.success) {
      setValidationError(parsed.error.issues[0]?.message ?? "Enter a valid message.");
      return;
    }

    const question = parsed.data.content;
    setValidationError(null);
    onClearSendError();
    setPendingContent(question);
    setDraft("");

    try {
      await onSendMessage(question);
    } catch {
      // Restore the user's question so they can retry without retyping.
      setDraft(question);
    } finally {
      setPendingContent(null);
    }
  }

  return (
    <section className="card tcw" aria-label="Test chat conversation">
      {(sessions.length > 0 || canOpenSession) && (
        <div className="tc-sbar" role="region" aria-label="Test sessions">
          {sessions.map((session) => (
            <button
              key={session.id}
              type="button"
              className={cn("opt2", activeSession?.id === session.id && "on")}
              aria-pressed={activeSession?.id === session.id}
              onClick={() => onSelectSession(session.id)}
            >
              V{session.versionNo} ·{" "}
              {session.status === "OPEN"
                ? `${session.messageCount}/${session.messageLimit}`
                : "Closed"}
            </button>
          ))}
          {canOpenSession && (
            <button
              type="button"
              className="btn btn-sec tc-new-session"
              disabled={isBusy}
              onClick={() => void onOpenSession()}
            >
              {openSessionPending ? "Starting…" : "New session"}
            </button>
          )}
        </div>
      )}

      <div className="tcm" role="log" aria-live="polite" aria-label="Conversation" ref={logRef}>
        {!hasSubmittedVersion ? (
          <div className="emptyx">
            <FoxStack mood="building" fh={72} />
            <b>No version has been submitted yet</b>
            <span className="tc-muted">
              The builder will submit the first version for review when configuration is ready.
            </span>
          </div>
        ) : sessionsLoading ? (
          <Spinner label="Loading test sessions..." />
        ) : sessionsError ? (
          <ErrorState
            title="We could not load test sessions"
            description={isApiError(sessionsError) ? sessionsError.message : NETWORK_ERROR_MESSAGE}
            traceId={traceIdOf(sessionsError)}
            onRetry={onRetrySessions}
          />
        ) : !activeSession ? (
          canOpenSession ? (
            <div className="emptyx">
              <FoxStack mood="waiting" fh={68} />
              <b>Ask what your customers would ask</b>
              <span className="tc-muted">
                Start a session on Version {project.latestVersionNo} to test grounded sources,
                skills, mock actions, and handoff rules.
              </span>
              <button
                type="button"
                className="btn btn-primary"
                disabled={isBusy}
                onClick={() => void onOpenSession()}
              >
                {openSessionPending ? "Starting…" : "Start test session"}
              </button>
            </div>
          ) : (
            <div className="emptyx">
              <FoxStack mood={project.status === "APPROVED" ? "happy" : "sleeping"} fh={68} />
              <b>
                {project.status === "APPROVED"
                  ? "This project is approved"
                  : "Test chat is not open right now"}
              </b>
              <span className="tc-muted">
                {project.status === "APPROVED"
                  ? "Continue to Delivery to share the live link or embed widget."
                  : "Test chat is available while a submitted version is awaiting your review."}
              </span>
              {project.status === "APPROVED" && (
                <Link className="btn btn-primary" to={`/projects/${project.id}/delivery`}>
                  Open Delivery
                </Link>
              )}
            </div>
          )
        ) : messagesLoading ? (
          <Spinner label="Loading messages..." />
        ) : messagesError ? (
          <ErrorState
            title="We could not load the conversation"
            description={isApiError(messagesError) ? messagesError.message : NETWORK_ERROR_MESSAGE}
            traceId={traceIdOf(messagesError)}
            onRetry={onRetryMessages}
          />
        ) : (
          <>
            <div className="note2">
              Version {activeSession.versionNo} · {formatShortDate(activeSession.createdAt)}
            </div>
            {messages.length === 0 && !pendingContent && (
              <div className="emptyx">
                <b>Ask what your customers would ask</b>
                <span className="tc-muted">
                  Every answer uses your uploaded documents and shows sources, skills, mock actions,
                  and handoffs.
                </span>
              </div>
            )}
            {messages.map((message) =>
              message.role === "USER" ? (
                <div key={message.id} className="bub u">
                  {message.content}
                </div>
              ) : (
                <AgentTurn key={message.id} message={message} />
              ),
            )}
            {pendingContent && (
              <>
                <div className="bub u">{pendingContent}</div>
                <div className="bub a tc-typing" role="status" aria-label="Agent is answering">
                  <span className="sr-only">Agent is answering...</span>
                  <i />
                  <i />
                  <i />
                </div>
              </>
            )}
            {isClosed && <div className="note2">This session is closed and read-only.</div>}
            {!isClosed && isLimitReached && (
              <div className="note2">
                You have used all {activeSession.messageLimit} messages of this session.
              </div>
            )}
          </>
        )}
      </div>

      {openSessionErrorText && (
        <p role="alert" className="tc-alert tc-alert-margin">
          {openSessionErrorText}
        </p>
      )}
      {(validationError ?? sendErrorText) && (
        <p role="alert" className="tc-alert tc-alert-margin">
          {validationError ?? sendErrorText}
        </p>
      )}

      {activeSession && isClosed ? (
        <div className="tc-readonly-bar">
          <span>
            {canOpenSession
              ? `This session is read-only. Start a new session to test Version ${project.latestVersionNo}.`
              : "This session is read-only."}
          </span>
          {canOpenSession && (
            <button
              type="button"
              className="btn btn-sec"
              disabled={isBusy}
              onClick={() => void onOpenSession()}
            >
              {openSessionPending ? "Starting…" : "New session"}
            </button>
          )}
        </div>
      ) : activeSession && isLimitReached ? (
        <div className="tc-readonly-bar">
          <span>
            You have used all {activeSession.messageLimit} messages in this session. Start a new
            session to continue testing.
          </span>
          {canOpenSession && (
            <button
              type="button"
              className="btn btn-sec"
              disabled={isBusy}
              onClick={() => void onOpenSession()}
            >
              {openSessionPending ? "Starting…" : "New session"}
            </button>
          )}
        </div>
      ) : !canOpenSession && activeSession && !sessionsLoading ? (
        <div className="tc-readonly-bar">
          <span>
            {project.status === "REVISION_REQUESTED"
              ? "Waiting for a new version after your change request. Earlier sessions remain readable."
              : "Test chat is read-only in this project state."}
          </span>
        </div>
      ) : canOpenSession && !sessionsLoading ? (
        <form aria-label="Send test message" onSubmit={(e) => void handleSubmit(e)}>
          <div className="nr-in2">
            <input
              aria-label="Message"
              className="tc-composer-input"
              placeholder="Ask anything your customers would ask…"
              value={draft}
              disabled={isBusy}
              onChange={(e) => {
                setDraft(e.target.value);
                if (validationError) setValidationError(null);
                if (sendError) onClearSendError();
              }}
            />
            <button
              type="submit"
              className="nr-s2"
              aria-label="Send message"
              disabled={isBusy || draft.trim().length === 0}
            >
              <ArrowRight aria-hidden width={16} height={16} />
            </button>
          </div>
        </form>
      ) : null}
    </section>
  );
}
