import type { components } from "@/shared/api/schema";

export { renderAs } from "../../render";

export const PROJECT_ID = "11111111-1111-4111-8111-111111111111";

export function makeConfig(
  overrides: Partial<components["schemas"]["AgentConfig"]> = {},
): components["schemas"]["AgentConfig"] {
  return {
    schemaVersion: 1,
    name: "Clinic assistant",
    description: "",
    instructions: "Be polite.",
    sampleAnswers: [],
    documentIds: [],
    handoffRules: [],
    apiActions: [],
    skills: [],
    ...overrides,
  };
}

export function makeWorkspace(
  overrides: Partial<components["schemas"]["AgentWorkspace"]> = {},
): components["schemas"]["AgentWorkspace"] {
  return {
    projectId: PROJECT_ID,
    templateId: null,
    draftConfig: makeConfig(),
    latestVersionNo: 0,
    versions: [],
    updatedAt: "2026-11-04T08:00:00Z",
    ...overrides,
  };
}

export function makeDocument(
  overrides: Partial<components["schemas"]["Document"]> = {},
): components["schemas"]["Document"] {
  return {
    id: "22222222-2222-4222-8222-222222222222",
    fileName: "price-list.pdf",
    contentType: "application/pdf",
    sizeBytes: 2048,
    status: "READY",
    uploadedBy: {
      id: "3f6c1a9e-6c3b-4b8e-9a51-1f2d7a0c9b11",
      displayName: "Test builder",
      role: "BUILDER",
    },
    createdAt: "2026-11-04T08:00:00Z",
    ...overrides,
  };
}
