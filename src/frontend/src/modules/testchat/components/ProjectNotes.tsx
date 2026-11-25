import { zodResolver } from "@hookform/resolvers/zod";
import { useState } from "react";
import { useForm, useWatch } from "react-hook-form";

import { isApiError, NETWORK_ERROR_MESSAGE, traceIdOf } from "@/shared/api/errors";
import { formatDateTime } from "@/shared/lib/dates";
import { applyServerErrors } from "@/shared/lib/forms";
import { Badge, ErrorState, Pagination, Spinner, toast } from "@/shared/ui";

import { NOTES_PAGE_SIZE, useAddProjectNote, useProjectNotes } from "../api";
import { NOTE_MAX_LENGTH, projectNoteSchema, type ProjectNoteFormValues } from "../schemas";

export interface ProjectNotesProps {
  projectId: string;
  canWrite: boolean;
  page: number;
  onPageChange: (page: number) => void;
}

const ROLE_LABELS = {
  CLIENT: "Client",
  BUILDER: "Builder",
  ADMIN: "Admin",
} as const;

export function ProjectNotes({ projectId, canWrite, page, onPageChange }: ProjectNotesProps) {
  const notesQuery = useProjectNotes(projectId, page);
  const addNote = useAddProjectNote(projectId);
  const [submitError, setSubmitError] = useState<string | null>(null);

  const form = useForm<ProjectNoteFormValues>({
    resolver: zodResolver(projectNoteSchema),
    defaultValues: { content: "" },
  });

  const draftContent = useWatch({ control: form.control, name: "content" }) ?? "";

  async function onSubmit(values: ProjectNoteFormValues) {
    setSubmitError(null);
    try {
      await addNote.mutateAsync(values.content);
      form.reset({ content: "" });
      toast.success("Note added.");
    } catch (error) {
      if (!applyServerErrors(form, error)) {
        setSubmitError(isApiError(error) ? error.message : NETWORK_ERROR_MESSAGE);
      }
    }
  }

  const notes = notesQuery.data?.data ?? [];
  const meta = notesQuery.data?.meta;

  return (
    <section className="card pad tc-side-card" aria-label="Project notes">
      <div className="tc-notes-head">
        <h2 className="st-t">Project notes</h2>
        {!canWrite ? (
          <Badge kind="neu">Read-only</Badge>
        ) : meta ? (
          <span className="tc-muted">{meta.totalItems} total</span>
        ) : null}
      </div>

      {notesQuery.isPending ? (
        <Spinner label="Loading project notes..." />
      ) : notesQuery.isError ? (
        <ErrorState
          title="We could not load project notes"
          description={
            isApiError(notesQuery.error) ? notesQuery.error.message : NETWORK_ERROR_MESSAGE
          }
          traceId={traceIdOf(notesQuery.error)}
          onRetry={() => void notesQuery.refetch()}
        />
      ) : notes.length === 0 ? (
        <p className="tc-muted">No project notes yet.</p>
      ) : (
        <ol className="tc-notes-list" aria-label="Note history">
          {notes.map((note) => (
            <li key={note.id} className="tc-note-item">
              <div className="tc-note-meta">
                <span>
                  <span className="tc-note-author">{note.author.displayName}</span> ·{" "}
                  {ROLE_LABELS[note.author.role]}
                </span>
                <span>{formatDateTime(note.createdAt)}</span>
              </div>
              <p className="tc-note-body">{note.content}</p>
            </li>
          ))}
        </ol>
      )}

      {meta && meta.totalPages > 1 && (
        <Pagination
          page={meta.page}
          pageSize={meta.pageSize || NOTES_PAGE_SIZE}
          total={meta.totalItems}
          onChange={onPageChange}
        />
      )}

      {canWrite ? (
        <form
          aria-label="Add project note"
          className="tc-note-form"
          onSubmit={(e) => void form.handleSubmit(onSubmit)(e)}
        >
          <textarea
            aria-label="Project note"
            className="tax tc-tax-field"
            rows={3}
            placeholder="Write a note…"
            disabled={addNote.isPending}
            {...form.register("content", {
              onChange: () => {
                if (submitError) setSubmitError(null);
              },
            })}
          />
          {form.formState.errors.content?.message && (
            <p role="alert" className="err" style={{ margin: 0 }}>
              {form.formState.errors.content.message}
            </p>
          )}
          {submitError && (
            <p role="alert" className="tc-alert">
              {submitError}
            </p>
          )}
          <div className="tc-note-foot">
            <span className="tc-muted num">
              {draftContent.length} / {NOTE_MAX_LENGTH}
            </span>
            <button type="submit" className="btn btn-sec" disabled={addNote.isPending}>
              {addNote.isPending ? "Saving…" : "Add note"}
            </button>
          </div>
        </form>
      ) : (
        <p className="tc-muted">Read-only · Administrators can view project notes.</p>
      )}
    </section>
  );
}
