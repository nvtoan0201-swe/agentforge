import { z } from "zod";

import type { components } from "@/shared/api/schema";

type AgentConfig = components["schemas"]["AgentConfig"];
type ApiAction = AgentConfig["apiActions"][number];

export const REPORT_REASONS = ["NON_DELIVERY", "POOR_QUALITY", "ABUSE", "OTHER"] as const;
export const REPORT_RESOLUTIONS = ["RELEASE", "REFUND", "DISMISS"] as const;

export const REPORT_LIMITS = {
  descriptionMin: 20,
  descriptionMax: 2000,
  noteMin: 1,
  noteMax: 2000,
} as const;

export const TEMPLATE_LIMITS = {
  name: 80,
  description: 500,
  instructions: 8000,
  sampleAnswers: 20,
  sampleText: 1000,
  handoffRules: 10,
  ruleText: 500,
  apiActions: 10,
  skills: 10,
  whenToUse: 500,
  url: 500,
  mockResponseBytes: 20 * 1024,
} as const;

const KEY_PATTERN = /^[a-z0-9]+(-[a-z0-9]+)*$/;

const keyField = z
  .string()
  .trim()
  .min(1, "Enter a key.")
  .max(40, "Use at most 40 characters.")
  .regex(KEY_PATTERN, "Use lower-case letters, numbers and single hyphens, e.g. check-slots.");

const requiredText = (label: string, max: number) =>
  z
    .string()
    .trim()
    .min(1, `Enter ${label}.`)
    .max(max, `Use at most ${max.toLocaleString("en-US")} characters.`);

const optionalText = (max: number) =>
  z
    .string()
    .trim()
    .max(max, `Use at most ${max.toLocaleString("en-US")} characters.`);

function uniqueBy<T>(field: keyof T & string, label: string) {
  return (items: T[], context: z.RefinementCtx) => {
    const seen = new Set<unknown>();
    items.forEach((item, index) => {
      const value = item[field];
      if (seen.has(value)) {
        context.addIssue({
          code: "custom",
          path: [index, field],
          message: `Another ${label} already uses this ${field}.`,
        });
      }
      seen.add(value);
    });
  };
}

/** Report violation form (`POST /projects/{projectId}/reports`). */
export const reportFormSchema = z.object({
  reason: z.enum(REPORT_REASONS, { error: "Choose what happened." }),
  description: z
    .string()
    .trim()
    .min(REPORT_LIMITS.descriptionMin, "Write at least 20 characters explaining what happened.")
    .max(REPORT_LIMITS.descriptionMax, "Use at most 2,000 characters."),
});

export type ReportFormValues = z.infer<typeof reportFormSchema>;

/** Resolve violation report form (`POST /admin/reports/{reportId}/resolve`). */
export const resolveFormSchema = z.object({
  resolution: z.enum(REPORT_RESOLUTIONS, { error: "Choose a decision." }),
  note: z
    .string()
    .trim()
    .min(REPORT_LIMITS.noteMin, "Enter a note explaining the decision.")
    .max(REPORT_LIMITS.noteMax, "Use at most 2,000 characters."),
});

export type ResolveFormValues = z.infer<typeof resolveFormSchema>;

const mockResponseField = z.string().superRefine((text, context) => {
  if (!text.trim()) return;
  try {
    JSON.parse(text);
  } catch {
    context.addIssue({ code: "custom", message: 'Enter valid JSON, e.g. {"slots": []}.' });
    return;
  }
  if (new TextEncoder().encode(text).length > TEMPLATE_LIMITS.mockResponseBytes) {
    context.addIssue({ code: "custom", message: "The mock response must be at most 20 KB." });
  }
});

const parameterPreservedSchema = z.object({
  name: z.string(),
  type: z.enum(["string", "number", "boolean"]),
  description: z.string().optional(),
  required: z.boolean(),
});

export const templateActionSchema = z.object({
  key: keyField,
  name: requiredText("a name", TEMPLATE_LIMITS.name),
  description: requiredText("when the agent should use this action", TEMPLATE_LIMITS.ruleText),
  method: z.enum(["GET", "POST"]),
  url: z
    .string()
    .trim()
    .max(TEMPLATE_LIMITS.url, `Use at most ${TEMPLATE_LIMITS.url} characters.`)
    .regex(/^https:\/\/[^\s/]+/, "Enter an address that starts with https://"),
  parameters: z.array(parameterPreservedSchema),
  mockResponse: mockResponseField,
});

export const templateSkillSchema = z.object({
  key: keyField,
  name: requiredText("a name", TEMPLATE_LIMITS.name),
  whenToUse: requiredText("when this skill should be used", TEMPLATE_LIMITS.whenToUse),
  instructions: optionalText(TEMPLATE_LIMITS.instructions),
  apiActions: z.array(templateActionSchema).max(TEMPLATE_LIMITS.apiActions),
});

