// TanStack Query hooks for the `agents` endpoints, built on "@/shared/api/client".
// Query keys start with "agents" (frontend-architecture.md, Section 4).
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { api, apiBaseUrl, apiFetch, unwrap } from "@/shared/api/client";
import { type AppQueryMeta, TOAST_ON_ERROR } from "@/shared/api/query-meta";
import type { components } from "@/shared/api/schema";

export type AgentConfig = components["schemas"]["AgentConfig"];
export type AgentWorkspace = components["schemas"]["AgentWorkspace"];
export type AgentVersion = components["schemas"]["AgentVersion"];
export type AgentTemplate = components["schemas"]["AgentTemplate"];
export type ProjectDocument = components["schemas"]["Document"];
export type LibrarySkill = components["schemas"]["LibrarySkill"];

/** How often the documents page asks again while a document is still PROCESSING. */
export const DOCUMENT_POLL_MS = 3000;

const workspaceKey = (projectId: string) => ["agents", "workspace", projectId] as const;
const versionKey = (projectId: string, versionNo: number) =>
  ["agents", "version", projectId, versionNo] as const;
const documentsKey = (projectId: string) => ["agents", "documents", projectId] as const;
const skillsKey = ["agents", "skills"] as const;
const templatesKey = ["agents", "templates"] as const;

export function useAgentWorkspace(projectId: string) {
  return useQuery({
    queryKey: workspaceKey(projectId),
    queryFn: () =>
      unwrap<AgentWorkspace>(
        api.GET("/api/v1/projects/{projectId}/agent", { params: { path: { projectId } } }),
      ),
    enabled: Boolean(projectId),
  });
}

export function useAgentVersion(projectId: string, versionNo: number | null) {
  return useQuery({
    queryKey: versionKey(projectId, versionNo ?? 0),
    queryFn: () =>
      unwrap<AgentVersion>(
        api.GET("/api/v1/projects/{projectId}/agent/versions/{versionNo}", {
          params: { path: { projectId, versionNo: versionNo ?? 0 } },
        }),
      ),
    enabled: Boolean(projectId) && versionNo !== null && versionNo > 0,
  });
}

export function useTemplates(enabled: boolean) {
  return useQuery({
    queryKey: templatesKey,
    queryFn: () => unwrap<AgentTemplate[]>(api.GET("/api/v1/templates", {})),
    meta: TOAST_ON_ERROR, // only the agent editor loads templates, and it shows no error for them
    enabled,
  });
}

function useWorkspaceMutation<Input>(
  projectId: string,
  call: (input: Input) => Promise<AgentWorkspace>,
) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: call,
    onSuccess: (workspace) => queryClient.setQueryData(workspaceKey(projectId), workspace),
  });
}

export function useSaveDraft(projectId: string) {
  return useWorkspaceMutation(projectId, (config: AgentConfig) =>
    unwrap<AgentWorkspace>(
      api.PUT("/api/v1/projects/{projectId}/agent/draft", {
        params: { path: { projectId } },
        body: { config },
      }),
    ),
  );
}

export function useStartFromTemplate(projectId: string) {
  return useWorkspaceMutation(projectId, (templateId: string) =>
    unwrap<AgentWorkspace>(
      api.PUT("/api/v1/projects/{projectId}/agent/draft", {
        params: { path: { projectId } },
        body: { templateId },
      }),
    ),
  );
}

export function useImportSkill(projectId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (librarySkillId: string) =>
      unwrap<AgentWorkspace>(
        api.POST("/api/v1/projects/{projectId}/agent/skills/import", {
          params: { path: { projectId } },
          body: { librarySkillId },
        }),
      ),
    onSuccess: (workspace) => {
      queryClient.setQueryData(workspaceKey(projectId), workspace);
      void queryClient.invalidateQueries({ queryKey: documentsKey(projectId) });
    },
  });
}

export function useSubmitVersion(projectId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: () =>
      unwrap<AgentVersion>(
        api.POST("/api/v1/projects/{projectId}/agent/submit", { params: { path: { projectId } } }),
      ),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: workspaceKey(projectId) });
      // Submitting moves the project to SUBMITTED (proposals module).
      void queryClient.invalidateQueries({ queryKey: ["projects"] });
    },
  });
}

/** The agent editor passes `TOAST_ON_ERROR`; the documents page shows the error itself. */
export function useProjectDocuments(projectId: string, meta?: AppQueryMeta) {
  return useQuery({
    meta,
    queryKey: documentsKey(projectId),
    queryFn: () =>
      unwrap<ProjectDocument[]>(
        api.GET("/api/v1/projects/{projectId}/documents", { params: { path: { projectId } } }),
      ),
    enabled: Boolean(projectId),
    refetchInterval: (query) =>
      query.state.data?.some((document) => document.status === "PROCESSING")
        ? DOCUMENT_POLL_MS
        : false,
  });
}

export function useUploadDocument(projectId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (file: File) => uploadDocument(projectId, file),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: documentsKey(projectId) }),
  });
}

/** Multipart upload through the shared fetch, so the token, refresh and errors work as usual. */
async function uploadDocument(projectId: string, file: File): Promise<ProjectDocument> {
  const body = new FormData();
  body.append("file", file);
  const url = `${apiBaseUrl()}/api/v1/projects/${encodeURIComponent(projectId)}/documents`;
  const response = await apiFetch(new Request(url, { method: "POST", body }));
  const json = (await response.json()) as { data: ProjectDocument };
  return json.data;
}

export function useDeleteDocument(projectId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (documentId: string) => {
      await api.DELETE("/api/v1/projects/{projectId}/documents/{documentId}", {
        params: { path: { projectId, documentId } },
      });
    },
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: documentsKey(projectId) });
      // The document is also removed from the draft.
      void queryClient.invalidateQueries({ queryKey: workspaceKey(projectId) });
    },
  });
}

/** The agent editor passes `TOAST_ON_ERROR`; the library page shows the error itself. */
export function useLibrarySkills(meta?: AppQueryMeta) {
  return useQuery({
    meta,
    queryKey: skillsKey,
    queryFn: () => unwrap<LibrarySkill[]>(api.GET("/api/v1/skills", {})),
  });
}

export function useSaveSkillToLibrary() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (body: components["schemas"]["LibrarySkillCreate"]) =>
      unwrap<LibrarySkill>(api.POST("/api/v1/skills", { body })),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: skillsKey }),
  });
}

export function useDeleteLibrarySkill() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (skillId: string) => {
      await api.DELETE("/api/v1/skills/{skillId}", { params: { path: { skillId } } });
    },
    onSuccess: () => queryClient.invalidateQueries({ queryKey: skillsKey }),
  });
}
