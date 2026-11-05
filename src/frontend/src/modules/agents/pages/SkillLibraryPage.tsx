import { Library, Trash2 } from "lucide-react";
import { useState } from "react";

import { isApiError } from "@/shared/api/errors";
import { formatDateTime } from "@/shared/lib/dates";
import {
  Button,
  Card,
  ConfirmDialog,
  EmptyState,
  ErrorState,
  FormError,
  Page,
  PageHeader,
  Spinner,
  toast,
} from "@/shared/ui";

import { useDeleteLibrarySkill, useLibrarySkills, type LibrarySkill } from "../api";

export function SkillLibraryPage() {
  const skills = useLibrarySkills();
  const remove = useDeleteLibrarySkill();
  const [toDelete, setToDelete] = useState<LibrarySkill | null>(null);
  const [error, setError] = useState<string | null>(null);

  function confirmDelete() {
    if (!toDelete) return;
    remove.mutate(toDelete.id, {
      onSuccess: () => {
        toast.success(`“${toDelete.name}” deleted`);
        setToDelete(null);
      },
      onError: (failure) => {
        setError(isApiError(failure) ? failure.message : "The skill could not be deleted.");
        setToDelete(null);
      },
    });
  }

  return (
    <Page>
      <PageHeader
        title="Skill library"
        description="Skills you saved from your projects. Import them in the agent editor of another project."
      />
      {error && <FormError errors={[error]} />}
      {skills.isPending ? (
        <Spinner label="Loading your skills..." />
      ) : skills.isError ? (
        <ErrorState
          title="We could not load your skills"
          traceId={isApiError(skills.error) ? (skills.error.traceId ?? undefined) : undefined}
          onRetry={() => void skills.refetch()}
        />
      ) : skills.data.length === 0 ? (
        <EmptyState
          icon={<Library />}
          title="No saved skills yet"
          description="In the agent editor, use “Save to library” on a skill to reuse it in later projects."
        />
      ) : (
        <ul className="flex flex-col gap-4">
          {skills.data.map((skill) => (
            <li key={skill.id}>
              <SkillCard skill={skill} onDelete={() => setToDelete(skill)} />
            </li>
          ))}
        </ul>
      )}
      <ConfirmDialog
        open={toDelete !== null}
        onOpenChange={(open) => !open && setToDelete(null)}
        title={`Delete “${toDelete?.name ?? "this skill"}”?`}
        description={
          <p>Projects that already imported this skill keep their own copy and its documents.</p>
        }
        confirmLabel="Delete skill"
        cancelLabel="Keep skill"
        pending={remove.isPending}
        onConfirm={confirmDelete}
      />
    </Page>
  );
}

function SkillCard({ skill, onDelete }: { skill: LibrarySkill; onDelete: () => void }) {
  return (
    <Card
      as="article"
      title={skill.name}
      meta={`Saved ${formatDateTime(skill.createdAt)} · ${skill.documents.length} documents · ${skill.skill.apiActions.length} actions`}
      action={
        <Button variant="ghost" size="icon" aria-label={`Delete ${skill.name}`} onClick={onDelete}>
          <Trash2 aria-hidden />
        </Button>
      }
    >
      <p className="text-body text-ink">Used for: {skill.whenToUse}</p>
      <details className="text-body text-ink-muted">
        <summary className="cursor-pointer text-label text-ink">Show details</summary>
        <div className="mt-2 flex flex-col gap-2">
          <p className="whitespace-pre-wrap">{skill.skill.instructions || "No instructions."}</p>
          {skill.documents.length > 0 && (
            <ul className="list-disc pl-5">
              {skill.documents.map((document) => (
                <li key={document.id}>{document.fileName}</li>
              ))}
            </ul>
          )}
          {skill.skill.apiActions.length > 0 && (
            <ul className="list-disc pl-5">
              {skill.skill.apiActions.map((action) => (
                <li key={action.key}>
                  {action.name} ({action.method})
                </li>
              ))}
            </ul>
          )}
        </div>
      </details>
    </Card>
  );
}
