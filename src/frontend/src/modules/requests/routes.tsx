import { RequireRole } from "@/shared/auth/RequireRole";
import type { ModuleRoutes } from "@/shared/routing";

import { NewRequestPage } from "./pages/NewRequestPage";
import { RequestDetailPage } from "./pages/RequestDetailPage";
import { RequestListPage } from "./pages/RequestListPage";

export const requestsRoutes: ModuleRoutes = {
  app: [
    {
      path: "/requests",
      element: (
        <RequireRole roles={["CLIENT", "BUILDER"]} approvedBuilder>
          <RequestListPage />
        </RequireRole>
      ),
    },
    {
      path: "/requests/new",
      element: (
        <RequireRole roles={["CLIENT"]}>
          <NewRequestPage />
        </RequireRole>
      ),
    },
    {
      path: "/requests/:id",
      element: (
        <RequireRole roles={["CLIENT", "BUILDER"]} approvedBuilder>
          <RequestDetailPage />
        </RequireRole>
      ),
    },
  ],
};
