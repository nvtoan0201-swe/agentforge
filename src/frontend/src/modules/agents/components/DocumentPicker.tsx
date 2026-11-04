import { Controller, useFormContext } from "react-hook-form";
import { Link } from "react-router";

import { StatusBadge } from "@/shared/ui";

import type { ProjectDocument } from "../api";
import type { AgentFormValues } from "../schemas";
import { errorAt } from "./formErrors";

type DocumentsPath = "documentIds" | `skills.${number}.documentIds`;

/** Choose which project documents the agent (or one skill) searches before answering. */
export function DocumentPicker({
  name,
  label,
  documents,
  projectId,
  disabled,
}: {
  name: DocumentsPath;
  label: string;
  documents: ProjectDocument[];
  projectId: string;
  disabled?: boolean;
}) {
  const { control, formState } = useFormContext<AgentFormValues>();
  const error = errorAt(formState.errors, name);

  return (
    <Controller
      control={control}
      name={name}
      render={({ field }) => {
        const selected = new Set(field.value);
        const toggle = (id: string) =>
          field.onChange(
            selected.has(id) ? field.value.filter((value) => value !== id) : [...field.value, id],
          );
        return (
          <fieldset className="flex flex-col gap-2">
            <legend className="mb-1 text-label text-ink">{label}</legend>
            {documents.length === 0 ? (
              <p className="text-body-sm text-ink-muted">
                No documents yet.{" "}
                <Link to={`/projects/${projectId}/documents`} className="text-forge-ink underline">
                  Upload documents
                </Link>{" "}
                first.
              </p>
            ) : (
              <ul className="flex flex-col gap-2">
                {documents.map((document) => (
                  <li key={document.id} className="flex items-center gap-3">
                    <label className="flex min-w-0 flex-1 items-center gap-2 text-body text-ink">
                      <input
                        type="checkbox"
                        className="size-4"
                        checked={selected.has(document.id)}
                        disabled={disabled}
                        onChange={() => toggle(document.id)}
                      />
                      <span className="[overflow-wrap:anywhere]">{document.fileName}</span>
                    </label>
                    <StatusBadge status={document.status} />
                  </li>
                ))}
              </ul>
            )}
            {error && <p className="text-body-sm text-danger">{error}</p>}
          </fieldset>
        );
      }}
    />
  );
}
