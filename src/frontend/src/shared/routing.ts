import type { RouteObject } from "react-router";

/**
 * Routes exported by a module's routes.tsx and registered in app/router.tsx.
 * - `public`: inside PublicLayout (sign-in, register, password reset);
 * - `app`: inside AppLayout (top bar and side menu) for signed-in users;
 * - `bare`: no layout shell, still inside AuthProvider (e.g. landing page);
 * - `anonymous`: no layout shell and outside AuthProvider — never calls /auth/refresh
 *   (e.g. the public chat page, also shown inside the widget iframe).
 */
export interface ModuleRoutes {
  public?: RouteObject[];
  app?: RouteObject[];
  bare?: RouteObject[];
  anonymous?: RouteObject[];
}
