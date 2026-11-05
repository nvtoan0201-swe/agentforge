import { Plus, Trash2 } from "lucide-react";
import { useFieldArray, useFormContext } from "react-hook-form";

import { Button, FormRow, TextArea, TextField } from "@/shared/ui";

import { LIMITS, type AgentFormValues } from "../schemas";
import { errorAt } from "./formErrors";

/** Question–answer pairs that show the agent how to reply. */
export function SampleAnswersField({ disabled }: { disabled?: boolean }) {
  const { control, register, formState } = useFormContext<AgentFormValues>();
  const pairs = useFieldArray({ control, name: "sampleAnswers" });
  const error = (path: string) => errorAt(formState.errors, path);

  return (
    <div className="flex flex-col gap-4">
      {error("sampleAnswers") && (
        <p className="text-body-sm text-danger">{error("sampleAnswers")}</p>
      )}
      {pairs.fields.map((field, index) => (
        <div key={field.id} className="flex items-start gap-2">
          <div className="grid flex-1 gap-3 sm:grid-cols-2">
            <TextArea
              label={`Question ${index + 1}`}
              rows={2}
              maxLength={LIMITS.sampleText}
              disabled={disabled}
              error={error(`sampleAnswers.${index}.question`)}
              {...register(`sampleAnswers.${index}.question`)}
            />
            <TextArea
              label={`Answer ${index + 1}`}
              rows={2}
              maxLength={LIMITS.sampleText}
              disabled={disabled}
              error={error(`sampleAnswers.${index}.answer`)}
              {...register(`sampleAnswers.${index}.answer`)}
            />
          </div>
          {!disabled && (
            <Button
              variant="ghost"
              size="icon"
              className="mt-7"
              aria-label={`Remove sample answer ${index + 1}`}
              onClick={() => pairs.remove(index)}
            >
              <Trash2 aria-hidden />
            </Button>
          )}
        </div>
      ))}
      {!disabled && (
        <Button
          variant="secondary"
          size="sm"
          className="self-start"
          disabled={pairs.fields.length >= LIMITS.sampleAnswers}
          onClick={() => pairs.append({ question: "", answer: "" })}
        >
          <Plus aria-hidden /> Add sample answer
        </Button>
      )}
    </div>
  );
}

/** When a person should take over, and the message the user then sees. */
export function HandoffRulesField({ disabled }: { disabled?: boolean }) {
  const { control, register, formState } = useFormContext<AgentFormValues>();
  const rules = useFieldArray({ control, name: "handoffRules" });
  const error = (path: string) => errorAt(formState.errors, path);

  return (
    <div className="flex flex-col gap-4">
      {error("handoffRules") && <p className="text-body-sm text-danger">{error("handoffRules")}</p>}
      {rules.fields.map((field, index) => (
        <div key={field.id} className="flex items-start gap-2 border-b border-line pb-4">
          <div className="flex flex-1 flex-col gap-3">
            <TextField
              label="Key"
              placeholder="medical-advice"
              disabled={disabled}
              error={error(`handoffRules.${index}.key`)}
              {...register(`handoffRules.${index}.key`)}
            />
            <FormRow>
              <TextArea
                label="When"
                help="The situation in which a person should take over."
                rows={2}
                maxLength={LIMITS.ruleText}
                disabled={disabled}
                error={error(`handoffRules.${index}.condition`)}
                {...register(`handoffRules.${index}.condition`)}
              />
              <TextArea
                label="Message"
                help="What the user sees instead of an answer."
                rows={2}
                maxLength={LIMITS.ruleText}
                disabled={disabled}
                error={error(`handoffRules.${index}.message`)}
                {...register(`handoffRules.${index}.message`)}
              />
            </FormRow>
          </div>
          {!disabled && (
            <Button
              variant="ghost"
              size="icon"
              className="mt-7"
              aria-label={`Remove handoff rule ${index + 1}`}
              onClick={() => rules.remove(index)}
            >
              <Trash2 aria-hidden />
            </Button>
          )}
        </div>
      ))}
      {!disabled && (
        <Button
          variant="secondary"
          size="sm"
          className="self-start"
          disabled={rules.fields.length >= LIMITS.handoffRules}
          onClick={() => rules.append({ key: "", condition: "", message: "" })}
        >
          <Plus aria-hidden /> Add handoff rule
        </Button>
      )}
    </div>
  );
}
