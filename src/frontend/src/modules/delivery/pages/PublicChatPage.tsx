import { ArrowRight, FileText } from "lucide-react";
import { useEffect, useRef, useState, type FormEvent } from "react";
import { useParams, useSearchParams } from "react-router";

import { isApiError, NETWORK_ERROR_MESSAGE } from "@/shared/api/errors";
import { FoxStack, Spinner, type FoxMood } from "@/shared/ui";

import {
  usePublicAgent,
  useSendVisitorMessage,
  useStartConversation,
  useVisitorMessages,
  type Citation,
  type VisitorMessage,
} from "../publicApi";
import {
  clearStoredConversation,
  readStoredConversation,
  saveStoredConversation,
  type StoredConversation,
} from "../publicStorage";
import "./public-chat.css";

const MAX_MESSAGE_LENGTH = 2000;
const UNAVAILABLE_MESSAGE = "This assistant is temporarily unavailable.";

function uniqueSourceNames(citations: Citation[]): string[] {
  const seen = new Set<string>();
  for (const citation of citations) {
    if (citation.fileName) {
      seen.add(citation.fileName);
    }
  }
  return Array.from(seen);
}

function makeUserMessage(content: string): VisitorMessage {
  return {
    id: `local-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`,
    role: "USER",
    content,
    citations: [],
    handoff: false,
    createdAt: new Date().toISOString(),
  };
}

interface PublicChatViewProps {
  publicKey: string;
  isEmbed: boolean;
  parentOrigin: string | null;
}

