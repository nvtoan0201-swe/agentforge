import type { RouteObject } from "react-router";

/**
 * Routes exported by a module's routes.tsx and registered in app/router.tsx.
 * - `public`: inside PublicLayout (landing page, sign-in, register, password reset);
 * - `app`: inside AppLayout (top bar and side menu) for signed-in users;
 * - `bare`: no layout (the public chat page, which is also shown inside the widget iframe).
 */
export interface ModuleRoutes {
  public?: RouteObject[];
  app?: RouteObject[];
  bare?: RouteObject[];
}
