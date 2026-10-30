import { RequireRole } from "@/shared/auth/RequireRole";
import type { ModuleRoutes } from "@/shared/routing";

import { AdminBuildersPage } from "./pages/AdminBuildersPage";
import { AdminReportsPage } from "./pages/AdminReportsPage";
import { AdminTemplatesPage } from "./pages/AdminTemplatesPage";
import { AdminTransactionsPage } from "./pages/AdminTransactionsPage";
import { AdminUsersPage } from "./pages/AdminUsersPage";
import { ReportViolationPage } from "./pages/ReportViolationPage";

export const adminRoutes: ModuleRoutes = {
  app: [
    {
      path: "/projects/:id/report",
      element: (
        <RequireRole roles={["CLIENT", "BUILDER"]}>
          <ReportViolationPage />
        </RequireRole>
      ),
    },
    {
      path: "/admin/builders",
      element: (
        <RequireRole roles={["ADMIN"]}>
          <AdminBuildersPage />
        </RequireRole>
      ),
    },
    {
      path: "/admin/users",
      element: (
        <RequireRole roles={["ADMIN"]}>
          <AdminUsersPage />
        </RequireRole>
      ),
    },
    {
      path: "/admin/reports",
      element: (
        <RequireRole roles={["ADMIN"]}>
          <AdminReportsPage />
        </RequireRole>
      ),
    },
    {
      path: "/admin/templates",
      element: (
        <RequireRole roles={["ADMIN"]}>
          <AdminTemplatesPage />
        </RequireRole>
      ),
    },
    {
      path: "/admin/transactions",
      element: (
        <RequireRole roles={["ADMIN"]}>
          <AdminTransactionsPage />
        </RequireRole>
      ),
    },
  ],
};
