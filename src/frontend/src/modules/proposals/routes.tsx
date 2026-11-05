import { RequireRole } from "@/shared/auth/RequireRole";
import type { ModuleRoutes } from "@/shared/routing";

import { CompareProposalsPage } from "./pages/CompareProposalsPage";
import { MyProposalsPage } from "./pages/MyProposalsPage";
import { ProjectListPage } from "./pages/ProjectListPage";
import { ProjectOverviewPage } from "./pages/ProjectOverviewPage";
import { SubmitProposalPage } from "./pages/SubmitProposalPage";

export const proposalsRoutes: ModuleRoutes = {
  app: [
    {
      path: "/requests/:id/proposals",
      element: (
        <RequireRole roles={["CLIENT", "ADMIN"]}>
          <CompareProposalsPage />
        </RequireRole>
      ),
    },
    {
      path: "/requests/:id/propose",
      element: (
        <RequireRole roles={["BUILDER"]} approvedBuilder>
          <SubmitProposalPage />
        </RequireRole>
      ),
    },
    {
      path: "/proposals",
      element: (
        <RequireRole roles={["BUILDER"]}>
          <MyProposalsPage />
        </RequireRole>
      ),
    },
    {
      path: "/projects",
      element: (
        <RequireRole roles={["CLIENT", "BUILDER", "ADMIN"]}>
          <ProjectListPage />
        </RequireRole>
      ),
    },
    {
      path: "/projects/:id",
      element: (
        <RequireRole roles={["CLIENT", "BUILDER", "ADMIN"]}>
          <ProjectOverviewPage />
        </RequireRole>
      ),
    },
  ],
};
