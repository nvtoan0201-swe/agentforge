import { Controller, type UseFormReturn } from "react-hook-form";

import {
  DateInput,
  FormRow,
  MoneyInput,
  TagInput,
  TextArea,
  TextField,
} from "@/shared/ui";

import { tomorrowIso, type BriefFormValues } from "../schemas";

export function RequestBriefFields({ form }: { form: UseFormReturn<BriefFormValues> }) {
  const {
    control,
    register,
    formState: { errors },
  } = form;

  return (
    <>
      <TextField
        label="Title"
        placeholder="Customer support assistant"
        error={errors.title?.message}
        {...register("title")}
      />
      <TextArea
        label="Goal"
        help="What must the agent achieve for your business?"
        maxLength={2000}
        rows={3}
        error={errors.brief?.goal?.message}
        {...register("brief.goal")}
      />
      <TextArea
        label="Scope"
        help="What should the agent answer or do?"
        maxLength={3000}
        rows={4}
        error={errors.brief?.scope?.message}
        {...register("brief.scope")}
      />
      <Controller
        control={control}
        name="brief.requiredDocuments"
        render={({ field }) => (
          <TagInput
            label="Documents to prepare"
            help="Press Enter after each document the agent should use."
            max={20}
            value={field.value}
            onChange={field.onChange}
            error={errors.brief?.requiredDocuments?.message}
          />
        )}
      />
      <Controller
        control={control}
        name="brief.sampleQuestions"
        render={({ field }) => (
          <TagInput
            label="Sample questions"
            help="Add one to twenty questions the agent must answer."
            max={20}
            value={field.value}
            onChange={field.onChange}
            error={errors.brief?.sampleQuestions?.message}
          />
        )}
      />
      <Controller
        control={control}
        name="brief.outOfScope"
        render={({ field }) => (
          <TagInput
            label="Out of scope"
            help="Press Enter after each task the agent must not do."
            max={20}
            value={field.value}
            onChange={field.onChange}
            error={errors.brief?.outOfScope?.message}
          />
        )}
      />
      <FormRow>
        <Controller
          control={control}
          name="budgetCents"
          render={({ field }) => (
            <MoneyInput
              label="Budget"
              help="The maximum you want to pay the builder."
              valueCents={field.value}
              onChangeCents={field.onChange}
              error={errors.budgetCents?.message}
            />
          )}
        />
        <DateInput
          label="Deadline"
          help="The earliest date is tomorrow."
          min={tomorrowIso()}
          error={errors.deadline?.message}
          {...register("deadline")}
        />
      </FormRow>
    </>
  );
}
