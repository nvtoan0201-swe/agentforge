import { QueryClientProvider } from "@tanstack/react-query";
import { createBrowserRouter, RouterProvider } from "react-router";

import { AuthProvider } from "@/shared/auth/AuthProvider";
import { Toaster } from "@/shared/ui";

import { createQueryClient } from "./query-client";
import { buildRoutes } from "./router";

const queryClient = createQueryClient();

const router = createBrowserRouter(buildRoutes());

export function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <AuthProvider>
        <RouterProvider router={router} />
        <Toaster />
      </AuthProvider>
    </QueryClientProvider>
  );
}
