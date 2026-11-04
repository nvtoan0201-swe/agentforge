import { z } from "zod";

import type { AgentConfig } from "./api";

/** Limits of data-model.md, Section 5 (the server checks them again). */
export const LIMITS = {
  name: 80,
  description: 500,
  instructions: 8000,
  sampleAnswers: 20,
  sampleText: 1000,
  handoffRules: 10,
  ruleText: 500,
  apiActions: 10,
  parameters: 10,
  skills: 10,
  whenToUse: 500,
  url: 500,
  mockResponseBytes: 20 * 1024,
  documentBytes: 10 * 1024 * 1024,
} as const;

export const DOCUMENT_EXTENSIONS = [".pdf", ".docx", ".txt", ".md"] as const;

const KEY_PATTERN = /^[a-z0-9]+(-[a-z0-9]+)*$/;
const PARAMETER_PATTERN = /^[a-zA-Z_][a-zA-Z0-9_]*$/;

const keyField = z
  .string()
  .trim()
  .min(1, "Enter a key.")
  .max(40, "Use at most 40 characters.")
  .regex(KEY_PATTERN, "Use lower-case letters, numbers and single hyphens, e.g. check-slots.");

const required = (label: string, max: number) =>
  z
    .string()
    .trim()
    .min(1, `Enter ${label}.`)
    .max(max, `Use at most ${max.toLocaleString("en-US")} characters.`);

const optional = (max: number) =>
  z
    .string()
    .trim()
    .max(max, `Use at most ${max.toLocaleString("en-US")} characters.`);

/** Adds an error to every item whose `field` repeats an earlier item's value. */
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

export const parameterSchema = z.object({
  name: z
    .string()
    .trim()
    .min(1, "Enter a name.")
    .max(40, "Use at most 40 characters.")
    .regex(PARAMETER_PATTERN, "Use letters, numbers and underscores, e.g. date."),
  type: z.enum(["string", "number", "boolean"]),
  description: optional(300),
  required: z.boolean(),
});

/** `mockResponse` is edited as JSON text; an empty box means `null`. */
export const mockResponseSchema = z.string().superRefine((text, context) => {
  if (!text.trim()) return;
  try {
    JSON.parse(text);
  } catch {
    context.addIssue({ code: "custom", message: 'Enter valid JSON, e.g. {"slots": []}.' });
    return;
  }
  if (new TextEncoder().encode(text).length > LIMITS.mockResponseBytes) {
    context.addIssue({ code: "custom", message: "The mock response must be at most 20 KB." });
  }
});

export const actionSchema = z.object({
  key: keyField,
  name: required("a name", LIMITS.name),
  description: required("when the agent should use this action", LIMITS.ruleText),
  method: z.enum(["GET", "POST"]),
  url: z
    .string()
    .trim()
    .max(LIMITS.url, `Use at most ${LIMITS.url} characters.`)
    .regex(/^https:\/\/[^\s/]+/, "Enter an address that starts with https://"),
  parameters: z
    .array(parameterSchema)
    .max(LIMITS.parameters, `At most ${LIMITS.parameters} parameters.`)
    .superRefine(uniqueBy("name", "parameter")),
  mockResponse: mockResponseSchema,
});

const actionsSchema = z
  .array(actionSchema)
  .max(LIMITS.apiActions, `At most ${LIMITS.apiActions} actions.`)
  .superRefine(uniqueBy("key", "action"));

export const skillSchema = z.object({
  key: keyField,
  name: required("a name", LIMITS.name),
  whenToUse: required("when this skill should be used", LIMITS.whenToUse),
  instructions: optional(LIMITS.instructions),
  documentIds: z.array(z.string()),
  apiActions: actionsSchema,
});

/** The agent editor form: `AgentConfig` with mock responses as JSON text. */
export const agentFormSchema = z.object({
  name: required("a name", LIMITS.name),
  description: optional(LIMITS.description),
  instructions: optional(LIMITS.instructions),
  sampleAnswers: z
    .array(
      z.object({
        question: required("a question", LIMITS.sampleText),
        answer: required("an answer", LIMITS.sampleText),
      }),
    )
    .max(LIMITS.sampleAnswers, `At most ${LIMITS.sampleAnswers} sample answers.`),
  documentIds: z.array(z.string()),
  handoffRules: z
    .array(
      z.object({
        key: keyField,
        condition: required("when a person should take over", LIMITS.ruleText),
        message: required("the message shown to the user", LIMITS.ruleText),
      }),
    )
    .max(LIMITS.handoffRules, `At most ${LIMITS.handoffRules} handoff rules.`)
    .superRefine(uniqueBy("key", "handoff rule")),
  apiActions: actionsSchema,
  skills: z
    .array(skillSchema)
    .max(LIMITS.skills, `At most ${LIMITS.skills} skills.`)
    .superRefine(uniqueBy("key", "skill")),
});

export type AgentFormValues = z.infer<typeof agentFormSchema>;
export type ActionFormValues = z.infer<typeof actionSchema>;
export type SkillFormValues = z.infer<typeof skillSchema>;

type ApiAction = AgentConfig["apiActions"][number];

function actionToForm(action: ApiAction): ActionFormValues {
  return {
    ...action,
    parameters: action.parameters.map((p) => ({ ...p, description: p.description ?? "" })),
    mockResponse:
      action.mockResponse === null || action.mockResponse === undefined
        ? ""
        : JSON.stringify(action.mockResponse, null, 2),
  };
}

function actionFromForm(action: ActionFormValues): ApiAction {
  return {
    ...action,
    mockResponse: action.mockResponse.trim() ? (JSON.parse(action.mockResponse) as unknown) : null,
  };
}

export function configToForm(config: AgentConfig): AgentFormValues {
  return {
    name: config.name,
    description: config.description,
    instructions: config.instructions,
    sampleAnswers: config.sampleAnswers,
    documentIds: config.documentIds,
    handoffRules: config.handoffRules,
    apiActions: config.apiActions.map(actionToForm),
    skills: config.skills.map((skill) => ({
      ...skill,
      instructions: skill.instructions,
      apiActions: skill.apiActions.map(actionToForm),
    })),
  };
}

export function formToConfig(values: AgentFormValues): AgentConfig {
  return {
    schemaVersion: 1,
    ...values,
    apiActions: values.apiActions.map(actionFromForm),
    skills: values.skills.map((skill) => ({
      ...skill,
      apiActions: skill.apiActions.map(actionFromForm),
    })),
  };
}

export function emptyAction(): ActionFormValues {
  return {
    key: "",
    name: "",
    description: "",
    method: "GET",
    url: "https://",
    parameters: [],
    mockResponse: "",
  };
}

export function emptySkill(): SkillFormValues {
  return { key: "", name: "", whenToUse: "", instructions: "", documentIds: [], apiActions: [] };
}

/** "config.skills[0].key" (AGENT_CONFIG_INVALID) -> "skills.0.key" (React Hook Form). */
export function configFieldToFormPath(field: string): string {
  return field.replace(/^config\.?/, "").replace(/\[(\d+)\]/g, ".$1");
}

/** Problem with a file before it is sent, or null when it can be uploaded. */
export function documentProblem(file: File): string | null {
  const name = file.name.toLowerCase();
  if (!DOCUMENT_EXTENSIONS.some((extension) => name.endsWith(extension))) {
    return `${file.name}: only PDF, DOCX, TXT and MD files are allowed.`;
  }
  if (file.size > LIMITS.documentBytes) {
    return `${file.name}: the file is larger than 10 MB.`;
  }
  return null;
}
