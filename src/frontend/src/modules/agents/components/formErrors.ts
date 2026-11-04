import { get, type FieldErrors, type FieldValues } from "react-hook-form";

/** Message of the error at `path` ("skills.0.key"), including errors set on an array itself. */
export function errorAt<T extends FieldValues>(
  errors: FieldErrors<T>,
  path: string,
): string | undefined {
  const error = get(errors, path) as { message?: string; root?: { message?: string } } | undefined;
  return error?.message ?? error?.root?.message;
}
