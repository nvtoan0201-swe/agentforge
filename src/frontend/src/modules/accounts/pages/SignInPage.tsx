import { zodResolver } from "@hookform/resolvers/zod";
import { Hammer, Store } from "lucide-react";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { Link, useLocation, useNavigate } from "react-router";

import { isApiError, NETWORK_ERROR_MESSAGE } from "@/shared/api/errors";
import { useAuth } from "@/shared/auth/AuthProvider";
import { homePathFor } from "@/shared/auth/RequireRole";
import { applyServerErrors } from "@/shared/lib/forms";
import { Button, ButtonSpinner, TextField } from "@/shared/ui";

import { AuthShell, SubmitArrow } from "../components/AuthShell";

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
      return "Invalid email or password. After five failed attempts, sign-in is paused for 15 minutes.";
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
    <AuthShell mode="in">
      <form noValidate onSubmit={onSubmit} aria-label="Sign in">
        {activeError && (
          <div role="alert" className="auth-err">
            {activeError}
          </div>
        )}
        <TextField
          label="Email"
          type="email"
          autoComplete="email"
          placeholder="you@example.com"
          error={form.formState.errors.email?.message}
          {...form.register("email")}
        />
        <div style={{ position: "relative" }}>
          <TextField
            label="Password"
            type="password"
            autoComplete="current-password"
            error={form.formState.errors.password?.message}
            {...form.register("password")}
          />
          <Link
            to="/forgot-password"
            style={{
              position: "absolute",
              top: 0,
              right: 0,
              fontSize: 13,
              fontWeight: 600,
              color: "#c2410c",
            }}
          >
            Forgot password?
          </Link>
        </div>
        <Button type="submit" disabled={login.isPending} className="h-12 w-full text-[15px]">
          {login.isPending ? <ButtonSpinner /> : null}
          Sign in
          <SubmitArrow />
        </Button>
      </form>
      <div className="or">
        <span>or join as</span>
      </div>
      <div className="g2x">
        <Link to="/register" className="role" style={{ textDecoration: "none" }}>
          <Store aria-hidden width={18} height={18} />
          <b>Shop owner</b>
        </Link>
        <Link to="/register?role=BUILDER" className="role" style={{ textDecoration: "none" }}>
          <Hammer aria-hidden width={18} height={18} />
          <b>Builder</b>
        </Link>
      </div>
    </AuthShell>
  );
}
