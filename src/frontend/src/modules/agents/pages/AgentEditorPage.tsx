import { zodResolver } from "@hookform/resolvers/zod";
import { ArrowRight, Check, CircleCheck, Upload } from "lucide-react";
import { useEffect, useRef, useState, type ReactNode } from "react";
import { FormProvider, useForm, useWatch, type Path, type UseFormReturn } from "react-hook-form";
import { Link, useBlocker, useParams, useSearchParams } from "react-router";

import { isApiError, traceIdOf } from "@/shared/api/errors";
import { TOAST_ON_ERROR } from "@/shared/api/query-meta";
import { useAuth } from "@/shared/auth/AuthProvider";
import { formatDateTime, formatShortDate } from "@/shared/lib/dates";
import { cn } from "@/shared/lib/utils";
import {
  Button,
  ConfirmDialog,
  EmptyState,
  ErrorState,
  Page,
  FoxStack,
  Spinner,
  StatusBadge,
  StatusPill,
  Table,
  TextArea,
  TextField,
  ScreenHeader,
  Tip,
  toast,
} from "@/shared/ui";

import {
  useAgentVersion,
  useAgentWorkspace,
  useImportSkill,
  useLibrarySkills,
  useProjectDocuments,
  useSaveDraft,
  useSaveSkillToLibrary,
  useStartFromTemplate,
  useSubmitVersion,
  useTemplates,
  type AgentConfig,
  type AgentWorkspace,
  type ProjectDocument,
} from "../api";
import { ActionsField } from "../components/ActionsField";
import { AgentConfigView } from "../components/AgentConfigView";
import { DocumentPicker } from "../components/DocumentPicker";
import { HandoffRulesField, SampleAnswersField } from "../components/ListFields";
import { SkillsField } from "../components/SkillsField";
import {
  agentFormSchema,
  configFieldToFormPath,
  configToForm,
  formToConfig,
  LIMITS,
  type AgentFormValues,
} from "../schemas";
import "./editor.css";

type Version = AgentWorkspace["versions"][number];

function versionParam(value: string | null): number | null {
  const parsed = Number(value);
  return Number.isInteger(parsed) && parsed > 0 ? parsed : null;
}

function isBlankDraft(workspace: AgentWorkspace): boolean {
  const draft = workspace.draftConfig;
  return (
    workspace.latestVersionNo === 0 &&
    workspace.templateId === null &&
    draft !== null &&
    !draft.instructions &&
    draft.sampleAnswers.length + draft.handoffRules.length + draft.apiActions.length === 0 &&
    draft.skills.length + draft.documentIds.length === 0
  );
}

export function AgentEditorPage() {
  const { id: projectId = "" } = useParams<{ id: string }>();
  const { user } = useAuth();
  const isBuilder = user?.role === "BUILDER";
  const workspace = useAgentWorkspace(projectId);
  const documents = useProjectDocuments(projectId, TOAST_ON_ERROR);

  if (workspace.isPending) {
    return (
      <Page width="wide">
        <Spinner size="lg" label="Loading the agent..." />
      </Page>
    );
  }
  if (workspace.isError) {
    const notFound = isApiError(workspace.error) && workspace.error.code === "NOT_FOUND";
    return (
      <Page width="wide">
        <ErrorState
          title={notFound ? "Project not found" : "We could not load the agent"}
          description={
            notFound
              ? "This project does not exist, or you are not one of its members."
              : "Check your connection and try again."
          }
          traceId={traceIdOf(workspace.error)}
          onRetry={() => void workspace.refetch()}
        />
      </Page>
    );
  }

  const docs = documents.data ?? [];
  const draft = workspace.data.draftConfig;
  return isBuilder && draft ? (
    <BuilderEditor
      projectId={projectId}
      workspace={workspace.data}
      draft={draft}
      documents={docs}
    />
  ) : (
    <VersionsOnly projectId={projectId} workspace={workspace.data} documents={docs} />
  );
}

