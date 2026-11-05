import { zodResolver } from "@hookform/resolvers/zod";
import { Plus, Trash2 } from "lucide-react";
import { useEffect, useState } from "react";
import { Controller, useFieldArray, useForm } from "react-hook-form";
import { Link } from "react-router";

import { isApiError, NETWORK_ERROR_MESSAGE } from "@/shared/api/errors";
import { useAuth } from "@/shared/auth/AuthProvider";
import { applyServerErrors } from "@/shared/lib/forms";
import type { components } from "@/shared/api/schema";
import {
  Button,
  ButtonSpinner,
  Card,
  ErrorState,
  Form,
  FormSection,
  Page,
  PageHeader,
  Spinner,
  StatusBadge,
  TagInput,
  TextArea,
  TextField,
  toast,
} from "@/shared/ui";

import { useMyBuilderProfile, useSaveBuilderProfile } from "../api";
import {
  builderProfileFormSchema,
  builderProfileToFormValues,
  builderProfileToInput,
  EMPTY_BUILDER_PROFILE_VALUES,
  type BuilderProfileFormValues,
} from "../schemas";

type ApprovalStatus = components["schemas"]["ApprovalStatus"];

const MAX_PORTFOLIO_ITEMS = 10;

function approvalGuidance(status: ApprovalStatus | null): { title: string; body: string } {
  switch (status) {
    case "APPROVED":
      return {
        title: "Approved builder profile",
        body: "Clients can view your profile, and you can browse published requests and submit proposals. Editing your profile keeps your approved status.",
      };
    case "REJECTED":
      return {
        title: "Changes needed for approval",
        body: "An administrator did not approve the previous version of your profile. Update your details below and save to resubmit it for review.",
      };
    case "PENDING":
      return {
        title: "Awaiting administrator review",
        body: "Your builder profile has been submitted. Once approved, you will be able to browse published requests and send proposals.",
      };
    default:
      return {
        title: "Complete your builder profile",
        body: "Add a clear headline, skills, and sample work to submit your profile for administrator approval.",
      };
  }
}

