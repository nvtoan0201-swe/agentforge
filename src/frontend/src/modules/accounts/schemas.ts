import { z } from "zod";

import type { components } from "@/shared/api/schema";

type BuilderProfileRecord = components["schemas"]["BuilderProfile"];
type BuilderProfileInput = components["schemas"]["BuilderProfileInput"];

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const HTTPS_URL_PATTERN = /^https:\/\/[^\s/$.?#].[^\s]*$/i;

export const emailFieldSchema = z
  .string()
  .trim()
  .min(1, "Enter your email address.")
  .max(254, "Use at most 254 characters.")
  .regex(EMAIL_PATTERN, "Enter a valid email address.");

export const passwordFieldSchema = z
  .string()
  .min(8, "Use at least 8 characters.")
  .max(128, "Use at most 128 characters.")
  .refine((value) => /[A-Za-z]/.test(value), "Include at least one letter.")
  .refine((value) => /\d/.test(value), "Include at least one number.");

export const loginFormSchema = z.object({
  email: emailFieldSchema,
  password: z.string().min(1, "Enter your password.").max(128, "Use at most 128 characters."),
});

export type LoginFormValues = z.infer<typeof loginFormSchema>;

export const registerFormSchema = z.object({
  displayName: z
    .string()
    .trim()
    .min(1, "Enter your display name.")
    .min(2, "Use at least 2 characters.")
    .max(80, "Use at most 80 characters."),
  email: emailFieldSchema,
  password: passwordFieldSchema,
  role: z.enum(["CLIENT", "BUILDER"]),
});

export type RegisterFormValues = z.infer<typeof registerFormSchema>;

export const forgotPasswordFormSchema = z.object({
  email: emailFieldSchema,
});

export type ForgotPasswordFormValues = z.infer<typeof forgotPasswordFormSchema>;

export const resetPasswordFormSchema = z
  .object({
    newPassword: passwordFieldSchema,
    confirmPassword: z.string().min(1, "Confirm your new password."),
  })
  .refine((values) => values.newPassword === values.confirmPassword, {
    path: ["confirmPassword"],
    message: "Passwords do not match.",
  });

export type ResetPasswordFormValues = z.infer<typeof resetPasswordFormSchema>;

export const displayNameFormSchema = z.object({
  displayName: z
    .string()
    .trim()
    .min(1, "Enter your display name.")
    .min(2, "Use at least 2 characters.")
    .max(80, "Use at most 80 characters."),
});

export type DisplayNameFormValues = z.infer<typeof displayNameFormSchema>;

export const changePasswordFormSchema = z.object({
  currentPassword: z
    .string()
    .min(1, "Enter your current password.")
    .max(128, "Use at most 128 characters."),
  newPassword: passwordFieldSchema,
});

export type ChangePasswordFormValues = z.infer<typeof changePasswordFormSchema>;

export const portfolioItemFormSchema = z.object({
  title: z.string().trim().min(1, "Enter a project title.").max(120, "Use at most 120 characters."),
  description: z
    .string()
    .trim()
    .min(1, "Describe what you built.")
    .max(1000, "Use at most 1,000 characters."),
  url: z
    .string()
    .trim()
    .max(500, "Use at most 500 characters.")
    .refine(
      (value) => value === "" || HTTPS_URL_PATTERN.test(value),
      "Enter an https:// link or leave this field blank.",
    ),
});

export type PortfolioItemFormValues = z.infer<typeof portfolioItemFormSchema>;

export const builderProfileFormSchema = z.object({
  headline: z
    .string()
    .trim()
    .min(1, "Add a headline describing your specialty.")
    .max(120, "Use at most 120 characters."),
  bio: z.string().trim().max(2000, "Use at most 2,000 characters."),
  skills: z
    .array(z.string().trim().min(1).max(40, "Each skill can use at most 40 characters."))
    .min(1, "Add at least one skill.")
    .max(20, "Add at most 20 skills."),
  portfolio: z.array(portfolioItemFormSchema).max(10, "Add at most 10 portfolio items."),
});

export type BuilderProfileFormValues = z.infer<typeof builderProfileFormSchema>;

export const EMPTY_BUILDER_PROFILE_VALUES: BuilderProfileFormValues = {
  headline: "",
  bio: "",
  skills: [],
  portfolio: [],
};

export function builderProfileToFormValues(
  profile: BuilderProfileRecord | null | undefined,
): BuilderProfileFormValues {
  if (!profile) {
    return EMPTY_BUILDER_PROFILE_VALUES;
  }
  return {
    headline: profile.headline,
    bio: profile.bio ?? "",
    skills: [...profile.skills],
    portfolio: profile.portfolio.map((item) => ({
      title: item.title,
      description: item.description,
      url: item.url ?? "",
    })),
  };
}

export function builderProfileToInput(values: BuilderProfileFormValues): BuilderProfileInput {
  return {
    headline: values.headline.trim(),
    bio: values.bio.trim() ? values.bio.trim() : null,
    skills: values.skills.map((skill) => skill.trim()).filter(Boolean),
    portfolio: values.portfolio.map((item) => ({
      title: item.title.trim(),
      description: item.description.trim(),
      url: item.url.trim() ? item.url.trim() : null,
    })),
  };
}
