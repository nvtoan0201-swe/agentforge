import { MessageSquare } from "lucide-react";
import { useState, type ReactNode } from "react";
import { Link, useParams, useSearchParams } from "react-router";

import { isApiError, NETWORK_ERROR_MESSAGE, traceIdOf } from "@/shared/api/errors";
import { useAuth } from "@/shared/auth/AuthProvider";
import { formatCents } from "@/shared/lib/money";
import {
  Badge,
  ErrorState,
  FactPill,
  Page,
  ScreenHeader,
  ScreenTabs,
  Spinner,
  Tip,
  shortNameOf,
  type FoxMood,
} from "@/shared/ui";

import {
  useChatMessages,
  useChatSessions,
  useOpenChatSession,
  useSendChatMessage,
  useTestChatProject,
  type ChatSession,
  type TestChatProject,
} from "../api";
import {
  ProjectDecisionActions,
  ProjectDecisionDialogs,
  ProjectDecisionsCard,
  useProjectDecisions,
} from "../components/ProjectDecisions";
import { ProjectNotes } from "../components/ProjectNotes";
import { TestConversation } from "../components/TestConversation";
import "./testchat.css";

function parseNotesPage(raw: string | null): number {
  const n = Number(raw);
  return Number.isInteger(n) && n > 0 ? n : 1;
}

function selectActiveSession(
  sessions: ChatSession[],
  selectedId: string | null,
  latestVersionNo: number,
): ChatSession | undefined {
  if (selectedId) {
    const selected = sessions.find((s) => s.id === selectedId);
    if (selected) return selected;
  }
  const openLatest = sessions.find((s) => s.status === "OPEN" && s.versionNo === latestVersionNo);
  if (openLatest) return openLatest;
  return sessions.find((s) => s.status === "OPEN") ?? sessions[0];
}

function clientTipFor(
  project: TestChatProject,
  activeSession: ChatSession | undefined,
  sending: boolean,
  hasSendError: boolean,
): { mood: FoxMood; text: ReactNode } {
  if (sending) {
    return {
      mood: "thinking",
      text: (
        <>
          Checking <b>your documents</b> and rules…
        </>
      ),
    };
  }
  if (hasSendError) {
    return {
      mood: "oops",
      text: (
        <>
          That reply failed — <b>not counted</b>.
        </>
      ),
    };
  }
  if (project.latestVersionNo === 0) {
    return {
      mood: "building",
      text: (
        <>
          {shortNameOf(project.builder.displayName)} is <b>building</b> your first version.
        </>
      ),
    };
  }
  if (project.status === "APPROVED") {
    return {
      mood: "happy",
      text: (
        <>
          Approved. Share it in <b>Delivery</b>.
        </>
      ),
    };
  }
  if (project.status === "REVISION_REQUESTED") {
    return {
      mood: "building",
      text: (
        <>
          Waiting for <b>{shortNameOf(project.builder.displayName)}</b> to submit the next version.
        </>
      ),
    };
  }
  if (activeSession && activeSession.messageCount >= activeSession.messageLimit) {
    return {
      mood: "waiting",
      text: (
        <>
          Session full. Open a <b>new session</b> to continue.
        </>
      ),
    };
  }
  return {
    mood: "waiting",
    text: (
      <>
        Ask what <b>your customers</b> would ask.
      </>
    ),
  };
}

function ReadOnlySummaryCard({
  project,
  isBuilder,
}: {
  project: TestChatProject;
  isBuilder: boolean;
}) {
  const escrowLabel =
    project.status === "APPROVED"
      ? "Paid"
      : project.status === "CANCELLED"
        ? "Refunded"
        : "On hold";

  return (
    <section className="card pad tc-side-card" aria-label="Project summary">
      <h2 className="st-t">Project summary</h2>
      <div>
        <div className="kv">
          <span>Client</span>
          <b>{project.client.displayName}</b>
        </div>
        <div className="kv">
          <span>Builder</span>
          <b>{project.builder.displayName}</b>
        </div>
        <div className="kv">
          <span>Changes left</span>
          <b>{project.revisionsLeft} of 2</b>
        </div>
        <div className="kv">
          <span>{escrowLabel}</span>
          <b className="num">{formatCents(project.priceCents)}</b>
        </div>
      </div>
      {isBuilder && (
        <Link className="btn btn-sec" to={`/projects/${project.id}/agent`}>
          Open agent editor
        </Link>
      )}
    </section>
  );
}

