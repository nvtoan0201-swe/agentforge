import { RequireRole } from "@/shared/auth/RequireRole";
import type { ModuleRoutes } from "@/shared/routing";

import { WalletPage } from "./pages/WalletPage";

export const walletRoutes: ModuleRoutes = {
  app: [
    {
      path: "/wallet",
      element: (
        <RequireRole roles={["CLIENT", "BUILDER"]}>
          <WalletPage />
        </RequireRole>
      ),
    },
  ],
};