export function BuilderProfileEditPage() {
  const { user, accessToken, signIn } = useAuth();
  const userId = user?.id ?? "";
  const profileQuery = useMyBuilderProfile(userId);
  const saveProfile = useSaveBuilderProfile(userId);
  const [submitError, setSubmitError] = useState<string | null>(null);

  const form = useForm<BuilderProfileFormValues>({
    resolver: zodResolver(builderProfileFormSchema),
    defaultValues: EMPTY_BUILDER_PROFILE_VALUES,
  });

  const portfolioArray = useFieldArray({
    control: form.control,
    name: "portfolio",
  });

  useEffect(() => {
    if (profileQuery.isSuccess) {
      form.reset(builderProfileToFormValues(profileQuery.data));
    }
  }, [profileQuery.isSuccess, profileQuery.data, form]);

  const currentProfile = profileQuery.data ?? null;
  const effectiveStatus: ApprovalStatus | null =
    currentProfile?.approvalStatus ?? user?.builderApprovalStatus ?? null;
  const guidance = approvalGuidance(effectiveStatus);

  const onSubmit = form.handleSubmit((values) => {
    setSubmitError(null);
    saveProfile.mutate(builderProfileToInput(values), {
      onSuccess: (saved) => {
        if (user && accessToken && user.builderApprovalStatus !== saved.approvalStatus) {
          signIn({
            accessToken,
            expiresIn: 900,
            user: { ...user, builderApprovalStatus: saved.approvalStatus },
          });
        }
        form.reset(builderProfileToFormValues(saved));
        toast.success("Builder profile saved");
      },
      onError: (error) => {
        if (!applyServerErrors(form, error)) {
          setSubmitError(isApiError(error) ? error.message : NETWORK_ERROR_MESSAGE);
        }
      },
    });
  });

  return (
    <Page width="narrow">
      <PageHeader
        title="My builder profile"
        description="Present your AI agent building experience, core skills, and sample projects to clients."
        status={effectiveStatus ?? undefined}
        actions={
          currentProfile && user ? (
            <Button asChild variant="secondary">
              <Link to={`/builders/${user.id}`}>View profile</Link>
            </Button>
          ) : undefined
        }
      />

      {profileQuery.isPending ? (
        <Spinner label="Loading your builder profile..." />
      ) : profileQuery.isError ? (
        <ErrorState
          title="We could not load your builder profile"
          description={
            isApiError(profileQuery.error) ? profileQuery.error.message : NETWORK_ERROR_MESSAGE
          }
          traceId={
            isApiError(profileQuery.error) ? (profileQuery.error.traceId ?? undefined) : undefined
          }
          onRetry={() => void profileQuery.refetch()}
        />
      ) : (
        <>
          <Card
            title={guidance.title}
            action={effectiveStatus ? <StatusBadge status={effectiveStatus} /> : undefined}
          >
            <p className="text-body-sm text-ink-muted">{guidance.body}</p>
          </Card>

          <Card>
            <Form
              onSubmit={onSubmit}
              stickyActions
              errors={submitError ? [submitError] : []}
              actions={
                <Button type="submit" disabled={saveProfile.isPending}>
                  {saveProfile.isPending && <ButtonSpinner />}
                  {currentProfile ? "Save profile" : "Submit profile"}
                </Button>
              }
            >
              <FormSection
                title="Overview"
                description="Summarize the kinds of custom AI agents you build."
              >
                <TextField
                  label="Headline"
                  placeholder="Grounded RAG & customer support agent specialist"
                  error={form.formState.errors.headline?.message}
                  {...form.register("headline")}
                />
                <TextArea
                  label="Bio"
                  optional
                  rows={5}
                  maxLength={2000}
                  help="Share your approach to knowledge grounding, human handoff rules, and testing."
                  error={form.formState.errors.bio?.message}
                  {...form.register("bio")}
                />
              </FormSection>

              <FormSection
                title="Skills"
                description="Add between 1 and 20 tags so clients can match your strengths."
              >
                <Controller
                  control={form.control}
                  name="skills"
                  render={({ field, fieldState }) => (
                    <TagInput
                      label="Skill tags"
                      help="Type a skill and press Enter or comma."
                      placeholder="RAG, Helpdesk, Order Lookup..."
                      max={20}
                      value={field.value}
                      onChange={field.onChange}
                      error={fieldState.error?.message}
                    />
                  )}
                />
              </FormSection>

              <FormSection
                title="Portfolio"
                description="Highlight up to 10 past agents or relevant automation projects."
              >
                {portfolioArray.fields.length === 0 ? (
                  <p className="text-body-sm text-ink-muted">
                    No portfolio items added yet. Adding one or two examples helps administrators
                    and clients evaluate your work.
                  </p>
                ) : (
                  <div className="flex flex-col gap-4">
                    {portfolioArray.fields.map((item, index) => (
                      <div
                        key={item.id}
                        className="flex flex-col gap-3 rounded-lg border border-line bg-surface-sunken p-4"
                      >
                        <div className="flex items-center justify-between gap-2">
                          <span className="text-label text-ink">Portfolio item {index + 1}</span>
                          <Button
                            type="button"
                            variant="ghost"
                            size="sm"
                            aria-label={`Remove portfolio item ${index + 1}`}
                            onClick={() => portfolioArray.remove(index)}
                          >
                            <Trash2 aria-hidden />
                            Remove
                          </Button>
                        </div>
                        <TextField
                          label="Project title"
                          placeholder="Clinic booking & FAQ assistant"
                          error={form.formState.errors.portfolio?.[index]?.title?.message}
                          {...form.register(`portfolio.${index}.title` as const)}
                        />
                        <TextArea
                          label="Description"
                          rows={3}
                          maxLength={1000}
                          placeholder="Grounded on clinic policy PDFs with appointment handoff rules."
                          error={form.formState.errors.portfolio?.[index]?.description?.message}
                          {...form.register(`portfolio.${index}.description` as const)}
                        />
                        <TextField
                          label="Project URL"
                          optional
                          type="url"
                          placeholder="https://example.com/case-study"
                          help="Must start with https:// if provided."
                          error={form.formState.errors.portfolio?.[index]?.url?.message}
                          {...form.register(`portfolio.${index}.url` as const)}
                        />
                      </div>
                    ))}
                  </div>
                )}

                <div>
                  <Button
                    type="button"
                    variant="secondary"
                    size="sm"
                    disabled={portfolioArray.fields.length >= MAX_PORTFOLIO_ITEMS}
                    onClick={() => portfolioArray.append({ title: "", description: "", url: "" })}
                  >
                    <Plus aria-hidden />
                    Add portfolio item
                  </Button>
                </div>
              </FormSection>
            </Form>
          </Card>
        </>
      )}
    </Page>
  );
}
