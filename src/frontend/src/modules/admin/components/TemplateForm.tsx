import { zodResolver } from "@hookform/resolvers/zod";
import { Plus, Trash2 } from "lucide-react";
import { useEffect, useState } from "react";
import {
  Controller,
  get,
  useFieldArray,
  useForm,
  type FieldErrors,
  type Path,
  type UseFormSetError,
} from "react-hook-form";

import { isApiError, NETWORK_ERROR_MESSAGE } from "@/shared/api/errors";
import { applyServerErrors, toFormPath } from "@/shared/lib/forms";
import { Button, Card, FormError, FormRow, Select, TextArea, TextField, toast } from "@/shared/ui";

import {
  emptyTemplateFormValues,
  TEMPLATE_LIMITS,
  templateFormSchema,
  templateFormToPayload,
  templateToFormValues,
  type TemplateFormValues,
} from "../schemas";
import { useCreateTemplate, useUpdateTemplate, type AgentTemplate } from "../templatesApi";

const METHOD_OPTIONS = [
  { value: "GET", label: "GET" },
  { value: "POST", label: "POST" },
];

function fieldError(errors: FieldErrors<TemplateFormValues>, path: string): string | undefined {
  const entry = get(errors, path) as { message?: string; root?: { message?: string } } | undefined;
  return entry?.message ?? entry?.root?.message;
}

function mapConfigDetailPath(rawField: string): string {
  if (rawField === "config.name") return "name";
  if (rawField === "config.description") return "description";
  return toFormPath(rawField);
}

/** Maps `VALIDATION_FAILED`, `TEMPLATE_NAME_TAKEN`, and `AGENT_CONFIG_INVALID` onto form fields. */
export function applyTemplateServerErrors(
  form: { setError: UseFormSetError<TemplateFormValues> },
  error: unknown,
): string[] {
  if (applyServerErrors(form, error)) {
    return [];
  }
  if (!isApiError(error)) {
    return [NETWORK_ERROR_MESSAGE];
  }
  if (error.code === "TEMPLATE_NAME_TAKEN") {
    form.setError("name", { type: "server", message: error.message });
    return [];
  }
  if (error.code === "AGENT_CONFIG_INVALID") {
    const unmapped: string[] = [];
    for (const detail of error.details) {
      const path = mapConfigDetailPath(detail.field);
      if (!path || path === "config" || path.startsWith("config.documentIds")) {
        unmapped.push(detail.issue);
      } else {
        form.setError(path as Path<TemplateFormValues>, {
          type: "server",
          message: detail.issue,
        });
      }
    }
    return [error.message, ...unmapped];
  }
  return [error.message];
}

export interface TemplateFormProps {
  /** Pass an existing template to edit, or `null` to create a new template. */
  template: AgentTemplate | null;
  onCancel: () => void;
  onSaved: (saved: AgentTemplate) => void;
}

