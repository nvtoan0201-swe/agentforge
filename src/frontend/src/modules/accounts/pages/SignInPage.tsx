import { zodResolver } from "@hookform/resolvers/zod";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { Link, useLocation, useNavigate } from "react-router";

import { isApiError, NETWORK_ERROR_MESSAGE } from "@/shared/api/errors";
import { useAuth } from "@/shared/auth/AuthProvider";
import { homePathFor } from "@/shared/auth/RequireRole";
import { applyServerErrors } from "@/shared/lib/forms";
import { Button, ButtonSpinner, Card, Form, Page, PageHeader, TextField } from "@/shared/ui";

import { useLogin } from "../api";
import { loginFormSchema, type LoginFormValues } from "../schemas";

interface RedirectState {
  from?: { pathname?: string; search?: string };
}

function loginErrorMessage(error: unknown): string {
  if (!isApiError(error)) {
    return NETWORK_ERROR_MESSAGE;
  }
  switch (error.code) {
    case "AUTH_INVALID_CREDENTIALS":
      return "Invalid email or password.";
    case "AUTH_ACCOUNT_LOCKED":
      return "Too many failed sign-in attempts. Please wait 15 minutes or reset your password.";
    case "USER_BLOCKED":
      return "Your account has been blocked by an administrator.";
    case "RATE_LIMITED":
      return "Too many attempts. Please wait a minute and try again.";
    default:
      return error.message;
  }
}

export function SignInPage() {
  const navigate = useNavigate();
  const location = useLocation();
  const { signIn, endedBy } = useAuth();
  const login = useLogin();
  const [submitError, setSubmitError] = useState<string | null>(null);

  const form = useForm<LoginFormValues>({
    resolver: zodResolver(loginFormSchema),
    defaultValues: { email: "", password: "" },
  });

  const redirectState = location.state as RedirectState | null;
  const blockedNotice =
    submitError === null && endedBy === "USER_BLOCKED"
      ? "Your account has been blocked by an administrator."
      : null;
  const activeError = submitError ?? blockedNotice;

  const onSubmit = form.handleSubmit((values) => {
    setSubmitError(null);
    login.mutate(
      {
        email: values.email.trim(),
        password: values.password,
      },
      {
        onSuccess: (result) => {
          const fromPath = redirectState?.from?.pathname;
          const fromSearch = redirectState?.from?.search ?? "";
          const destination =
            fromPath && fromPath !== "/sign-in"
              ? `${fromPath}${fromSearch}`
              : homePathFor(result.user.role);
          signIn(result);
          void navigate(destination, { replace: true });
        },
        onError: (error) => {
          if (!applyServerErrors(form, error)) {
            setSubmitError(loginErrorMessage(error));
          }
        },
      },
    );
  });

  return (
    <Page width="narrow">
      <PageHeader
        title="Sign in"
        description="Enter your email and password to access your AgentForge workspace."
      />
      <Card>
        <Form
          onSubmit={onSubmit}
          errors={activeError ? [activeError] : []}
          actions={
            <>
              <Button asChild variant="ghost">
                <Link to="/forgot-password">Forgot password?</Link>
              </Button>
              <Button type="submit" disabled={login.isPending}>
                {login.isPending && <ButtonSpinner />}
                Sign in
              </Button>
            </>
          }
        >
          <div className="flex flex-col gap-4">
            <TextField
              label="Email"
              type="email"
              autoComplete="email"
              placeholder="you@example.com"
              error={form.formState.errors.email?.message}
              {...form.register("email")}
            />
            <TextField
              label="Password"
              type="password"
              autoComplete="current-password"
              error={form.formState.errors.password?.message}
              {...form.register("password")}
            />
          </div>
        </Form>
      </Card>
      <p className="text-center text-body-sm text-ink-muted">
        New to AgentForge?{" "}
        <Link to="/register" className="font-medium text-forge-ink hover:underline">
          Create an account
        </Link>
      </p>
    </Page>
  );
}