/** The client's view: every submitted version, read-only. */
function VersionsOnly({
  projectId,
  workspace,
  documents,
}: {
  projectId: string;
  workspace: AgentWorkspace;
  documents: ProjectDocument[];
}) {
  const [searchParams] = useSearchParams();
  const selected = versionParam(searchParams.get("version")) ?? workspace.latestVersionNo;
  const version = useAgentVersion(projectId, selected || null);

  return (
    <main className="pc">
      <ScreenHeader
        above={
          <nav aria-label="Breadcrumb" className="crumb2">
            <Link to="/projects">Projects</Link>
            <span aria-hidden>/</span>
            <Link to={`/projects/${projectId}`}>Project</Link>
            <span aria-hidden>/</span>
            <b aria-current="page">Agent</b>
          </nav>
        }
        title="Agent versions"
        tip={
          workspace.versions.length > 0 ? (
            <Tip mood="idle">
              Each version stays <b>exactly as sent</b>. Try the latest in the project.
            </Tip>
          ) : undefined
        }
        actions={
          <Link className="btn btn-sec" to={`/projects/${projectId}`}>
            Back to the project
          </Link>
        }
      />
      {workspace.versions.length === 0 ? (
        <EmptyState
          mascot="building"
          title="No version submitted yet"
          description="The builder is still configuring the agent. You can already upload documents for it."
          action={
            <Link className="btn btn-sec" to={`/projects/${projectId}/documents`}>
              Upload documents
            </Link>
          }
        />
      ) : (
        <div className="g2">
          {version.isPending ? (
            <Spinner label="Loading the version..." />
          ) : version.data ? (
            <section className="card pad" aria-label={`Version ${version.data.versionNo}`}>
              <div
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "center",
                  marginBottom: 12,
                }}
              >
                <h2 className="st-t">Version {version.data.versionNo}</h2>
                <StatusBadge status={version.data.status} />
              </div>
              <AgentConfigView config={version.data.config} documents={documents} />
            </section>
          ) : (
            <ErrorState
              title="We could not load this version"
              onRetry={() => void version.refetch()}
            />
          )}
          <VersionsTable projectId={projectId} versions={workspace.versions} selected={selected} />
        </div>
      )}
    </main>
  );
}

function VersionsTable({
  projectId,
  versions,
  selected,
}: {
  projectId: string;
  versions: Version[];
  selected: number | null;
}) {
  return (
    <Table
      caption="Submitted versions"
      rows={versions}
      rowKey={(version) => version.versionNo}
      empty="No version submitted yet."
      columns={[
        { key: "versionNo", header: "Version", render: (v) => `Version ${v.versionNo}` },
        { key: "status", header: "Status", render: (v) => <StatusBadge status={v.status} /> },
        { key: "submittedAt", header: "Submitted", render: (v) => formatDateTime(v.submittedAt) },
        {
          key: "view",
          header: <span className="sr-only">Actions</span>,
          align: "end",
          render: (v) =>
            v.versionNo === selected ? (
              <span className="text-body-sm text-ink-muted">Shown</span>
            ) : (
              <Link
                className="text-forge-ink underline"
                to={`/projects/${projectId}/agent?version=${v.versionNo}`}
              >
                View
              </Link>
            ),
        },
      ]}
    />
  );
}

/** Shows AGENT_CONFIG_INVALID details under their fields; returns the other messages. */
function applyConfigErrors(form: UseFormReturn<AgentFormValues>, error: unknown): string[] {
  if (!isApiError(error)) return ["Something went wrong. Please try again."];
  if (error.code !== "AGENT_CONFIG_INVALID" && error.code !== "VALIDATION_FAILED") {
    return [error.message];
  }
  for (const detail of error.details) {
    const path = configFieldToFormPath(detail.field);
    if (path)
      form.setError(path as Path<AgentFormValues>, { type: "server", message: detail.issue });
  }
  return [error.message];
}

