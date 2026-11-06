import { zodResolver } from "@hookform/resolvers/zod";
import { useEffect, useRef, useState } from "react";
import { FormProvider, useForm, type Path, type UseFormReturn } from "react-hook-form";
import { Link, useBlocker, useParams, useSearchParams } from "react-router";

import { isApiError } from "@/shared/api/errors";
import { TOAST_ON_ERROR } from "@/shared/api/query-meta";
import { useAuth } from "@/shared/auth/AuthProvider";
import { formatDateTime } from "@/shared/lib/dates";
import {
  Button,
  Card,
  ConfirmDialog,
  EmptyState,
  ErrorState,
  Form,
  FormSection,
  Page,
  PageHeader,
  Spinner,
  StatusBadge,
  Table,
  TextArea,
  TextField,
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
          traceId={isApiError(workspace.error) ? (workspace.error.traceId ?? undefined) : undefined}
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

function breadcrumb(projectId: string, current: string) {
  return [
    <Link key="projects" to="/projects">
      Projects
    </Link>,
    <Link key="project" to={`/projects/${projectId}`}>
      Project
    </Link>,
    current,
  ];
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
    <Page width="wide">
      <PageHeader
        title="Agent versions"
        description="Each version the builder submits is kept unchanged. Test the latest one in the test chat."
        breadcrumb={breadcrumb(projectId, "Agent")}
      />
      {workspace.versions.length === 0 ? (
        <EmptyState
          title="No version submitted yet"
          description="The builder is still configuring the agent. You can already upload documents for it."
          action={
            <Button asChild variant="secondary">
              <Link to={`/projects/${projectId}/documents`}>Upload documents</Link>
            </Button>
          }
        />
      ) : (
        <>
          <VersionsTable projectId={projectId} versions={workspace.versions} selected={selected} />
          {version.isPending ? (
            <Spinner label="Loading the version..." />
          ) : version.data ? (
            <Card
              title={`Version ${version.data.versionNo}`}
              action={<StatusBadge status={version.data.status} />}
            >
              <AgentConfigView config={version.data.config} documents={documents} />
            </Card>
          ) : (
            <ErrorState
              title="We could not load this version"
              onRetry={() => void version.refetch()}
            />
          )}
        </>
      )}
    </Page>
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

  return (
    <Page width="wide">
      <PageHeader
        title={draft.name}
        description="Configure the agent with forms, save the draft at any time, then submit it as a new version for the client to test."
        breadcrumb={breadcrumb(projectId, "Agent")}
        actions={
          <>
            <Button asChild variant="ghost">
              <Link to={`/projects/${projectId}/documents`}>Documents</Link>
            </Button>
            <Button
              variant="secondary"
              disabled={pending}
              onClick={() => saveThen(() => undefined, true)}
            >
              Save draft
            </Button>
            <Button disabled={pending} onClick={requestSubmit}>
              Submit version
            </Button>
          </>
        }
      />

      {viewedVersion && (
        <Card
          title={`Version ${viewedVersion} (read-only)`}
          action={
            <Button asChild variant="ghost" size="sm">
              <Link to={`/projects/${projectId}/agent`}>Close</Link>
            </Button>
          }
        >
          {version.data ? (
            <AgentConfigView config={version.data.config} documents={documents} />
          ) : (
            <Spinner label="Loading the version..." />
          )}
        </Card>
      )}

      {showTemplates && (
        <Card
          title="Start from a template"
          meta="A template fills in instructions, rules and actions you can change."
        >
          <ul className="grid gap-3 sm:grid-cols-2">
            {(templates.data ?? []).map((template) => (
              <li key={template.id}>
                <Card
                  as="div"
                  title={template.name}
                  footer={
                    <Button size="sm" disabled={pending} onClick={() => applyTemplate(template.id)}>
                      Use this template
                    </Button>
                  }
                >
                  <p className="text-body text-ink-muted">{template.description}</p>
                </Card>
              </li>
            ))}
          </ul>
          <Button variant="ghost" className="self-start" onClick={() => setScratch(true)}>
            Start from scratch
          </Button>
        </Card>
      )}

      <FormProvider {...form}>
        <Form
          aria-label="Agent configuration"
          onSubmit={(event) => {
            event.preventDefault();
            saveThen(() => undefined, true);
          }}
          errors={errors}
          stickyActions
          actions={
            <>
              <Button type="submit" variant="secondary" disabled={pending}>
                Save draft
              </Button>
              <Button disabled={pending} onClick={requestSubmit}>
                Submit version
              </Button>
            </>
          }
        >
          <FormSection title="General" description="How the agent introduces itself.">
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
          </FormSection>
          <FormSection
            title="Instructions"
            description="What the agent does, its tone and what it must not do. Required to submit."
          >
            <TextArea
              label="Agent instructions"
              rows={8}
              maxLength={LIMITS.instructions}
              error={form.formState.errors.instructions?.message}
              {...form.register("instructions")}
            />
            <DocumentPicker
              name="documentIds"
              label="Documents the agent searches"
              documents={documents}
              projectId={projectId}
            />
          </FormSection>
          <FormSection
            title="Sample answers"
            description="Examples of good answers to common questions."
          >
            <SampleAnswersField />
          </FormSection>
          <FormSection
            title="Handoff rules"
            description="When a person should take over, the agent shows your message instead of an answer."
          >
            <HandoffRulesField />
          </FormSection>
          <FormSection
            title="API actions"
            description="Services the agent may call. The test chat uses the mock response."
          >
            <ActionsField name="apiActions" />
          </FormSection>
          <FormSection
            title="Skills"
            description="Split the agent into skills; each is used only when a question matches it."
          >
            <SkillsField
              projectId={projectId}
              documents={documents}
              librarySkills={library.data ?? []}
              pending={pending}
              onSaveToLibrary={saveToLibrary}
              onImport={importFromLibrary}
            />
          </FormSection>
        </Form>
      </FormProvider>

      <section className="flex flex-col gap-3">
        <h2 className="text-heading text-ink">Submitted versions</h2>
        <VersionsTable
          projectId={projectId}
          versions={workspace.versions}
          selected={viewedVersion}
        />
      </section>

      <ConfirmDialog
        open={confirmSubmit}
        onOpenChange={setConfirmSubmit}
        title={`Submit version ${workspace.latestVersionNo + 1}?`}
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
    </Page>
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
