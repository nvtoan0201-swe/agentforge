import type { FieldValues, Path, UseFormSetError } from "react-hook-form";

import { isApiError } from "@/shared/api/errors";

/** "skills[0].whenToUse" (API) -> "skills.0.whenToUse" (React Hook Form). */
export function toFormPath(field: string): string {
  return field.replace(/\[(\d+)\]/g, ".$1");
}

/**
 * Shows each VALIDATION_FAILED detail under its form field (api-conventions.md, Section 6).
 * Returns true when the error was applied to the form, false when the caller should show it in
 * another way (for example a toast).
 */
export function applyServerErrors<T extends FieldValues>(
  form: { setError: UseFormSetError<T> },
  error: unknown,
): boolean {
  if (!isApiError(error) || error.code !== "VALIDATION_FAILED" || error.details.length === 0) {
    return false;
  }
  for (const detail of error.details) {
    form.setError(toFormPath(detail.field) as Path<T>, { type: "server", message: detail.issue });
  }
  return true;
}