function BuilderEditor({
  projectId,
  workspace,
  draft,
  documents,
}: {
  projectId: string;
  workspace: AgentWorkspace;
  draft: AgentConfig;
  documents: ProjectDocument[];
}) {
  const [searchParams] = useSearchParams();
  const viewedVersion = versionParam(searchParams.get("version"));
  const version = useAgentVersion(projectId, viewedVersion);
  const templates = useTemplates(true);
  const library = useLibrarySkills(TOAST_ON_ERROR);
  const saveDraft = useSaveDraft(projectId);
  const startFromTemplate = useStartFromTemplate(projectId);
  const importSkill = useImportSkill(projectId);
  const saveSkill = useSaveSkillToLibrary();
  const submitVersion = useSubmitVersion(projectId);
  const [errors, setErrors] = useState<string[]>([]);
  const [confirmSubmit, setConfirmSubmit] = useState(false);
  const [scratch, setScratch] = useState(false);

  const form = useForm<AgentFormValues>({
    resolver: zodResolver(agentFormSchema),
    defaultValues: configToForm(draft),
  });
  const { isDirty } = form.formState;

  // Load a newer draft from the server (template, import), but never over unsaved edits.
  const loadedAt = useRef(workspace.updatedAt);
  useEffect(() => {
    if (workspace.updatedAt !== loadedAt.current && workspace.draftConfig && !isDirty) {
      loadedAt.current = workspace.updatedAt;
      form.reset(configToForm(workspace.draftConfig));
    }
  }, [workspace, isDirty, form]);

  useEffect(() => {
    if (!isDirty) return;
    const warn = (event: BeforeUnloadEvent) => event.preventDefault();
    window.addEventListener("beforeunload", warn);
    return () => window.removeEventListener("beforeunload", warn);
  }, [isDirty]);
  const blocker = useBlocker(
    ({ currentLocation, nextLocation }) =>
      isDirty && currentLocation.pathname !== nextLocation.pathname,
  );

  const pending =
    saveDraft.isPending ||
    startFromTemplate.isPending ||
    importSkill.isPending ||
    saveSkill.isPending ||
    submitVersion.isPending;

  function loadWorkspace(next: AgentWorkspace) {
    loadedAt.current = next.updatedAt;
    if (next.draftConfig) form.reset(configToForm(next.draftConfig));
  }

  /** Saves the form when it has unsaved changes, then runs `then`. */
  function saveThen(then: () => void, announce = false) {
    setErrors([]);
    void form.handleSubmit((values) => {
      if (!form.formState.isDirty && !announce) {
        then();
        return;
      }
      saveDraft.mutate(formToConfig(values), {
        onSuccess: (next) => {
          loadWorkspace(next);
          if (announce) toast.success("Draft saved");
          then();
        },
        onError: (error) => setErrors(applyConfigErrors(form, error)),
      });
    })();
  }

  function requestSubmit() {
    setErrors([]);
    void form.handleSubmit((values) => {
      const problems = submitProblems(values, documents);
      if (problems.length > 0) {
        setErrors(problems);
        return;
      }
      setConfirmSubmit(true);
    })();
  }

  function submit() {
    saveThen(() =>
      submitVersion.mutate(undefined, {
        onSuccess: (created) => {
          setConfirmSubmit(false);
          toast.success(`Version ${created.versionNo} submitted`);
        },
        onError: (error) => {
          setConfirmSubmit(false);
          setErrors(applyConfigErrors(form, error));
        },
      }),
    );
  }

  function applyTemplate(templateId: string) {
    startFromTemplate.mutate(templateId, {
      onSuccess: (next) => {
        loadWorkspace(next);
        toast.success("Template loaded");
      },
      onError: (error) => setErrors(applyConfigErrors(form, error)),
    });
  }

  function saveToLibrary(skillKey: string) {
    saveThen(() =>
      saveSkill.mutate(
        { projectId, skillKey },
        {
          onSuccess: (skill) => toast.success(`“${skill.name}” saved to your library`),
          onError: (error) =>
            setErrors([isApiError(error) ? error.message : "Could not save the skill."]),
        },
      ),
    );
  }

  function importFromLibrary(librarySkillId: string) {
    saveThen(() =>
      importSkill.mutate(librarySkillId, {
        onSuccess: (next) => {
          loadWorkspace(next);
          toast.success("Skill imported");
        },
        onError: (error) => setErrors(applyConfigErrors(form, error)),
      }),
    );
  }

  const showTemplates = isBlankDraft(workspace) && !scratch && !isDirty;
  const nextVersion = workspace.latestVersionNo + 1;
  const lastVersion = workspace.versions[0];

  return (
    <main className="pg-editor">
      <div className="etop">
        <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
          <nav aria-label="Breadcrumb" className="crumb">
            <Link to="/projects">Projects</Link>/<Link to={`/projects/${projectId}`}>Project</Link>/
            <b aria-current="page">Agent</b>
          </nav>
          <div style={{ display: "flex", alignItems: "center", gap: 12, flexWrap: "wrap" }}>
            <h1>{draft.name}</h1>
            <span className="saved">
              {isDirty ? (
                "Unsaved changes"
              ) : (
                <>
                  <Check aria-hidden width={13} height={13} />
                  Saved
                </>
              )}
            </span>
            <span className="vchip2">Next: V{nextVersion}</span>
          </div>
        </div>
        <div style={{ marginLeft: "auto" }} className="ftipc">
          {lastVersion?.status === "CHANGES_REQUESTED" ? (
            <Tip mood="thinking" fh={58}>
              The client asked for <b>changes to V{lastVersion.versionNo}</b>. Fix them, then submit
              V{nextVersion}.
            </Tip>
          ) : lastVersion?.status === "SUBMITTED" ? (
            <Tip mood="waiting" fh={58}>
              <b>V{lastVersion.versionNo}</b> is with the client for review.
            </Tip>
          ) : (
            <Tip mood="building" fh={58}>
              Fill the sections, then <b>submit V{nextVersion}</b>.
            </Tip>
          )}
        </div>
      </div>

      {viewedVersion && (
        <section className="card pad viewing" aria-label={`Version ${viewedVersion}`}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <h2 className="st-t">Version {viewedVersion} (read-only)</h2>
            <Link className="btn btn-sec" to={`/projects/${projectId}/agent`}>
              Close
            </Link>
          </div>
          {version.data ? (
            <AgentConfigView config={version.data.config} documents={documents} />
          ) : (
            <Spinner label="Loading the version..." />
          )}
        </section>
      )}

      <FormProvider {...form}>
        <div className="ed">
          <EditorToc form={form} documents={documents} />

          <form
            aria-label="Agent configuration"
            onSubmit={(event) => {
              event.preventDefault();
              saveThen(() => undefined, true);
            }}
            noValidate
          >
            {showTemplates && (
              <section className="sec2" id="sec-template">
                <div className="sh">
                  <span className="no">00</span>
                  <h2>Start from a template</h2>
                  <button type="button" className="ghostb act" onClick={() => setScratch(true)}>
                    Start from scratch
                  </button>
                </div>
                <p className="sec-help">
                  A template fills in instructions, rules and actions you can change.
                </p>
                <div className="tpl">
                  {(templates.data ?? []).map((template) => (
                    <div key={template.id} className="tpl-c">
                      <b>{template.name}</b>
                      <p>{template.description}</p>
                      <Button
                        size="sm"
                        className="self-start"
                        disabled={pending}
                        onClick={() => applyTemplate(template.id)}
                      >
                        Use this template
                      </Button>
                    </div>
                  ))}
                </div>
              </section>
            )}

            <EditorSection
              no="01"
              id="general"
              title="General"
              help="How the agent introduces itself."
            >
              <TextField
                label="Name"
                error={form.formState.errors.name?.message}
                {...form.register("name")}
              />
              <TextArea
                label="Description"
                optional
                rows={2}
                maxLength={LIMITS.description}
                error={form.formState.errors.description?.message}
                {...form.register("description")}
              />
            </EditorSection>
            <EditorSection
              no="02"
              id="instructions"
              title="Instructions"
              help="What the agent does, its tone and what it must not do. Required to submit."
            >
              <TextArea
                label="Agent instructions"
                rows={8}
                maxLength={LIMITS.instructions}
                error={form.formState.errors.instructions?.message}
                {...form.register("instructions")}
              />
            </EditorSection>
            <EditorSection
              no="03"
              id="samples"
              title="Sample answers"
              help="Examples of good answers to common questions."
            >
              <SampleAnswersField />
            </EditorSection>
            <EditorSection
              no="04"
              id="handoff"
              title="Hand off to a person"
              help="When a person should take over, the agent shows your message instead of an answer."
            >
              <HandoffRulesField />
            </EditorSection>
            <EditorSection
              no="05"
              id="actions"
              title="Actions"
              help="Services the agent may call. The test chat uses the mock response."
            >
              <ActionsField name="apiActions" />
            </EditorSection>
            <EditorSection
              no="06"
              id="skills"
              title="Skills"
              help="Split the agent into skills; each is used only when a question matches it."
            >
              <SkillsField
                projectId={projectId}
                documents={documents}
                librarySkills={library.data ?? []}
                pending={pending}
                onSaveToLibrary={saveToLibrary}
                onImport={importFromLibrary}
              />
            </EditorSection>
            <EditorSection
              no="07"
              id="documents"
              title="Documents"
              help="The documents the agent searches for answers."
              action={
                <Link className="ghostb act" to={`/projects/${projectId}/documents`}>
                  <Upload aria-hidden width={14} height={14} />
                  Upload
                </Link>
              }
            >
              <DocumentPicker
                name="documentIds"
                label="Documents the agent searches"
                documents={documents}
                projectId={projectId}
              />
            </EditorSection>
          </form>

          <aside className="rp">
            <SubmitPanel
              documents={documents}
              errors={errors}
              pending={pending}
              nextVersion={nextVersion}
              onSave={() => saveThen(() => undefined, true)}
              onSubmit={requestSubmit}
            />
            <div className="panel2">
              <div className="ph2">
                <b>Versions</b>
                <span className="u">{workspace.versions.length} sent</span>
              </div>
              <div className="vl">
                {workspace.versions.length === 0 ? (
                  <span className="vrow" style={{ color: "var(--muted)" }}>
                    Nothing sent yet.
                  </span>
                ) : (
                  workspace.versions.map((v) => (
                    <Link
                      key={v.versionNo}
                      to={`/projects/${projectId}/agent?version=${v.versionNo}`}
                      aria-current={v.versionNo === viewedVersion ? "page" : undefined}
                    >
                      <span className="vchip2">V{v.versionNo}</span>
                      <span style={{ flex: 1 }}>{formatShortDate(v.submittedAt)}</span>
                      <StatusPill status={v.status}>
                        {v.status === "CHANGES_REQUESTED"
                          ? "Changes"
                          : v.status === "APPROVED"
                            ? "Approved"
                            : "In review"}
                      </StatusPill>
                    </Link>
                  ))
                )}
              </div>
            </div>
            <Link className="btn btn-sec" to={`/projects/${projectId}`}>
              Try it in the project
              <ArrowRight aria-hidden width={15} height={15} />
            </Link>
          </aside>
        </div>
      </FormProvider>

      <ConfirmDialog
        open={confirmSubmit}
        onOpenChange={setConfirmSubmit}
        title={`Submit version ${nextVersion}?`}
        description={
          <p>
            The client will test this version. A submitted version cannot be changed; you can submit
            a new one if the client requests changes.
          </p>
        }
        confirmLabel="Submit version"
        cancelLabel="Keep editing"
        tone="primary"
        pending={pending}
        onConfirm={submit}
      />
      <ConfirmDialog
        open={blocker.state === "blocked"}
        onOpenChange={(open) => {
          if (!open && blocker.state === "blocked") blocker.reset();
        }}
        title="Leave without saving?"
        description={<p>Your changes to the agent are not saved yet.</p>}
        confirmLabel="Leave page"
        cancelLabel="Stay and save"
        onConfirm={() => blocker.proceed?.()}
      />
    </main>
  );
}

