import { Outlet, type RouteObject } from "react-router";

import { accountsRoutes } from "@/modules/accounts/routes";
import { adminRoutes } from "@/modules/admin/routes";
import { agentsRoutes } from "@/modules/agents/routes";
import { deliveryRoutes } from "@/modules/delivery/routes";
import { proposalsRoutes } from "@/modules/proposals/routes";
import { requestsRoutes } from "@/modules/requests/routes";
import { testchatRoutes } from "@/modules/testchat/routes";
import { walletRoutes } from "@/modules/wallet/routes";
import { AuthProvider } from "@/shared/auth/AuthProvider";
import type { ModuleRoutes } from "@/shared/routing";

import { AppLayout } from "./layouts/AppLayout";
import { PublicLayout } from "./layouts/PublicLayout";
import { NotFoundPage } from "./NotFoundPage";

// Every module is registered with one line (conventions.md, Section 6.1).
const MODULE_ROUTES: ModuleRoutes[] = [
  accountsRoutes,
  requestsRoutes,
  proposalsRoutes,
  agentsRoutes,
  testchatRoutes,
  walletRoutes,
  deliveryRoutes,
  adminRoutes,
];

/** /dev/ui shows every design system component. Only in development builds. */
const DEV_ROUTES: RouteObject[] = import.meta.env.DEV
  ? [
      {
        path: "/dev/ui",
        lazy: async () => ({ Component: (await import("./DesignSystemPage")).DesignSystemPage }),
      },
    ]
  : [];

function AuthLayout() {
  return (
    <AuthProvider>
      <Outlet />
    </AuthProvider>
  );
}

export function buildRoutes(): RouteObject[] {
  return [
    ...MODULE_ROUTES.flatMap((m) => m.anonymous ?? []),
    {
      element: <AuthLayout />,
      children: [
        ...DEV_ROUTES,
        { element: <PublicLayout />, children: MODULE_ROUTES.flatMap((m) => m.public ?? []) },
        { element: <AppLayout />, children: MODULE_ROUTES.flatMap((m) => m.app ?? []) },
        ...MODULE_ROUTES.flatMap((m) => m.bare ?? []),
        { path: "*", element: <NotFoundPage /> },
      ],
    },
  ];
}
