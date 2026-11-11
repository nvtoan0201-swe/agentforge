import { zodResolver } from "@hookform/resolvers/zod";
import { useEffect, useState } from "react";
import { useForm } from "react-hook-form";
import { Link } from "react-router";

import { isApiError, NETWORK_ERROR_MESSAGE, traceIdOf } from "@/shared/api/errors";
import { useAuth } from "@/shared/auth/AuthProvider";
import { formatDate } from "@/shared/lib/dates";
import { applyServerErrors } from "@/shared/lib/forms";
import { statusLabel } from "@/shared/lib/status";
import {
  Avatar,
  ButtonSpinner,
  ErrorState,
  FactPill,
  ScreenHeader,
  Spinner,
  StatusBadge,
  TextField,
  Tip,
  toast,
} from "@/shared/ui";

import "./account.css";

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

  const isBuilder = account?.role === "BUILDER";
  return (
    <main className="pc pg-account">
      <div className="contents">
        <ScreenHeader
          title="Account settings"
          tip={
            <Tip mood="idle" fh={52}>
              Keep your <b>password</b> strong and unique.
            </Tip>
          }
          actions={
            isBuilder ? (
              <Link to="/builder/profile" className="btn btn-sec">
                My builder profile
              </Link>
            ) : undefined
          }
        />

        {meQuery.isPending && !account && <Spinner label="Loading account details..." />}

        {meQuery.isError && !account && (
          <ErrorState
            title="We could not load your account"
            description={errorMessage(meQuery.error)}
            traceId={traceIdOf(meQuery.error)}
            onRetry={() => void meQuery.refetch()}
          />
        )}

        {account && (
          <div className="g2">
            <section
              className="card pad"
              style={{ display: "flex", flexDirection: "column", gap: 18 }}
            >
              <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
                <Avatar name={account.displayName} id={account.id} size={64} />
                <div style={{ display: "flex", flexDirection: "column", gap: 4 }}>
                  <b style={{ fontSize: 17 }}>{account.displayName}</b>
                  <span style={{ color: "var(--muted)", fontSize: 14 }}>{account.email}</span>
                </div>
              </div>
              <div className="facts-row">
                <FactPill>{statusLabel(account.role)}</FactPill>
                <StatusBadge status={account.status} />
                {isBuilder ? (
                  account.builderApprovalStatus ? (
                    <StatusBadge status={account.builderApprovalStatus} />
                  ) : (
                    <FactPill>Not submitted</FactPill>
                  )
                ) : (
                  <FactPill>Member since {formatDate(account.createdAt)}</FactPill>
                )}
              </div>
              <form
                noValidate
                aria-label="Profile details"
                onSubmit={submitDisplayName}
                className="acc-form"
              >
                <h2 className="st-t">Profile</h2>
                {profileError && (
                  <div role="alert" className="acc-err">
                    {profileError}
                  </div>
                )}
                <TextField
                  label="Display name"
                  autoComplete="name"
                  help="Shown on your requests, proposals, and reviews across AgentForge."
                  error={profileForm.formState.errors.displayName?.message}
                  {...profileForm.register("displayName")}
                />
                <button
                  type="submit"
                  className="btn btn-primary"
                  disabled={updateProfile.isPending}
                >
                  {updateProfile.isPending && <ButtonSpinner />}
                  Save display name
                </button>
              </form>
            </section>

            <section className="card pad">
              <form
                noValidate
                aria-label="Change password"
                onSubmit={submitPassword}
                className="acc-form"
              >
                <h2 className="st-t">Password</h2>
                <p style={{ margin: 0, color: "var(--muted)", fontSize: 14 }}>
                  Changing your password signs out refresh sessions on other browsers.
                </p>
                {passwordError && (
                  <div role="alert" className="acc-err">
                    {passwordError}
                  </div>
                )}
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
                <button type="submit" className="btn btn-sec" disabled={updatePassword.isPending}>
                  {updatePassword.isPending && <ButtonSpinner />}
                  Change password
                </button>
              </form>
            </section>
          </div>
        )}
      </div>
    </main>
  );
}
