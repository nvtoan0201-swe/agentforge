import { RequireGuest, RequireRole } from "@/shared/auth/RequireRole";
import type { ModuleRoutes } from "@/shared/routing";

import { AccountPage } from "./pages/AccountPage";
import { BuilderProfileEditPage } from "./pages/BuilderProfileEditPage";
import { BuilderProfilePage } from "./pages/BuilderProfilePage";
import { ForgotPasswordPage } from "./pages/ForgotPasswordPage";
import { LandingPage } from "./pages/LandingPage";
import { RegisterPage } from "./pages/RegisterPage";
import { ResetPasswordPage } from "./pages/ResetPasswordPage";
import { SignInPage } from "./pages/SignInPage";

export const accountsRoutes: ModuleRoutes = {
  public: [
    {
      path: "/",
      element: <LandingPage />,
    },
    {
      path: "/sign-in",
      element: (
        <RequireGuest>
          <SignInPage />
        </RequireGuest>
      ),
    },
    {
      path: "/register",
      element: (
        <RequireGuest>
          <RegisterPage />
        </RequireGuest>
      ),
    },
    {
      path: "/forgot-password",
      element: (
        <RequireGuest>
          <ForgotPasswordPage />
        </RequireGuest>
      ),
    },
    {
      path: "/reset-password",
      element: (
        <RequireGuest>
          <ResetPasswordPage />
        </RequireGuest>
      ),
    },
  ],
  app: [
    {
      path: "/account",
      element: (
        <RequireRole>
          <AccountPage />
        </RequireRole>
      ),
    },
    {
      path: "/builder/profile",
      element: (
        <RequireRole roles={["BUILDER"]}>
          <BuilderProfileEditPage />
        </RequireRole>
      ),
    },
    {
      path: "/builders/:userId",
      element: (
        <RequireRole>
          <BuilderProfilePage />
        </RequireRole>
      ),
    },
  ],
};
