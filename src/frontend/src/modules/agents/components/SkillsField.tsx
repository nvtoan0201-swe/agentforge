import { BookmarkPlus, Plus, Trash2 } from "lucide-react";
import { useState } from "react";
import { useFieldArray, useFormContext } from "react-hook-form";

import { Button, Card, FormRow, Select, TextArea, TextField } from "@/shared/ui";

import type { LibrarySkill, ProjectDocument } from "../api";
import { emptySkill, LIMITS, type AgentFormValues } from "../schemas";
import { ActionsField } from "./ActionsField";
import { DocumentPicker } from "./DocumentPicker";
import { errorAt } from "./formErrors";

export interface SkillsFieldProps {
  projectId: string;
  documents: ProjectDocument[];
  librarySkills: LibrarySkill[];
  pending: boolean;
  onSaveToLibrary: (skillKey: string) => void;
  onImport: (librarySkillId: string) => void;
}

/** Skills split the agent into capabilities that are used only when a question matches them. */
export function SkillsField({
  projectId,
  documents,
  librarySkills,
  pending,
  onSaveToLibrary,
  onImport,
}: SkillsFieldProps) {
  const { control, register, formState, getValues } = useFormContext<AgentFormValues>();
  const skills = useFieldArray({ control, name: "skills" });
  const [librarySkillId, setLibrarySkillId] = useState("");
  const error = (path: string) => errorAt(formState.errors, path);
  const full = skills.fields.length >= LIMITS.skills;

  return (
    <div className="flex flex-col gap-4">
      {error("skills") && <p className="text-body-sm text-danger">{error("skills")}</p>}
      {skills.fields.map((field, index) => (
        <Card
          key={field.id}
          as="div"
          title={`Skill ${index + 1}`}
          action={
            <div className="flex gap-1">
              <Button
                variant="ghost"
                size="sm"
                disabled={pending}
                onClick={() => onSaveToLibrary(getValues(`skills.${index}.key`))}
              >
                <BookmarkPlus aria-hidden /> Save to library
              </Button>
              <Button
                variant="ghost"
                size="icon"
                aria-label={`Remove skill ${index + 1}`}
                onClick={() => skills.remove(index)}
              >
                <Trash2 aria-hidden />
              </Button>
            </div>
          }
        >
          <FormRow>
            <TextField
              label="Key"
              placeholder="billing"
              error={error(`skills.${index}.key`)}
              {...register(`skills.${index}.key`)}
            />
            <TextField
              label="Name"
              placeholder="Billing questions"
              error={error(`skills.${index}.name`)}
              {...register(`skills.${index}.name`)}
            />
          </FormRow>
          <TextArea
            label="When to use"
            help="The kind of question this skill answers. The agent reads it to pick a skill."
            rows={2}
            maxLength={LIMITS.whenToUse}
            error={error(`skills.${index}.whenToUse`)}
            {...register(`skills.${index}.whenToUse`)}
          />
          <TextArea
            label="Skill instructions"
            optional
            rows={4}
            maxLength={LIMITS.instructions}
            error={error(`skills.${index}.instructions`)}
            {...register(`skills.${index}.instructions`)}
          />
          <DocumentPicker
            name={`skills.${index}.documentIds`}
            label="Skill documents"
            documents={documents}
            projectId={projectId}
          />
          <div className="flex flex-col gap-2">
            <h4 className="text-label text-ink">Skill API actions</h4>
            <ActionsField name={`skills.${index}.apiActions`} />
          </div>
        </Card>
      ))}
      <div className="flex flex-wrap items-end gap-3">
        <Button
          variant="secondary"
          size="sm"
          disabled={full}
          onClick={() => skills.append(emptySkill())}
        >
          <Plus aria-hidden /> Add skill
        </Button>
        {librarySkills.length > 0 && (
          <>
            <Select
              label="Import from library"
              className="w-[260px]"
              placeholder="Choose a saved skill"
              options={librarySkills.map((skill) => ({ value: skill.id, label: skill.name }))}
              value={librarySkillId}
              onValueChange={setLibrarySkillId}
            />
            <Button
              variant="secondary"
              size="sm"
              disabled={!librarySkillId || full || pending}
              onClick={() => onImport(librarySkillId)}
            >
              Import skill
            </Button>
          </>
        )}
      </div>
    </div>
  );
}
