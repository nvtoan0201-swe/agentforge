import { z } from "zod";

/** `Brief` of api/openapi.yaml. The same limits apply to AI output and to client edits. */
export const briefSchema = z.object({
  goal: z.string().trim().min(1, "Describe what the agent must achieve.").max(2000),
  requiredDocuments: z.array(z.string().trim().min(1).max(300)).max(20, "At most 20 documents."),
  sampleQuestions: z
    .array(z.string().trim().min(1).max(300))
    .min(1, "Add at least one sample question.")
    .max(20, "At most 20 sample questions."),
  scope: z.string().trim().min(1, "Describe what is in scope.").max(3000),
  outOfScope: z.array(z.string().trim().min(1).max(300)).max(20, "At most 20 items."),
});

export type BriefValues = z.infer<typeof briefSchema>;

export const descriptionFormSchema = z.object({
  description: z
    .string()
    .trim()
    .min(20, "Describe your need in at least 20 characters.")
    .max(5000, "Describe your need in at most 5,000 characters."),
});

export type DescriptionFormValues = z.infer<typeof descriptionFormSchema>;

export const answersFormSchema = z.object({
  answers: z.array(z.string().trim().min(1, "Answer this question.").max(1000)).min(2).max(3),
});

export type AnswersFormValues = z.infer<typeof answersFormSchema>;

/** The earliest deadline the server accepts: tomorrow in UTC. */
export function tomorrowIso(): string {
  const now = new Date();
  return new Date(Date.UTC(now.getUTCFullYear(), now.getUTCMonth(), now.getUTCDate() + 1))
    .toISOString()
    .slice(0, 10);
}

/** Step 3 accepts a partial draft; publish checks the required fields separately. */
export const briefFormSchema = z.object({
  title: z.string().trim().max(120, "Use at most 120 characters."),
  brief: briefSchema,
  budgetCents: z
    .number()
    .int("Enter a whole number of cents.")
    .positive("The budget must be greater than zero.")
    .nullable(),
  deadline: z
    .string()
    .refine(
      (deadline) => !deadline || deadline >= tomorrowIso(),
      "Choose tomorrow or a later date.",
    ),
});

export type BriefFormValues = z.infer<typeof briefFormSchema>;

export function defaultDeadline(): string {
  const now = new Date();
  return new Date(Date.UTC(now.getUTCFullYear(), now.getUTCMonth(), now.getUTCDate() + 14))
    .toISOString()
    .slice(0, 10);
}

export const EMPTY_BRIEF: BriefValues = {
  goal: "",
  requiredDocuments: [],
  sampleQuestions: [],
  scope: "",
  outOfScope: [],
};

interface StoredBriefFields {
  title: string | null;
  brief: BriefValues | null;
  budgetCents: number | null;
  deadline: string | null;
}

/** Form values for a stored request; empty fields get the form's defaults. */
export function briefFormValues(request: StoredBriefFields): BriefFormValues {
  return {
    title: request.title ?? "",
    brief: request.brief ?? EMPTY_BRIEF,
    budgetCents: request.budgetCents,
    deadline: request.deadline ?? defaultDeadline(),
  };
}

/** `RequestUpdate` body: every field is sent, and a cleared field is sent as `null`. */
export function briefUpdateBody(values: BriefFormValues) {
  return {
    title: values.title.trim() || null,
    brief: values.brief,
    budgetCents: values.budgetCents,
    deadline: values.deadline || null,
  };
}