function EditorSection({
  no,
  id,
  title,
  help,
  action,
  children,
}: {
  no: string;
  id: string;
  title: string;
  help: string;
  action?: ReactNode;
  children: ReactNode;
}) {
  return (
    <section className="sec2" id={`sec-${id}`} aria-labelledby={`sec-${id}-h`}>
      <div className="sh">
        <span className="no">{no}</span>
        <h2 id={`sec-${id}-h`}>{title}</h2>
        {action}
      </div>
      <p className="sec-help">{help}</p>
      <div className="sec-body">{children}</div>
    </section>
  );
}

const TOC = [
  ["general", "General"],
  ["instructions", "Instructions"],
  ["samples", "Samples"],
  ["handoff", "Handoff"],
  ["actions", "Actions"],
  ["skills", "Skills"],
  ["documents", "Documents"],
] as const;

function EditorToc({
  form,
  documents,
}: {
  form: UseFormReturn<AgentFormValues>;
  documents: ProjectDocument[];
}) {
  const values = useWatch({ control: form.control });
  const [active, setActive] = useState<string>("general");
  const counts: Record<(typeof TOC)[number][0], { n: string; done: boolean }> = {
    general: { n: "", done: Boolean(values.name?.trim()) },
    instructions: { n: "", done: Boolean(values.instructions?.trim()) },
    samples: {
      n: String(values.sampleAnswers?.length ?? 0),
      done: (values.sampleAnswers?.length ?? 0) > 0,
    },
    handoff: {
      n: String(values.handoffRules?.length ?? 0),
      done: (values.handoffRules?.length ?? 0) > 0,
    },
    actions: {
      n: String(values.apiActions?.length ?? 0),
      done: (values.apiActions?.length ?? 0) > 0,
    },
    skills: { n: String(values.skills?.length ?? 0), done: (values.skills?.length ?? 0) > 0 },
    documents: {
      n: String(values.documentIds?.length ?? 0),
      done:
        (values.documentIds?.length ?? 0) > 0 &&
        documents
          .filter((d) => values.documentIds?.includes(d.id))
          .every((d) => d.status === "READY"),
    },
  };
  return (
    <nav className="toc" aria-label="Agent sections">
      {TOC.map(([key, name]) => (
        <button
          key={key}
          type="button"
          className={cn(active === key && "on")}
          onClick={() => {
            setActive(key);
            document
              .getElementById(`sec-${key}`)
              ?.scrollIntoView({ behavior: "smooth", block: "start" });
          }}
        >
          <span className={cn("tk", counts[key].done ? "done" : "todo")}>
            {counts[key].done ? <Check aria-hidden width={11} height={11} strokeWidth={3} /> : ""}
          </span>
          {name}
          <span className="cnt">{counts[key].n}</span>
        </button>
      ))}
    </nav>
  );
}

