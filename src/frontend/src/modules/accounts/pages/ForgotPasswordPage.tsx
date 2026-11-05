import { zodResolver } from "@hookform/resolvers/zod";
import { MailCheck } from "lucide-react";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { Link } from "react-router";

import { isApiError, NETWORK_ERROR_MESSAGE } from "@/shared/api/errors";
import { applyServerErrors } from "@/shared/lib/forms";
import {
  Button,
  ButtonSpinner,
  Card,
  EmptyState,
  Form,
  Page,
  PageHeader,
  TextField,
} from "@/shared/ui";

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
    <Page width="narrow">
      <PageHeader
        title="Forgot password"
        description="Enter your account email and we will generate a 30-minute password reset link."
      />
      {submittedEmail ? (
        <EmptyState
          icon={<MailCheck />}
          title="Check for your reset link"
          description="If an account exists for that email address, a password reset link has been generated. In development mode, look for the link in the backend server log."
          action={
            <Button asChild variant="secondary">
              <Link to="/sign-in">Back to sign in</Link>
            </Button>
          }
        />
      ) : (
        <Card>
          <Form
            onSubmit={onSubmit}
            errors={submitError ? [submitError] : []}
            actions={
              <>
                <Button asChild variant="ghost">
                  <Link to="/sign-in">Back to sign in</Link>
                </Button>
                <Button type="submit" disabled={forgotPassword.isPending}>
                  {forgotPassword.isPending && <ButtonSpinner />}
                  Send reset link
                </Button>
              </>
            }
          >
            <TextField
              label="Email"
              type="email"
              autoComplete="email"
              placeholder="you@example.com"
              error={form.formState.errors.email?.message}
              {...form.register("email")}
            />
          </Form>
        </Card>
      )}
    </Page>
  );
}
