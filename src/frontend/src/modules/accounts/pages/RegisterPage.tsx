import { zodResolver } from "@hookform/resolvers/zod";
import { useState } from "react";
import { Controller, useForm } from "react-hook-form";
import { Link, useNavigate } from "react-router";

import { isApiError, NETWORK_ERROR_MESSAGE } from "@/shared/api/errors";
import { useAuth } from "@/shared/auth/AuthProvider";
import { homePathFor } from "@/shared/auth/RequireRole";
import { applyServerErrors } from "@/shared/lib/forms";
import {
  Button,
  ButtonSpinner,
  Card,
  Form,
  Page,
  PageHeader,
  Select,
  TextField,
} from "@/shared/ui";

import { useRegister } from "../api";
import { registerFormSchema, type RegisterFormValues } from "../schemas";

const ROLE_OPTIONS = [
  { value: "CLIENT", label: "Client — hire a builder to create an AI agent" },
  { value: "BUILDER", label: "Builder — configure custom AI agents for clients" },
];

function registerErrorMessage(error: unknown): string {
  if (!isApiError(error)) {
    return NETWORK_ERROR_MESSAGE;
  }
  switch (error.code) {
    case "AUTH_EMAIL_TAKEN":
      return "An account with this email already exists.";
    case "RATE_LIMITED":
      return "Too many registration attempts. Please wait a minute and try again.";
    default:
      return error.message;
  }
}

export function RegisterPage() {
  const navigate = useNavigate();
  const { signIn } = useAuth();
  const registerMutation = useRegister();
  const [submitError, setSubmitError] = useState<string | null>(null);

  const form = useForm<RegisterFormValues>({
    resolver: zodResolver(registerFormSchema),
    defaultValues: {
      displayName: "",
      email: "",
      password: "",
      role: "CLIENT",
    },
  });

  const onSubmit = form.handleSubmit((values) => {
    setSubmitError(null);
    registerMutation.mutate(
      {
        displayName: values.displayName.trim(),
        email: values.email.trim(),
        password: values.password,
        role: values.role,
      },
      {
        onSuccess: (result) => {
          const destination =
            result.user.role === "BUILDER" ? "/builder/profile" : homePathFor(result.user.role);
          signIn(result);
          void navigate(destination, { replace: true });
        },
        onError: (error) => {
          if (isApiError(error) && error.code === "AUTH_EMAIL_TAKEN") {
            form.setError("email", {
              type: "server",
              message: "An account with this email already exists.",
            });
          }
          if (!applyServerErrors(form, error)) {
            setSubmitError(registerErrorMessage(error));
          }
        },
      },
    );
  });

  return (
    <Page width="narrow">
      <PageHeader
        title="Register"
        description="Create a client account to post AI agent requests, or apply as a builder to deliver no-code agents."
      />
      <Card>
        <Form
          onSubmit={onSubmit}
          errors={submitError ? [submitError] : []}
          actions={
            <Button type="submit" disabled={registerMutation.isPending}>
              {registerMutation.isPending && <ButtonSpinner />}
              Create account
            </Button>
          }
        >
          <div className="flex flex-col gap-4">
            <Controller
              control={form.control}
              name="role"
              render={({ field, fieldState }) => (
                <Select
                  label="Account role"
                  help="Builders set up a profile after registration for administrator approval."
                  options={ROLE_OPTIONS}
                  value={field.value}
                  onValueChange={field.onChange}
                  error={fieldState.error?.message}
                />
              )}
            />
            <TextField
              label="Display name"
              autoComplete="name"
              placeholder="Linh Tran"
              error={form.formState.errors.displayName?.message}
              {...form.register("displayName")}
            />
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
              autoComplete="new-password"
              help="At least 8 characters, including at least one letter and one number."
              error={form.formState.errors.password?.message}
              {...form.register("password")}
            />
          </div>
        </Form>
      </Card>
      <p className="text-center text-body-sm text-ink-muted">
        Already have an account?{" "}
        <Link to="/sign-in" className="font-medium text-forge-ink hover:underline">
          Sign in
        </Link>
      </p>
    </Page>
  );
}
