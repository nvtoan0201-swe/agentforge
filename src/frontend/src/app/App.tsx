import { MutationCache, QueryCache, QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { createBrowserRouter, RouterProvider } from "react-router";

import { toastMessageFor } from "@/shared/api/errors";
import { AuthProvider } from "@/shared/auth/AuthProvider";
import { toast, Toaster } from "@/shared/ui";

import { buildRoutes } from "./router";

/** Default error behaviour of api-conventions.md, Section 6: any other code shows a toast. */
function showErrorToast(error: unknown): void {
  const message = toastMessageFor(error);
  if (message) {
    toast.error(message);
  }
}

const queryClient = new QueryClient({
  queryCache: new QueryCache({ onError: showErrorToast }),
  mutationCache: new MutationCache({ onError: showErrorToast }),
  defaultOptions: { queries: { retry: false } },
});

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
