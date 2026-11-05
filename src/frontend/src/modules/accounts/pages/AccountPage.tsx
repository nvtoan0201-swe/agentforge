import { zodResolver } from "@hookform/resolvers/zod";
import { useEffect, useState } from "react";
import { useForm } from "react-hook-form";
import { Link } from "react-router";

import { isApiError, NETWORK_ERROR_MESSAGE } from "@/shared/api/errors";
import { useAuth } from "@/shared/auth/AuthProvider";
import { formatDate } from "@/shared/lib/dates";
import { applyServerErrors } from "@/shared/lib/forms";
import { statusLabel } from "@/shared/lib/status";
import {
  Button,
  ButtonSpinner,
  Card,
  ErrorState,
  FactList,
  Form,
  FormSection,
  Page,
  PageHeader,
  Spinner,
  StatusBadge,
  TextField,
  toast,
} from "@/shared/ui";

import { useMe, useUpdateMe } from "../api";
import {
  changePasswordFormSchema,
  displayNameFormSchema,
  type ChangePasswordFormValues,
  type DisplayNameFormValues,
} from "../schemas";

function errorMessage(error: unknown): string {
  return isApiError(error) ? error.message : NETWORK_ERROR_MESSAGE;
}

export function AccountPage() {
  const { user, accessToken, signIn } = useAuth();
  const meQuery = useMe(Boolean(user));
  const updateProfile = useUpdateMe();
  const updatePassword = useUpdateMe();

  const [profileError, setProfileError] = useState<string | null>(null);
  const [passwordError, setPasswordError] = useState<string | null>(null);

  const account = meQuery.data ?? user;

  const profileForm = useForm<DisplayNameFormValues>({
    resolver: zodResolver(displayNameFormSchema),
    defaultValues: { displayName: account?.displayName ?? "" },
  });

  const passwordForm = useForm<ChangePasswordFormValues>({
    resolver: zodResolver(changePasswordFormSchema),
    defaultValues: { currentPassword: "", newPassword: "" },
  });

  useEffect(() => {
    if (account && !profileForm.formState.isDirty) {
      profileForm.reset({ displayName: account.displayName });
    }
  }, [account, profileForm]);

  const submitDisplayName = profileForm.handleSubmit((values) => {
    setProfileError(null);
    updateProfile.mutate(
      { displayName: values.displayName.trim() },
      {
        onSuccess: (updated) => {
          if (accessToken) {
            signIn({ accessToken, expiresIn: 900, user: updated });
          }
          profileForm.reset({ displayName: updated.displayName });
          toast.success("Display name updated");
        },
        onError: (error) => {
          if (!applyServerErrors(profileForm, error)) {
            setProfileError(errorMessage(error));
          }
        },
      },
    );
  });

  const submitPassword = passwordForm.handleSubmit((values) => {
    setPasswordError(null);
    updatePassword.mutate(
      {
        currentPassword: values.currentPassword,
        newPassword: values.newPassword,
      },
      {
        onSuccess: (updated) => {
          if (accessToken) {
            signIn({ accessToken, expiresIn: 900, user: updated });
          }
          passwordForm.reset({ currentPassword: "", newPassword: "" });
          toast.success("Password updated. Other sessions have been signed out.");
        },
        onError: (error) => {
          if (isApiError(error) && error.code === "AUTH_INVALID_CREDENTIALS") {
            passwordForm.setError("currentPassword", {
              type: "server",
              message: "The current password is incorrect.",
            });
            return;
          }
          if (!applyServerErrors(passwordForm, error)) {
            setPasswordError(errorMessage(error));
          }
        },
      },
    );
  });

  return (
    <Page width="narrow">
      <PageHeader
        title="Account settings"
        description="Manage your display name, password, and account details."
        actions={
          account?.role === "BUILDER" ? (
            <Button asChild variant="secondary">
              <Link to="/builder/profile">My builder profile</Link>
            </Button>
          ) : undefined
        }
      />

      {meQuery.isPending && !account && <Spinner label="Loading account details..." />}

      {meQuery.isError && !account && (
        <ErrorState
          title="We could not load your account"
          description={errorMessage(meQuery.error)}
          traceId={isApiError(meQuery.error) ? (meQuery.error.traceId ?? undefined) : undefined}
          onRetry={() => void meQuery.refetch()}
        />
      )}

      {account && (
        <>
          <FactList
            facts={[
              { label: "Email", value: account.email },
              { label: "Role", value: statusLabel(account.role) },
              { label: "Status", value: <StatusBadge status={account.status} /> },
              {
                label: account.role === "BUILDER" ? "Builder approval" : "Member since",
                value:
                  account.role === "BUILDER" ? (
                    account.builderApprovalStatus ? (
                      <StatusBadge status={account.builderApprovalStatus} />
                    ) : (
                      <span className="text-ink-muted">Not submitted</span>
                    )
                  ) : (
                    formatDate(account.createdAt)
                  ),
              },
            ]}
          />

          <Card>
            <Form
              aria-label="Profile details"
              onSubmit={submitDisplayName}
              errors={profileError ? [profileError] : []}
              actions={
                <Button type="submit" disabled={updateProfile.isPending}>
                  {updateProfile.isPending && <ButtonSpinner />}
                  Save display name
                </Button>
              }
            >
              <FormSection
                title="Profile"
                description="Shown on your requests, proposals, and reviews across AgentForge."
              >
                <TextField
                  label="Display name"
                  autoComplete="name"
                  error={profileForm.formState.errors.displayName?.message}
                  {...profileForm.register("displayName")}
                />
              </FormSection>
            </Form>
          </Card>

          <Card>
            <Form
              aria-label="Change password"
              onSubmit={submitPassword}
              errors={passwordError ? [passwordError] : []}
              actions={
                <Button type="submit" variant="secondary" disabled={updatePassword.isPending}>
                  {updatePassword.isPending && <ButtonSpinner />}
                  Change password
                </Button>
              }
            >
              <FormSection
                title="Password"
                description="Changing your password signs out refresh sessions on other browsers."
              >
                <TextField
                  label="Current password"
                  type="password"
                  autoComplete="current-password"
                  error={passwordForm.formState.errors.currentPassword?.message}
                  {...passwordForm.register("currentPassword")}
                />
                <TextField
                  label="New password"
                  type="password"
                  autoComplete="new-password"
                  help="At least 8 characters, including at least one letter and one number."
                  error={passwordForm.formState.errors.newPassword?.message}
                  {...passwordForm.register("newPassword")}
                />
              </FormSection>
            </Form>
          </Card>
        </>
      )}
    </Page>
  );
}
