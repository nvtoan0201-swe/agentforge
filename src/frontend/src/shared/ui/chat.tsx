import { FileText, SendHorizontal } from "lucide-react";
import { useEffect, useRef, useState, type ReactNode } from "react";

import { cn } from "@/shared/lib/utils";

import { Button } from "./button";

export interface ChatMessage {
  id: string;
  /** notice: a line from the platform, e.g. "Testing version 3" or "Handed off to a person". */
  role: "user" | "agent" | "notice";
  text: string;
  /** File names the answer was grounded in, shown as "Source: file name". */
  sources?: string[];
  /** Already formatted, e.g. with formatDateTime. */
  time?: string;
}

export interface ChatProps {
  messages: ChatMessage[];
  onSend: (text: string) => void;
  /** The agent is answering: shows a typing indicator and blocks sending. */
  pending?: boolean;
  /** Header title, usually the agent name. Omit in the widget (embed) to hide the header. */
  title?: ReactNode;
  subtitle?: ReactNode;
  /** Header slot: a StatusBadge, or Approve / Request changes in the test chat. */
  headerAction?: ReactNode;
  /** Test chat message limit. */
  usage?: { used: number; limit: number };
  /** Why sending is off: "You have used all 50 test messages." */
  disabledReason?: string;
  /** Used in the typing announcement. */
  agentName?: string;
  placeholder?: string;
  /** Shown when there are no messages yet. */
  intro?: ReactNode;
  className?: string;
}

/** Conversation with an agent: the test chat, the public chat page and the widget. */
export function Chat({
  messages,
  onSend,
  pending = false,
  title,
  subtitle,
  headerAction,
  usage,
  disabledReason,
  agentName = "The agent",
  placeholder = "Type a message",
  intro,
  className,
}: ChatProps) {
  const [draft, setDraft] = useState("");
  const logRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);
  const limitReached = usage ? usage.used >= usage.limit : false;
  const blocked = Boolean(disabledReason) || limitReached;
  const canSend = !blocked && !pending && draft.trim().length > 0;

  useEffect(() => {
    const log = logRef.current;
    if (log) log.scrollTop = log.scrollHeight;
  }, [messages.length, pending]);

  function resize() {
    const el = inputRef.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = `${Math.min(el.scrollHeight, 160)}px`;
  }

  function send() {
    if (!canSend) return;
    onSend(draft.trim());
    setDraft("");
    requestAnimationFrame(resize);
  }

  return (
    <div
      className={cn(
        "flex min-h-[480px] flex-col overflow-hidden rounded-lg border border-line bg-surface-raised shadow-raised",
        className,
      )}
    >
      {title && (
        <div className="flex items-center justify-between gap-3 border-b border-line px-4 py-3">
          <div className="min-w-0">
            <h2 className="truncate text-heading text-ink">{title}</h2>
            {subtitle && <p className="text-body-sm text-ink-muted">{subtitle}</p>}
          </div>
          {headerAction}
        </div>
      )}

      <div
        ref={logRef}
        role="log"
        aria-live="polite"
        aria-label="Conversation"
        className="flex flex-1 flex-col gap-3 overflow-y-auto bg-surface-sunken px-4 py-4"
      >
        {messages.length === 0 && intro && (
          <div className="m-auto max-w-[360px] text-center text-body-sm text-ink-muted">
            {intro}
          </div>
        )}
        {messages.map((m) =>
          m.role === "notice" ? (
            <p key={m.id} className="self-center text-center text-xs text-ink-muted">
              {m.text}
            </p>
          ) : (
            <div
              key={m.id}
              className={cn(
                "flex max-w-[85%] flex-col gap-1 sm:max-w-[75%]",
                m.role === "user" ? "items-end self-end" : "items-start self-start",
              )}
            >
              <span className="sr-only">{m.role === "user" ? "You:" : `${agentName}:`}</span>
              <div
                className={cn(
                  "rounded-lg px-3.5 py-2.5 text-body whitespace-pre-wrap [overflow-wrap:anywhere]",
                  m.role === "user"
                    ? "rounded-br-sm bg-ink text-surface"
                    : "rounded-bl-sm border border-line bg-surface-raised text-ink",
                )}
              >
                {m.text}
              </div>
              {m.sources && m.sources.length > 0 && (
                <ul className="flex flex-wrap gap-x-3 gap-y-1 text-body-sm text-ink-muted">
                  {m.sources.map((s) => (
                    <li key={s} className="inline-flex items-center gap-1">
                      <FileText className="size-3.5" aria-hidden />
                      Source: {s}
                    </li>
                  ))}
                </ul>
              )}
              {m.time && <span className="text-xs text-ink-muted">{m.time}</span>}
            </div>
          ),
        )}
        {pending && (
          <div className="self-start rounded-lg rounded-bl-sm border border-line bg-surface-raised px-3.5 py-3">
            <span className="sr-only">{agentName} is typing</span>
            <span aria-hidden className="flex gap-1">
              {[0, 150, 300].map((delay) => (
                <span
                  key={delay}
                  className="size-1.5 animate-pulse rounded-full bg-ink-muted"
                  style={{ animationDelay: `${delay}ms` }}
                />
              ))}
            </span>
          </div>
        )}
      </div>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          send();
        }}
        className="flex flex-col gap-2 border-t border-line bg-surface-raised p-3"
      >
        <div className="flex items-end gap-2">
          <textarea
            ref={inputRef}
            rows={1}
            value={draft}
            disabled={blocked}
            aria-label="Message"
            placeholder={blocked ? "" : placeholder}
            onChange={(e) => {
              setDraft(e.target.value);
              resize();
            }}
            onKeyDown={(e) => {
              if (e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing) {
                e.preventDefault();
                send();
              }
            }}
            className="max-h-40 min-h-9 flex-1 resize-none rounded-md border border-line-control bg-surface-raised px-3 py-[6px] text-body text-ink placeholder:text-ink-muted disabled:cursor-not-allowed disabled:opacity-45"
          />
          <Button
            type="submit"
            size="icon"
            aria-label="Send message"
            disabled={!canSend}
            className="size-9"
          >
            <SendHorizontal aria-hidden />
          </Button>
        </div>
        {(usage || disabledReason) && (
          <p className={cn("text-body-sm", blocked ? "text-danger" : "text-ink-muted")}>
            {disabledReason ??
              (limitReached
                ? `You have used all ${usage?.limit} test messages.`
                : `${usage?.used} of ${usage?.limit} test messages used · Shift+Enter for a new line`)}
          </p>
        )}
      </form>
    </div>
  );
}