function SubmitPanel({
  documents,
  errors,
  pending,
  nextVersion,
  onSave,
  onSubmit,
}: {
  documents: ProjectDocument[];
  errors: string[];
  pending: boolean;
  nextVersion: number;
  onSave: () => void;
  onSubmit: () => void;
}) {
  const values = useWatch<AgentFormValues>();
  const used = new Set([
    ...(values.documentIds ?? []),
    ...(values.skills ?? []).flatMap((skill) => skill?.documentIds ?? []),
  ]);
  const checks = [
    { label: "Instructions written", ok: Boolean(values.instructions?.trim()) },
    { label: "Sample answers added", ok: (values.sampleAnswers?.length ?? 0) > 0 },
    {
      label: "All documents ready",
      ok: documents.filter((d) => used.has(d.id)).every((d) => d.status === "READY"),
    },
  ];
  const ready = checks.filter((c) => c.ok).length;
  return (
    <div className="panel2">
      <div className="ph2">
        <b>Ready to submit</b>
        <span className="u">
          {ready} of {checks.length}
        </span>
      </div>
      <div className="ck">
        {checks.map((c) => (
          <div key={c.label} className="i">
            <span className={cn("d", c.ok ? "ok" : "wt")}>
              {c.ok ? <CircleCheck aria-hidden width={12} height={12} /> : null}
            </span>
            {c.label}
          </div>
        ))}
      </div>
      {errors.length > 0 && (
        <div className="errs" role="alert" style={{ margin: "0 16px 12px" }}>
          <b>Fix this to continue</b>
          <ul>
            {errors.map((e) => (
              <li key={e}>{e}</li>
            ))}
          </ul>
        </div>
      )}
      <div className="subwrap">
        <div className="fox-slot">
          <FoxStack
            mood={pending ? "building" : ready === checks.length ? "happy" : "thinking"}
            fh={64}
          />
        </div>
        <div style={{ display: "flex", flexDirection: "column", gap: 8, flex: 1 }}>
          <button type="button" className="btn btn-sec" disabled={pending} onClick={onSave}>
            Save draft
          </button>
          <button type="button" className="btn btn-primary" disabled={pending} onClick={onSubmit}>
            Submit version
          </button>
          <span style={{ fontSize: 12, color: "var(--muted)", textAlign: "center" }}>
            Sends V{nextVersion} to the client
          </span>
        </div>
      </div>
    </div>
  );
}

/** Checks the server repeats on submit, shown before the request is sent. */
function submitProblems(values: AgentFormValues, documents: ProjectDocument[]): string[] {
  const problems: string[] = [];
  if (!values.instructions.trim())
    problems.push("Write the agent's instructions before submitting.");
  const used = new Set([
    ...values.documentIds,
    ...values.skills.flatMap((skill) => skill.documentIds),
  ]);
  const notReady = documents.filter((d) => used.has(d.id) && d.status !== "READY");
  if (notReady.length > 0) {
    problems.push(
      `Wait until these documents are ready, or remove them: ${notReady.map((d) => d.fileName).join(", ")}.`,
    );
  }
  return problems;
}
