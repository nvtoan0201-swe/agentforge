import { RequireRole } from "@/shared/auth/RequireRole";
import type { ModuleRoutes } from "@/shared/routing";

import { TestChatPage } from "./pages/TestChatPage";

export const testchatRoutes: ModuleRoutes = {
  app: [
    {
      path: "/projects/:id/chat",
      element: (
        <RequireRole roles={["CLIENT", "BUILDER", "ADMIN"]}>
          <TestChatPage />
        </RequireRole>
      ),
    },
  ],
};