function TestChatWorkspace({
  project,
  notesPage,
  onNotesPageChange,
}: {
  project: TestChatProject;
  notesPage: number;
  onNotesPageChange: (page: number) => void;
}) {
  const { user } = useAuth();
  const isClient = user?.role === "CLIENT";
  const isBuilder = user?.role === "BUILDER";

  const [selectedSessionId, setSelectedSessionId] = useState<string | null>(null);

  const sessionsQuery = useChatSessions(project.id, isClient);
  const sessions = sessionsQuery.data ?? [];
  const activeSession = isClient
    ? selectActiveSession(sessions, selectedSessionId, project.latestVersionNo)
    : undefined;

  const messagesQuery = useChatMessages(
    project.id,
    activeSession?.id,
    isClient && Boolean(activeSession?.id),
  );
  const openSession = useOpenChatSession(project.id);
  const sendMessage = useSendChatMessage(project.id);
  const decisions = useProjectDecisions(project);

  const messages = messagesQuery.data ?? [];
  const messagesLeft = activeSession
    ? Math.max(0, activeSession.messageLimit - activeSession.messageCount)
    : null;

  async function handleOpenSession(): Promise<ChatSession> {
    sendMessage.reset();
    const created = await openSession.mutateAsync();
    setSelectedSessionId(created.id);
    return created;
  }

  async function handleSendMessage(content: string): Promise<void> {
    openSession.reset();
    let sessionId = activeSession?.id;
    if (!sessionId) {
      const created = await openSession.mutateAsync();
      setSelectedSessionId(created.id);
      sessionId = created.id;
    }
    await sendMessage.mutateAsync({ sessionId, content });
  }

  const tip = isClient
    ? clientTipFor(project, activeSession, sendMessage.isPending, Boolean(sendMessage.error))
    : isBuilder
      ? {
          mood: "idle" as const,
          text: (
            <>
              Use project notes to coordinate with <b>{project.client.displayName}</b>.
            </>
          ),
        }
      : {
          mood: "idle" as const,
          text: (
            <>
              Project notes are <b>read-only</b> for administrators.
            </>
          ),
        };

  return (
    <main className="pc pg-testchat">
      <ScreenHeader
        above={
          <nav aria-label="Breadcrumb" className="crumb2">
            <Link to="/projects">Projects</Link>
            <span aria-hidden>/</span>
            <Link to={`/projects/${project.id}`}>{project.title}</Link>
            <span aria-hidden>/</span>
            <b aria-current="page">Test chat</b>
          </nav>
        }
        title="Test chat"
        facts={
          <>
            <Badge kind={project.latestVersionNo > 0 ? "wait" : "neu"}>
              {project.latestVersionNo > 0
                ? `Version ${project.latestVersionNo}`
                : "No version yet"}
            </Badge>
            {isClient && messagesLeft !== null && activeSession && (
              <FactPill icon={MessageSquare}>
                {messagesLeft} of {activeSession.messageLimit} messages left
              </FactPill>
            )}
          </>
        }
        tip={<Tip mood={tip.mood}>{tip.text}</Tip>}
        actions={
          isClient ? <ProjectDecisionActions project={project} controller={decisions} /> : undefined
        }
      />

      <ScreenTabs
        label="Project sections"
        tabs={[
          { label: "Overview", to: `/projects/${project.id}`, active: false },
          { label: "Agent", to: `/projects/${project.id}/agent`, active: false },
          { label: "Documents", to: `/projects/${project.id}/documents`, active: false },
          { label: "Test chat", to: `/projects/${project.id}/chat`, active: true },
          { label: "Delivery", to: `/projects/${project.id}/delivery`, active: false },
        ]}
      />

      {isClient ? (
        <div className="g2">
          <TestConversation
            project={project}
            sessions={sessions}
            sessionsLoading={sessionsQuery.isPending}
            sessionsError={sessionsQuery.error}
            onRetrySessions={() => void sessionsQuery.refetch()}
            activeSession={activeSession}
            onSelectSession={(sessionId) => {
              sendMessage.reset();
              setSelectedSessionId(sessionId);
            }}
            messages={messages}
            messagesLoading={Boolean(activeSession?.id) && messagesQuery.isPending}
            messagesError={messagesQuery.error}
            onRetryMessages={() => void messagesQuery.refetch()}
            onOpenSession={handleOpenSession}
            openSessionPending={openSession.isPending}
            openSessionError={openSession.error}
            onSendMessage={handleSendMessage}
            sendPending={sendMessage.isPending}
            sendError={sendMessage.error}
            onClearSendError={() => sendMessage.reset()}
          />
          <div className="tc-side-col">
            <ProjectDecisionsCard project={project} controller={decisions} />
            <ProjectNotes
              projectId={project.id}
              canWrite={true}
              page={notesPage}
              onPageChange={onNotesPageChange}
            />
          </div>
          <ProjectDecisionDialogs project={project} controller={decisions} />
        </div>
      ) : (
        <div className="g2">
          <ProjectNotes
            projectId={project.id}
            canWrite={isBuilder}
            page={notesPage}
            onPageChange={onNotesPageChange}
          />
          <ReadOnlySummaryCard project={project} isBuilder={isBuilder} />
        </div>
      )}
    </main>
  );
}

export function TestChatPage() {
  const { id: projectId = "" } = useParams<{ id: string }>();
  const [searchParams, setSearchParams] = useSearchParams();
  const projectQuery = useTestChatProject(projectId);

  const notesPage = parseNotesPage(searchParams.get("notesPage"));

  function setNotesPage(page: number) {
    const next = new URLSearchParams(searchParams);
    if (page <= 1) next.delete("notesPage");
    else next.set("notesPage", String(page));
    setSearchParams(next);
  }

  if (projectQuery.isPending) {
    return (
      <Page width="wide">
        <Spinner size="lg" label="Loading test chat..." />
      </Page>
    );
  }

  if (projectQuery.isError) {
    const notFound = isApiError(projectQuery.error) && projectQuery.error.code === "NOT_FOUND";
    return (
      <Page width="wide">
        <ErrorState
          title={notFound ? "Project not found" : "We could not load test chat"}
          description={
            notFound
              ? "This project does not exist, or you are not one of its members."
              : isApiError(projectQuery.error)
                ? projectQuery.error.message
                : NETWORK_ERROR_MESSAGE
          }
          traceId={traceIdOf(projectQuery.error)}
          onRetry={notFound ? undefined : () => void projectQuery.refetch()}
        />
      </Page>
    );
  }

  return (
    <TestChatWorkspace
      project={projectQuery.data}
      notesPage={notesPage}
      onNotesPageChange={setNotesPage}
    />
  );
}
