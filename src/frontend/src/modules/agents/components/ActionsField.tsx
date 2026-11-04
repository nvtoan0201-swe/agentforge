import { Plus, Trash2 } from "lucide-react";
import { Controller, useFieldArray, useFormContext, type Path } from "react-hook-form";

import { Button, Card, FormRow, Select, TextArea, TextField } from "@/shared/ui";

import { emptyAction, LIMITS, type AgentFormValues } from "../schemas";
import { errorAt } from "./formErrors";

type ActionsPath = "apiActions" | `skills.${number}.apiActions`;

const METHOD_OPTIONS = [
  { value: "GET", label: "GET" },
  { value: "POST", label: "POST" },
];

const TYPE_OPTIONS = [
  { value: "string", label: "Text" },
  { value: "number", label: "Number" },
  { value: "boolean", label: "Yes or no" },
];

/** API actions of the agent or of one skill: what the agent may call, with a mock response. */
export function ActionsField({ name, disabled }: { name: ActionsPath; disabled?: boolean }) {
  const { control, formState } = useFormContext<AgentFormValues>();
  const actions = useFieldArray({ control, name });
  const arrayError = errorAt(formState.errors, name);

  return (
    <div className="flex flex-col gap-3">
      {arrayError && <p className="text-body-sm text-danger">{arrayError}</p>}
      {actions.fields.map((field, index) => (
        <ActionCard
          key={field.id}
          path={`${name}.${index}`}
          index={index}
          disabled={disabled}
          onRemove={() => actions.remove(index)}
        />
      ))}
      {!disabled && (
        <Button
          variant="secondary"
          size="sm"
          className="self-start"
          disabled={actions.fields.length >= LIMITS.apiActions}
          onClick={() => actions.append(emptyAction())}
        >
          <Plus aria-hidden /> Add API action
        </Button>
      )}
    </div>
  );
}

function ActionCard({
  path,
  index,
  disabled,
  onRemove,
}: {
  path: `${ActionsPath}.${number}`;
  index: number;
  disabled?: boolean;
  onRemove: () => void;
}) {
  const { control, register, formState } = useFormContext<AgentFormValues>();
  const parameters = useFieldArray({ control, name: `${path}.parameters` });
  const error = (field: string) => errorAt(formState.errors, `${path}.${field}`);
  const field = (name: string) => `${path}.${name}` as Path<AgentFormValues>;

  return (
    <Card
      as="div"
      title={`Action ${index + 1}`}
      action={
        !disabled && (
          <Button
            variant="ghost"
            size="icon"
            aria-label={`Remove action ${index + 1}`}
            onClick={onRemove}
          >
            <Trash2 aria-hidden />
          </Button>
        )
      }
    >
      <FormRow>
        <TextField
          label="Key"
          placeholder="check-slots"
          disabled={disabled}
          error={error("key")}
          {...register(field("key"))}
        />
        <TextField
          label="Name"
          placeholder="Check free slots"
          disabled={disabled}
          error={error("name")}
          {...register(field("name"))}
        />
      </FormRow>
      <TextArea
        label="When to use"
        help="Tell the agent when this action is needed."
        rows={2}
        maxLength={LIMITS.ruleText}
        disabled={disabled}
        error={error("description")}
        {...register(field("description"))}
      />
      <div className="grid gap-4 sm:grid-cols-[120px_minmax(0,1fr)]">
        <Controller
          control={control}
          name={field("method")}
          render={({ field: method }) => (
            <Select
              label="Method"
              options={METHOD_OPTIONS}
              value={String(method.value)}
              onValueChange={method.onChange}
              disabled={disabled}
            />
          )}
        />
        <TextField
          label="URL"
          help="Only https:// addresses. The test chat never calls it; it uses the mock response."
          disabled={disabled}
          error={error("url")}
          {...register(field("url"))}
        />
      </div>
      <fieldset className="flex flex-col gap-3">
        <legend className="mb-2 text-label text-ink">Parameters</legend>
        {errorAt(formState.errors, `${path}.parameters`) && (
          <p className="text-body-sm text-danger">
            {errorAt(formState.errors, `${path}.parameters`)}
          </p>
        )}
        {parameters.fields.map((parameter, p) => (
          <div
            key={parameter.id}
            className="grid items-end gap-3 sm:grid-cols-[1fr_140px_2fr_auto_auto]"
          >
            <TextField
              label="Parameter name"
              disabled={disabled}
              error={error(`parameters.${p}.name`)}
              {...register(field(`parameters.${p}.name`))}
            />
            <Controller
              control={control}
              name={field(`parameters.${p}.type`)}
              render={({ field: type }) => (
                <Select
                  label="Type"
                  options={TYPE_OPTIONS}
                  value={String(type.value)}
                  onValueChange={type.onChange}
                  disabled={disabled}
                />
              )}
            />
            <TextField
              label="Description"
              optional
              disabled={disabled}
              error={error(`parameters.${p}.description`)}
              {...register(field(`parameters.${p}.description`))}
            />
            <label className="flex h-9 items-center gap-2 text-body text-ink">
              <input
                type="checkbox"
                className="size-4"
                disabled={disabled}
                {...register(field(`parameters.${p}.required`))}
              />
              Required
            </label>
            {!disabled && (
              <Button
                variant="ghost"
                size="icon"
                aria-label={`Remove parameter ${p + 1}`}
                onClick={() => parameters.remove(p)}
              >
                <Trash2 aria-hidden />
              </Button>
            )}
          </div>
        ))}
        {!disabled && (
          <Button
            variant="ghost"
            size="sm"
            className="self-start"
            disabled={parameters.fields.length >= LIMITS.parameters}
            onClick={() =>
              parameters.append({ name: "", type: "string", description: "", required: true })
            }
          >
            <Plus aria-hidden /> Add parameter
          </Button>
        )}
      </fieldset>
      <TextArea
        label="Mock response"
        help="JSON returned in the test chat instead of calling the URL (at most 20 KB)."
        optional
        rows={4}
        className="font-mono"
        disabled={disabled}
        error={error("mockResponse")}
        {...register(field("mockResponse"))}
      />
    </Card>
  );
}