export const templateConfigSchema = z.object({
  instructions: optionalText(TEMPLATE_LIMITS.instructions),
  sampleAnswers: z
    .array(
      z.object({
        question: requiredText("a question", TEMPLATE_LIMITS.sampleText),
        answer: requiredText("an answer", TEMPLATE_LIMITS.sampleText),
      }),
    )
    .max(TEMPLATE_LIMITS.sampleAnswers, `At most ${TEMPLATE_LIMITS.sampleAnswers} sample answers.`),
  handoffRules: z
    .array(
      z.object({
        key: keyField,
        condition: requiredText("when a person should take over", TEMPLATE_LIMITS.ruleText),
        message: requiredText("the message shown to the user", TEMPLATE_LIMITS.ruleText),
      }),
    )
    .max(TEMPLATE_LIMITS.handoffRules, `At most ${TEMPLATE_LIMITS.handoffRules} handoff rules.`)
    .superRefine(uniqueBy("key", "handoff rule")),
  apiActions: z
    .array(templateActionSchema)
    .max(TEMPLATE_LIMITS.apiActions, `At most ${TEMPLATE_LIMITS.apiActions} actions.`)
    .superRefine(uniqueBy("key", "action")),
  skills: z
    .array(templateSkillSchema)
    .max(TEMPLATE_LIMITS.skills, `At most ${TEMPLATE_LIMITS.skills} skills.`)
    .superRefine(uniqueBy("key", "skill")),
});

/** Template create/edit form (`POST /templates` and `PATCH /templates/{templateId}`). */
export const templateFormSchema = z.object({
  name: requiredText("a template name", TEMPLATE_LIMITS.name),
  description: optionalText(TEMPLATE_LIMITS.description),
  config: templateConfigSchema,
});

export type TemplateFormValues = z.infer<typeof templateFormSchema>;
export type TemplateActionFormValues = z.infer<typeof templateActionSchema>;
export type TemplateSkillFormValues = z.infer<typeof templateSkillSchema>;

function actionToForm(action: ApiAction): TemplateActionFormValues {
  return {
    key: action.key,
    name: action.name,
    description: action.description,
    method: action.method,
    url: action.url,
    parameters: action.parameters.map((p) => ({
      name: p.name,
      type: p.type,
      description: p.description ?? "",
      required: p.required,
    })),
    mockResponse:
      action.mockResponse === null || action.mockResponse === undefined
        ? ""
        : JSON.stringify(action.mockResponse, null, 2),
  };
}

function actionFromForm(action: TemplateActionFormValues): ApiAction {
  return {
    key: action.key,
    name: action.name,
    description: action.description,
    method: action.method,
    url: action.url,
    parameters: action.parameters.map((p) => ({
      name: p.name,
      type: p.type,
      description: p.description ?? "",
      required: p.required,
    })),
    mockResponse: action.mockResponse.trim() ? (JSON.parse(action.mockResponse) as unknown) : null,
  };
}

export function emptyTemplateFormValues(): TemplateFormValues {
  return {
    name: "",
    description: "",
    config: {
      instructions: "",
      sampleAnswers: [],
      handoffRules: [],
      apiActions: [],
      skills: [],
    },
  };
}

export function templateToFormValues(template: {
  name: string;
  description: string;
  config: AgentConfig;
}): TemplateFormValues {
  return {
    name: template.name,
    description: template.description,
    config: {
      instructions: template.config.instructions,
      sampleAnswers: template.config.sampleAnswers,
      handoffRules: template.config.handoffRules,
      apiActions: template.config.apiActions.map(actionToForm),
      skills: template.config.skills.map((s) => ({
        key: s.key,
        name: s.name,
        whenToUse: s.whenToUse,
        instructions: s.instructions,
        apiActions: s.apiActions.map(actionToForm),
      })),
    },
  };
}

/**
 * Builds the template body. The form has no document picker, so `documentIds` of the agent and of
 * each skill (matched by key) are kept from `original` instead of being cleared on edit.
 */
export function templateFormToPayload(
  values: TemplateFormValues,
  original: AgentConfig | null = null,
): {
  name: string;
  description: string;
  config: AgentConfig;
} {
  const name = values.name.trim();
  const description = values.description.trim();
  return {
    name,
    description,
    config: {
      schemaVersion: 1,
      name,
      description,
      instructions: values.config.instructions,
      sampleAnswers: values.config.sampleAnswers,
      documentIds: original?.documentIds ?? [],
      handoffRules: values.config.handoffRules,
      apiActions: values.config.apiActions.map(actionFromForm),
      skills: values.config.skills.map((s) => ({
        key: s.key,
        name: s.name,
        whenToUse: s.whenToUse,
        instructions: s.instructions,
        documentIds: original?.skills.find((o) => o.key === s.key)?.documentIds ?? [],
        apiActions: s.apiActions.map(actionFromForm),
      })),
    },
  };
}
