import { zodResolver } from "@hookform/resolvers/zod";
import { useState } from "react";
import { Controller, useForm } from "react-hook-form";
import { useNavigate, useSearchParams } from "react-router";

import { isApiError, NETWORK_ERROR_MESSAGE } from "@/shared/api/errors";
import { useAuth } from "@/shared/auth/AuthProvider";
import { homePathFor } from "@/shared/auth/RequireRole";
import { applyServerErrors } from "@/shared/lib/forms";
import { Button, ButtonSpinner, Select, TextField } from "@/shared/ui";

import { AuthShell, SubmitArrow } from "../components/AuthShell";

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
  const [params] = useSearchParams();
  const { signIn } = useAuth();
  const registerMutation = useRegister();
  const [submitError, setSubmitError] = useState<string | null>(null);

  const form = useForm<RegisterFormValues>({
    resolver: zodResolver(registerFormSchema),
    defaultValues: {
      displayName: "",
      email: "",
      password: "",
      role: params.get("role") === "BUILDER" ? "BUILDER" : "CLIENT",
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
    <AuthShell mode="up">
      <form noValidate onSubmit={onSubmit} aria-label="Register">
        {submitError && (
          <div role="alert" className="auth-err">
            {submitError}
          </div>
        )}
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
        <Button
          type="submit"
          disabled={registerMutation.isPending}
          className="h-12 w-full text-[15px]"
        >
          {registerMutation.isPending ? <ButtonSpinner /> : null}
          Create account
          <SubmitArrow />
        </Button>
      </form>
    </AuthShell>
  );
}
