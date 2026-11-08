import { zodResolver } from "@hookform/resolvers/zod";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { Link, useSearchParams } from "react-router";

import { isApiError, NETWORK_ERROR_MESSAGE } from "@/shared/api/errors";
import { applyServerErrors } from "@/shared/lib/forms";
import { Button, ButtonSpinner, Mascot, TextField, toast } from "@/shared/ui";

import { CenterShell } from "../components/AuthShell";

import { useResetPassword } from "../api";
import { resetPasswordFormSchema, type ResetPasswordFormValues } from "../schemas";

function resetErrorMessage(error: unknown): string {
  if (!isApiError(error)) {
    return NETWORK_ERROR_MESSAGE;
  }
  if (error.code === "AUTH_RESET_TOKEN_INVALID") {
    return "This reset link is invalid or has expired. Request a new link to continue.";
  }
  return error.message;
}

export function ResetPasswordPage() {
  const [searchParams] = useSearchParams();
  const token = (searchParams.get("token") ?? "").trim();
  const resetPassword = useResetPassword();
  const [completed, setCompleted] = useState(false);
  const [submitError, setSubmitError] = useState<string | null>(null);

  const form = useForm<ResetPasswordFormValues>({
    resolver: zodResolver(resetPasswordFormSchema),
    defaultValues: { newPassword: "", confirmPassword: "" },
  });

  const onSubmit = form.handleSubmit((values) => {
    setSubmitError(null);
    resetPassword.mutate(
      {
        token,
        newPassword: values.newPassword,
      },
      {
        onSuccess: () => {
          setCompleted(true);
          toast.success("Password updated. You can now sign in.");
        },
        onError: (error) => {
          if (!applyServerErrors(form, error)) {
            setSubmitError(resetErrorMessage(error));
          }
        },
      },
    );
  });

  return (
    <CenterShell>
      <Mascot mood={completed ? "happy" : "thinking"} size={110} />
      <h1 className="h1" style={{ textAlign: "center" }}>
        {!token
          ? "Missing reset token"
          : completed
            ? "Your password has been reset"
            : "Reset password"}
      </h1>
      {!token ? (
        <>
          <p style={{ textAlign: "center", color: "#57534e", fontSize: 14 }}>
            Open the full reset link from your password reset message, or request a fresh link.
          </p>
          <Button asChild variant="secondary">
            <Link to="/forgot-password">Request a new reset link</Link>
          </Button>
        </>
      ) : completed ? (
        <>
          <p style={{ textAlign: "center", color: "#57534e", fontSize: 14 }}>
            All previous sessions were signed out. Sign in with your new password to continue.
          </p>
          <Button asChild className="h-[46px] w-full">
            <Link to="/sign-in">Sign in</Link>
          </Button>
        </>
      ) : (
        <>
          <form
            noValidate
            onSubmit={onSubmit}
            aria-label="Reset password"
            style={{ width: "100%" }}
          >
            {submitError && (
              <div role="alert" className="auth-err">
                {submitError}
              </div>
            )}
            <TextField
              label="New password"
              type="password"
              autoComplete="new-password"
              help="At least 8 characters, including at least one letter and one number."
              error={form.formState.errors.newPassword?.message}
              {...form.register("newPassword")}
            />
            <TextField
              label="Confirm new password"
              type="password"
              autoComplete="new-password"
              error={form.formState.errors.confirmPassword?.message}
              {...form.register("confirmPassword")}
            />
            <Button type="submit" disabled={resetPassword.isPending} className="h-[46px] w-full">
              {resetPassword.isPending ? <ButtonSpinner /> : null}
              Update password
            </Button>
          </form>
          <Link to="/forgot-password" style={{ fontSize: 14, fontWeight: 600, color: "#c2410c" }}>
            Request another link
          </Link>
        </>
      )}
    </CenterShell>
  );
}