function PublicChatView({ publicKey, isEmbed, parentOrigin }: PublicChatViewProps) {
  const agentQuery = usePublicAgent(publicKey);
  const startConversation = useStartConversation(publicKey);
  const sendMessage = useSendVisitorMessage(publicKey);

  const [conversation, setConversation] = useState<StoredConversation | null>(() =>
    readStoredConversation(publicKey),
  );
  const [shouldLoadHistory, setShouldLoadHistory] = useState<boolean>(() => conversation !== null);
  const [messages, setMessages] = useState<VisitorMessage[]>([]);
  const [draft, setDraft] = useState("");
  const [pendingUserText, setPendingUserText] = useState<string | null>(null);
  const [sendError, setSendError] = useState<string | null>(null);
  const [unavailable, setUnavailable] = useState(false);
  const [notFound, setNotFound] = useState(false);
  const [originBlocked, setOriginBlocked] = useState(false);
  const [limitReached, setLimitReached] = useState(false);

  const messagesEndRef = useRef<HTMLDivElement | null>(null);
  const inputRef = useRef<HTMLInputElement | null>(null);

  const historyQuery = useVisitorMessages(
    publicKey,
    conversation?.conversationId ?? null,
    conversation?.conversationToken ?? null,
    agentQuery.isSuccess && shouldLoadHistory,
  );

  useEffect(() => {
    if (historyQuery.isSuccess && shouldLoadHistory) {
      setMessages(historyQuery.data);
      setShouldLoadHistory(false);
    }
  }, [historyQuery.data, historyQuery.isSuccess, shouldLoadHistory]);

  useEffect(() => {
    if (!historyQuery.isError || !shouldLoadHistory) {
      return;
    }
    if (isApiError(historyQuery.error)) {
      if (historyQuery.error.code === "CONVERSATION_NOT_FOUND") {
        clearStoredConversation(publicKey);
        setConversation(null);
        setMessages([]);
        setShouldLoadHistory(false);
        return;
      }
      if (historyQuery.error.code === "DEPLOYMENT_NOT_FOUND") {
        setNotFound(true);
        setShouldLoadHistory(false);
        return;
      }
      setSendError(historyQuery.error.message);
    } else {
      setSendError(NETWORK_ERROR_MESSAGE);
    }
    setShouldLoadHistory(false);
  }, [historyQuery.error, historyQuery.isError, publicKey, shouldLoadHistory]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView?.({ block: "end" });
  }, [messages.length, pendingUserText]);

  const shellClass = isEmbed
    ? "pg-publicchat pg-publicchat-embed"
    : "pg-publicchat pg-publicchat-page";
  const isAgentNotFound =
    notFound ||
    !publicKey ||
    (agentQuery.isError &&
      isApiError(agentQuery.error) &&
      agentQuery.error.code === "DEPLOYMENT_NOT_FOUND");

  if (agentQuery.isLoading) {
    return (
      <main className={shellClass} aria-label="Public assistant">
        <section className="wid" aria-live="polite">
          <div className="pc-state">
            <Spinner />
            <p className="pc-state-body">Loading assistant…</p>
          </div>
          <div className="wid-f">
            <FoxStack mood="idle" fh={22} />
            <span>Powered by AgentForge</span>
          </div>
        </section>
      </main>
    );
  }

  if (isAgentNotFound) {
    return (
      <main className={shellClass} aria-label="Assistant not found">
        <section className="wid">
          <div className="pc-state">
            <FoxStack mood="oops" fh={52} />
            <h1 className="pc-state-title">Assistant not found</h1>
            <p className="pc-state-body">
              This chat link does not exist or is no longer available.
            </p>
          </div>
          <div className="wid-f">
            <FoxStack mood="oops" fh={22} />
            <span>Powered by AgentForge</span>
          </div>
        </section>
      </main>
    );
  }

  if (agentQuery.isError || !agentQuery.data) {
    const errorMessage = isApiError(agentQuery.error)
      ? agentQuery.error.message
      : NETWORK_ERROR_MESSAGE;
    return (
      <main className={shellClass} aria-label="Could not load assistant">
        <section className="wid">
          <div className="pc-state">
            <FoxStack mood="oops" fh={52} />
            <h1 className="pc-state-title">Could not load assistant</h1>
            <p className="pc-state-body">{errorMessage}</p>
            <button
              type="button"
              className="btn btn-sec"
              onClick={() => {
                void agentQuery.refetch();
              }}
            >
              Try again
            </button>
          </div>
          <div className="wid-f">
            <FoxStack mood="oops" fh={22} />
            <span>Powered by AgentForge</span>
          </div>
        </section>
      </main>
    );
  }

  const agent = agentQuery.data;
  const agentUnavailable = !agent.available || unavailable;
  const isSending = pendingUserText !== null;
  const composerDisabled = isSending || agentUnavailable || originBlocked || limitReached;
  const initial = agent.name.trim().charAt(0).toUpperCase() || "A";
  const subtitle = agent.description.trim() || "Usually replies instantly";
  const channel = isEmbed ? "WIDGET" : "LINK";

  let foxMood: FoxMood = "idle";
  if (isSending) {
    foxMood = "thinking";
  } else if (sendError || agentUnavailable || originBlocked) {
    foxMood = "oops";
  } else if (limitReached) {
    foxMood = "waiting";
  }

  async function startFreshConversation(): Promise<StoredConversation> {
    const started = await startConversation.mutateAsync({
      channel,
      parentOrigin,
    });
    const next: StoredConversation = {
      conversationId: started.conversationId,
      conversationToken: started.conversationToken,
    };
    saveStoredConversation(publicKey, next);
    setConversation(next);
    setShouldLoadHistory(false);
    return next;
  }

  function handleStartNewConversation() {
    clearStoredConversation(publicKey);
    setConversation(null);
    setMessages([]);
    setLimitReached(false);
    setSendError(null);
    setShouldLoadHistory(false);
    inputRef.current?.focus();
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const content = draft.trim();
    if (!content || content.length > MAX_MESSAGE_LENGTH || composerDisabled) {
      return;
    }

    setPendingUserText(content);
    setDraft("");
    setSendError(null);

    try {
      let active = conversation ?? (await startFreshConversation());
      let restarted = conversation === null;
      let reply: VisitorMessage;

      try {
        reply = await sendMessage.mutateAsync({
          conversationId: active.conversationId,
          conversationToken: active.conversationToken,
          content,
        });
      } catch (err) {
        if (isApiError(err) && err.code === "CONVERSATION_NOT_FOUND") {
          clearStoredConversation(publicKey);
          setConversation(null);
          active = await startFreshConversation();
          restarted = true;
          reply = await sendMessage.mutateAsync({
            conversationId: active.conversationId,
            conversationToken: active.conversationToken,
            content,
          });
        } else {
          throw err;
        }
      }

      const userMessage = makeUserMessage(content);
      setMessages((prev) => (restarted ? [userMessage, reply] : [...prev, userMessage, reply]));
    } catch (err) {
      if (isApiError(err)) {
        if (err.code === "DEPLOYMENT_UNAVAILABLE") {
          setUnavailable(true);
        } else if (err.code === "DEPLOYMENT_NOT_FOUND") {
          setNotFound(true);
        } else if (err.code === "DEPLOYMENT_ORIGIN_NOT_ALLOWED") {
          setOriginBlocked(true);
        } else if (err.code === "CONVERSATION_MESSAGE_LIMIT") {
          setLimitReached(true);
          setDraft(content);
        } else {
          setDraft(content);
          setSendError(err.message);
        }
      } else {
        setDraft(content);
        setSendError(NETWORK_ERROR_MESSAGE);
      }
    } finally {
      setPendingUserText(null);
    }
  }

  return (
    <main className={shellClass} aria-label={agent.name}>
      <section className="wid">
        {!isEmbed && (
          <header className="wid-h">
            <span className="wav" aria-hidden="true">
              {initial}
            </span>
            <div className="wid-meta">
              <h1 className="wid-title">{agent.name}</h1>
              <span className="wid-sub">{subtitle}</span>
            </div>
          </header>
        )}

        <div className="wid-m" aria-live="polite">
          {agent.welcomeMessage.trim().length > 0 && (
            <div className="bub a">{agent.welcomeMessage}</div>
          )}

          {messages.map((message) => {
            if (message.role === "USER") {
              return (
                <div key={message.id} className="bub u">
                  {message.content}
                </div>
              );
            }
            const sources = uniqueSourceNames(message.citations);
            return (
              <div key={message.id} className="pc-turn">
                <div className="bub a">{message.content}</div>
                {sources.length > 0 && (
                  <div className="pc-sources">
                    {sources.map((fileName) => (
                      <span key={fileName} className="srcc">
                        <FileText size={12} aria-hidden />
                        Source: {fileName}
                      </span>
                    ))}
                  </div>
                )}
                {message.handoff && <div className="note2">Handed off to a person</div>}
              </div>
            );
          })}

          {pendingUserText && (
            <>
              <div className="bub u">{pendingUserText}</div>
              <div className="bub a pc-typing" aria-label="Assistant is typing">
                <i />
                <i />
                <i />
              </div>
            </>
          )}
          <div ref={messagesEndRef} />
        </div>

        {agentUnavailable && (
          <div className="pc-banner" role="status">
            {UNAVAILABLE_MESSAGE}
          </div>
        )}

        {!agentUnavailable && originBlocked && (
          <div className="pc-alert" role="alert">
            This assistant cannot be used on this website.
          </div>
        )}

        {!agentUnavailable && !originBlocked && limitReached && (
          <div className="pc-banner" role="status">
            <span>This conversation reached the 50-message limit.</span>
            <button
              type="button"
              className="btn btn-sec pc-new-btn"
              onClick={handleStartNewConversation}
            >
              Start a new conversation
            </button>
          </div>
        )}

        {sendError && !agentUnavailable && !originBlocked && (
          <div className="pc-alert" role="alert">
            {sendError}
          </div>
        )}

        <form className="wid-in" aria-label="Send a message" onSubmit={handleSubmit}>
          <input
            ref={inputRef}
            type="text"
            className="wid-input"
            aria-label="Message"
            placeholder="Type a message…"
            value={draft}
            onChange={(event) => setDraft(event.target.value)}
            disabled={composerDisabled}
            maxLength={MAX_MESSAGE_LENGTH}
          />
          <button
            type="submit"
            className="wid-send"
            aria-label="Send"
            disabled={composerDisabled || draft.trim().length === 0}
          >
            <ArrowRight size={14} aria-hidden />
          </button>
        </form>

        <div className="wid-f">
          <FoxStack mood={foxMood} fh={22} />
          <span>Powered by AgentForge</span>
        </div>
      </section>
    </main>
  );
}

/** Public visitor chat page for `/a/:publicKey` (both standalone link and iframe `?embed=1`). */
export function PublicChatPage() {
  const { publicKey = "" } = useParams();
  const [searchParams] = useSearchParams();
  const embedParam = searchParams.get("embed");
  const isEmbed = embedParam === "1" || embedParam === "true";
  const parentOrigin = isEmbed ? searchParams.get("origin") || null : null;

  return (
    <div className="af">
      <PublicChatView
        key={publicKey}
        publicKey={publicKey}
        isEmbed={isEmbed}
        parentOrigin={parentOrigin}
      />
    </div>
  );
}
