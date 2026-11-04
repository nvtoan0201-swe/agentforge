import { RequireRole } from "@/shared/auth/RequireRole";
import type { ModuleRoutes } from "@/shared/routing";

import { AgentEditorPage } from "./pages/AgentEditorPage";
import { ProjectDocumentsPage } from "./pages/ProjectDocumentsPage";
import { SkillLibraryPage } from "./pages/SkillLibraryPage";

export const agentsRoutes: ModuleRoutes = {
  app: [
    {
      // Builders edit the draft; clients see the submitted versions read-only.
      path: "/projects/:id/agent",
      element: (
        <RequireRole roles={["CLIENT", "BUILDER"]}>
          <AgentEditorPage />
        </RequireRole>
      ),
    },
    {
      path: "/projects/:id/documents",
      element: (
        <RequireRole roles={["CLIENT", "BUILDER"]}>
          <ProjectDocumentsPage />
        </RequireRole>
      ),
    },
    {
      path: "/skills",
      element: (
        <RequireRole roles={["BUILDER"]}>
          <SkillLibraryPage />
        </RequireRole>
      ),
    },
  ],
};
