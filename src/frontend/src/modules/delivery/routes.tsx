import { RequireRole } from "@/shared/auth/RequireRole";
import type { ModuleRoutes } from "@/shared/routing";

import { DeliveryPage } from "./pages/DeliveryPage";
import { PublicChatPage } from "./pages/PublicChatPage";

export const deliveryRoutes: ModuleRoutes = {
  app: [
    {
      path: "/projects/:id/delivery",
      element: (
        <RequireRole roles={["CLIENT", "BUILDER"]}>
          <DeliveryPage />
        </RequireRole>
      ),
    },
  ],
  anonymous: [
    {
      path: "/a/:publicKey",
      element: <PublicChatPage />,
    },
  ],
};
