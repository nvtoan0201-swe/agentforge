import { zodResolver } from "@hookform/resolvers/zod";
import { MailCheck } from "lucide-react";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { Link } from "react-router";

import { isApiError, NETWORK_ERROR_MESSAGE } from "@/shared/api/errors";
import { applyServerErrors } from "@/shared/lib/forms";
import { Button, ButtonSpinner, Mascot, TextField } from "@/shared/ui";

import { CenterShell } from "../components/AuthShell";

import { useForgotPassword } from "../api";
import { forgotPasswordFormSchema, type ForgotPasswordFormValues } from "../schemas";

export function ForgotPasswordPage() {
  const forgotPassword = useForgotPassword();
  const [submittedEmail, setSubmittedEmail] = useState<string | null>(null);
  const [submitError, setSubmitError] = useState<string | null>(null);

  const form = useForm<ForgotPasswordFormValues>({
    resolver: zodResolver(forgotPasswordFormSchema),
    defaultValues: { email: "" },
  });

  const onSubmit = form.handleSubmit((values) => {
    setSubmitError(null);
    const trimmed = values.email.trim();
    forgotPassword.mutate(
      { email: trimmed },
      {
        onSuccess: () => {
          setSubmittedEmail(trimmed);
        },
        onError: (error) => {
          if (!applyServerErrors(form, error)) {
            setSubmitError(
              isApiError(error)
                ? error.code === "RATE_LIMITED"
                  ? "Too many reset requests. Please wait a minute and try again."
                  : error.message
                : NETWORK_ERROR_MESSAGE,
            );
          }
        },
      },
    );
  });

  return (
    <CenterShell>
      <Mascot mood="thinking" size={110} />
      <h1 className="h1" style={{ textAlign: "center" }}>
        Forgot your password?
      </h1>
      {submittedEmail ? (
        <>
          <div className="sentx" role="status">
            <MailCheck aria-hidden width={16} height={16} />
            <span>
              <b>Check for your reset link</b>
              <br />
              If an account exists for <b>{submittedEmail}</b>, a reset link was generated. It works
              for <b>30 minutes</b>. In development mode, look for the link in the backend server
              log.
            </span>
          </div>
          <Link to="/sign-in" style={{ fontSize: 14, fontWeight: 600, color: "#c2410c" }}>
            Back to sign in
          </Link>
        </>
      ) : (
        <>
          <form
            noValidate
            onSubmit={onSubmit}
            aria-label="Forgot password"
            style={{ width: "100%" }}
          >
            {submitError && (
              <div role="alert" className="auth-err">
                {submitError}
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
            <Button type="submit" disabled={forgotPassword.isPending} className="h-[46px] w-full">
              {forgotPassword.isPending ? <ButtonSpinner /> : null}
              Send reset link
            </Button>
          </form>
          <Link to="/sign-in" style={{ fontSize: 14, fontWeight: 600, color: "#c2410c" }}>
            Back to sign in
          </Link>
        </>
      )}
    </CenterShell>
  );
}