export function TemplateForm({ template, onCancel, onSaved }: TemplateFormProps) {
  const createMutation = useCreateTemplate();
  const updateMutation = useUpdateTemplate();
  const [serverErrors, setServerErrors] = useState<string[]>([]);

  const form = useForm<TemplateFormValues>({
    resolver: zodResolver(templateFormSchema),
    defaultValues: template ? templateToFormValues(template) : emptyTemplateFormValues(),
  });

  useEffect(() => {
    form.reset(template ? templateToFormValues(template) : emptyTemplateFormValues());
    setServerErrors([]);
  }, [template, form]);

  const sampleAnswers = useFieldArray({ control: form.control, name: "config.sampleAnswers" });
  const handoffRules = useFieldArray({ control: form.control, name: "config.handoffRules" });
  const apiActions = useFieldArray({ control: form.control, name: "config.apiActions" });
  const skills = useFieldArray({ control: form.control, name: "config.skills" });

  const pending = createMutation.isPending || updateMutation.isPending;
  const { errors } = form.formState;
  const err = (path: string) => fieldError(errors, path);

  function onSubmit(values: TemplateFormValues) {
    setServerErrors([]);
    const payload = templateFormToPayload(values, template?.config ?? null);
    if (template) {
      updateMutation.mutate(
        { templateId: template.id, body: payload },
        {
          onSuccess: (updated) => {
            toast.success(`Template “${updated.name}” updated.`);
            onSaved(updated);
          },
          onError: (failure) => setServerErrors(applyTemplateServerErrors(form, failure)),
        },
      );
    } else {
      createMutation.mutate(payload, {
        onSuccess: (created) => {
          toast.success(`Template “${created.name}” created.`);
          onSaved(created);
        },
        onError: (failure) => setServerErrors(applyTemplateServerErrors(form, failure)),
      });
    }
  }

  return (
    <section
      aria-label={template ? `Edit template ${template.name}` : "New template"}
      className="card pad tp-form-card"
    >
      <form
        aria-label={template ? "Edit template" : "New template"}
        noValidate
        onSubmit={(event) => void form.handleSubmit(onSubmit)(event)}
        style={{ display: "flex", flexDirection: "column", gap: 20 }}
      >
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            gap: 12,
          }}
        >
          <h2 className="st-t">{template ? `Edit “${template.name}”` : "New template"}</h2>
        </div>

        <FormError errors={serverErrors} />

        <FormRow>
          <TextField
            label="Template name"
            placeholder="FAQ Assistant"
            disabled={pending}
            error={err("name")}
            {...form.register("name")}
          />
          <TextField
            label="Description"
            optional
            placeholder="Answers frequently asked questions from documents"
            disabled={pending}
            error={err("description")}
            {...form.register("description")}
          />
        </FormRow>

        <TextArea
          label="Instructions"
          optional
          rows={4}
          maxLength={TEMPLATE_LIMITS.instructions}
          help="Starting instructions builders receive when they pick this template."
          disabled={pending}
          error={err("config.instructions")}
          {...form.register("config.instructions")}
        />

        {/* Sample answers */}
        <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <h3 className="h3" style={{ margin: 0 }}>
              Sample answers
            </h3>
            <Button
              variant="secondary"
              size="sm"
              disabled={pending || sampleAnswers.fields.length >= TEMPLATE_LIMITS.sampleAnswers}
              onClick={() => sampleAnswers.append({ question: "", answer: "" })}
            >
              <Plus aria-hidden /> Add sample answer
            </Button>
          </div>
          {err("config.sampleAnswers") && (
            <p role="alert" className="err">
              {err("config.sampleAnswers")}
            </p>
          )}
          {sampleAnswers.fields.map((field, index) => (
            <Card
              key={field.id}
              as="div"
              title={`Sample answer ${index + 1}`}
              action={
                <Button
                  variant="ghost"
                  size="icon"
                  disabled={pending}
                  aria-label={`Remove sample answer ${index + 1}`}
                  onClick={() => sampleAnswers.remove(index)}
                >
                  <Trash2 aria-hidden />
                </Button>
              }
            >
              <FormRow>
                <TextArea
                  label={`Question ${index + 1}`}
                  rows={2}
                  maxLength={TEMPLATE_LIMITS.sampleText}
                  disabled={pending}
                  error={err(`config.sampleAnswers.${index}.question`)}
                  {...form.register(`config.sampleAnswers.${index}.question`)}
                />
                <TextArea
                  label={`Answer ${index + 1}`}
                  rows={2}
                  maxLength={TEMPLATE_LIMITS.sampleText}
                  disabled={pending}
                  error={err(`config.sampleAnswers.${index}.answer`)}
                  {...form.register(`config.sampleAnswers.${index}.answer`)}
                />
              </FormRow>
            </Card>
          ))}
        </div>

        {/* Handoff rules */}
        <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <h3 className="h3" style={{ margin: 0 }}>
              Handoff rules
            </h3>
            <Button
              variant="secondary"
              size="sm"
              disabled={pending || handoffRules.fields.length >= TEMPLATE_LIMITS.handoffRules}
              onClick={() => handoffRules.append({ key: "", condition: "", message: "" })}
            >
              <Plus aria-hidden /> Add handoff rule
            </Button>
          </div>
          {err("config.handoffRules") && (
            <p role="alert" className="err">
              {err("config.handoffRules")}
            </p>
          )}
          {handoffRules.fields.map((field, index) => (
            <Card
              key={field.id}
              as="div"
              title={`Handoff rule ${index + 1}`}
              action={
                <Button
                  variant="ghost"
                  size="icon"
                  disabled={pending}
                  aria-label={`Remove handoff rule ${index + 1}`}
                  onClick={() => handoffRules.remove(index)}
                >
                  <Trash2 aria-hidden />
                </Button>
              }
            >
              <TextField
                label={`Handoff key ${index + 1}`}
                placeholder="complaint"
                disabled={pending}
                error={err(`config.handoffRules.${index}.key`)}
                {...form.register(`config.handoffRules.${index}.key`)}
              />
              <FormRow>
                <TextArea
                  label={`When ${index + 1}`}
                  rows={2}
                  maxLength={TEMPLATE_LIMITS.ruleText}
                  disabled={pending}
                  error={err(`config.handoffRules.${index}.condition`)}
                  {...form.register(`config.handoffRules.${index}.condition`)}
                />
                <TextArea
                  label={`Message ${index + 1}`}
                  rows={2}
                  maxLength={TEMPLATE_LIMITS.ruleText}
                  disabled={pending}
                  error={err(`config.handoffRules.${index}.message`)}
                  {...form.register(`config.handoffRules.${index}.message`)}
                />
              </FormRow>
            </Card>
          ))}
        </div>

        {/* API actions */}
        <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <h3 className="h3" style={{ margin: 0 }}>
              API actions
            </h3>
            <Button
              variant="secondary"
              size="sm"
              disabled={pending || apiActions.fields.length >= TEMPLATE_LIMITS.apiActions}
              onClick={() =>
                apiActions.append({
                  key: "",
                  name: "",
                  description: "",
                  method: "GET",
                  url: "https://",
                  parameters: [],
                  mockResponse: "",
                })
              }
            >
              <Plus aria-hidden /> Add API action
            </Button>
          </div>
          {err("config.apiActions") && (
            <p role="alert" className="err">
              {err("config.apiActions")}
            </p>
          )}
          {apiActions.fields.map((field, index) => (
            <Card
              key={field.id}
              as="div"
              title={`API action ${index + 1}`}
              action={
                <Button
                  variant="ghost"
                  size="icon"
                  disabled={pending}
                  aria-label={`Remove API action ${index + 1}`}
                  onClick={() => apiActions.remove(index)}
                >
                  <Trash2 aria-hidden />
                </Button>
              }
            >
              <FormRow>
                <TextField
                  label={`Action key ${index + 1}`}
                  placeholder="order-status"
                  disabled={pending}
                  error={err(`config.apiActions.${index}.key`)}
                  {...form.register(`config.apiActions.${index}.key`)}
                />
                <TextField
                  label={`Action name ${index + 1}`}
                  placeholder="Check order status"
                  disabled={pending}
                  error={err(`config.apiActions.${index}.name`)}
                  {...form.register(`config.apiActions.${index}.name`)}
                />
              </FormRow>
              <TextArea
                label={`Action when to use ${index + 1}`}
                rows={2}
                maxLength={TEMPLATE_LIMITS.ruleText}
                disabled={pending}
                error={err(`config.apiActions.${index}.description`)}
                {...form.register(`config.apiActions.${index}.description`)}
              />
              <div className="grid gap-4 sm:grid-cols-[120px_minmax(0,1fr)]">
                <Controller
                  control={form.control}
                  name={`config.apiActions.${index}.method`}
                  render={({ field: method }) => (
                    <Select
                      label={`Method ${index + 1}`}
                      options={METHOD_OPTIONS}
                      value={method.value}
                      onValueChange={method.onChange}
                      disabled={pending}
                    />
                  )}
                />
                <TextField
                  label={`Action URL ${index + 1}`}
                  disabled={pending}
                  error={err(`config.apiActions.${index}.url`)}
                  {...form.register(`config.apiActions.${index}.url`)}
                />
              </div>
              <TextArea
                label={`Mock response ${index + 1}`}
                optional
                rows={3}
                className="font-mono"
                disabled={pending}
                error={err(`config.apiActions.${index}.mockResponse`)}
                {...form.register(`config.apiActions.${index}.mockResponse`)}
              />
            </Card>
          ))}
        </div>

        {/* Skills */}
        <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <h3 className="h3" style={{ margin: 0 }}>
              Skills
            </h3>
            <Button
              variant="secondary"
              size="sm"
              disabled={pending || skills.fields.length >= TEMPLATE_LIMITS.skills}
              onClick={() =>
                skills.append({
                  key: "",
                  name: "",
                  whenToUse: "",
                  instructions: "",
                  apiActions: [],
                })
              }
            >
              <Plus aria-hidden /> Add skill
            </Button>
          </div>
          {err("config.skills") && (
            <p role="alert" className="err">
              {err("config.skills")}
            </p>
          )}
          {skills.fields.map((field, index) => (
            <Card
              key={field.id}
              as="div"
              title={`Skill ${index + 1}`}
              action={
                <Button
                  variant="ghost"
                  size="icon"
                  disabled={pending}
                  aria-label={`Remove skill ${index + 1}`}
                  onClick={() => skills.remove(index)}
                >
                  <Trash2 aria-hidden />
                </Button>
              }
            >
              <FormRow>
                <TextField
                  label={`Skill key ${index + 1}`}
                  placeholder="billing"
                  disabled={pending}
                  error={err(`config.skills.${index}.key`)}
                  {...form.register(`config.skills.${index}.key`)}
                />
                <TextField
                  label={`Skill name ${index + 1}`}
                  placeholder="Billing questions"
                  disabled={pending}
                  error={err(`config.skills.${index}.name`)}
                  {...form.register(`config.skills.${index}.name`)}
                />
              </FormRow>
              <TextArea
                label={`Skill when to use ${index + 1}`}
                rows={2}
                maxLength={TEMPLATE_LIMITS.whenToUse}
                disabled={pending}
                error={err(`config.skills.${index}.whenToUse`)}
                {...form.register(`config.skills.${index}.whenToUse`)}
              />
              <TextArea
                label={`Skill instructions ${index + 1}`}
                optional
                rows={3}
                maxLength={TEMPLATE_LIMITS.instructions}
                disabled={pending}
                error={err(`config.skills.${index}.instructions`)}
                {...form.register(`config.skills.${index}.instructions`)}
              />
            </Card>
          ))}
        </div>

        <div style={{ display: "flex", justifyContent: "flex-end", gap: 10 }}>
          <button type="button" className="btn btn-sec" disabled={pending} onClick={onCancel}>
            Cancel
          </button>
          <button type="submit" className="btn btn-primary" disabled={pending}>
            {pending ? "Saving..." : template ? "Save template" : "Create template"}
          </button>
        </div>
      </form>
    </section>
  );
}
