import {
  CalendarClock,
  Clock,
  FileText,
  LayoutGrid,
  Puzzle,
  ShoppingBag,
  Trash2,
  Truck,
  Zap,
  type LucideIcon,
} from "lucide-react";
import { useState } from "react";

import { isApiError, traceIdOf } from "@/shared/api/errors";
import { formatShortDate } from "@/shared/lib/dates";
import { cn } from "@/shared/lib/utils";
import {
  ConfirmDialog,
  EmptyState,
  ErrorState,
  FactPill,
  FormError,
  FoxStack,
  ScreenHeader,
  Spinner,
  Tip,
  toast,
} from "@/shared/ui";

import { useDeleteLibrarySkill, useLibrarySkills, type LibrarySkill } from "../api";
import "./skill-library.css";

type Look = { icon: LucideIcon; bg: string; fg: string };
const FALLBACK: Look = { icon: Puzzle, bg: "#fef9c3", fg: "#a16207" };
const LOOKS: Look[] = [
  { icon: Clock, bg: "#fff1e8", fg: "#c2410c" },
  { icon: ShoppingBag, bg: "#e6f4f2", fg: "#0f766e" },
  { icon: Truck, bg: "#eef2ff", fg: "#4338ca" },
  { icon: CalendarClock, bg: "#fdf2f8", fg: "#be185d" },
  { icon: Zap, bg: "#ecfdf3", fg: "#15803d" },
  { icon: Puzzle, bg: "#fef9c3", fg: "#a16207" },
];

function lookFor(skill: LibrarySkill) {
  let h = 0;
  for (const ch of skill.name) h = (h * 31 + ch.charCodeAt(0)) >>> 0;
  return LOOKS[h % LOOKS.length] ?? FALLBACK;
}

function summary(skill: LibrarySkill): string {
  const parts: string[] = [];
  const docs = skill.documents.length;
  const actions = skill.skill.apiActions.length;
  if (docs) parts.push(`${docs} ${docs === 1 ? "doc" : "docs"}`);
  if (actions) parts.push(`${actions} ${actions === 1 ? "action" : "actions"}`);
  return parts.length ? parts.join(" · ") : "Instructions only";
}

export function SkillLibraryPage() {
  const skills = useLibrarySkills();
  const remove = useDeleteLibrarySkill();
  const [toDelete, setToDelete] = useState<LibrarySkill | null>(null);
  const [error, setError] = useState<string | null>(null);
  const list = skills.data ?? [];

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
    <main className="pc pg-skilllibrary">
      <ScreenHeader
        title="Skill library"
        facts={
          <FactPill icon={LayoutGrid}>
            {list.length} {list.length === 1 ? "skill" : "skills"}
          </FactPill>
        }
        tip={
          list.length > 0 ? (
            <Tip mood="idle">
              Reuse a skill to <b>finish faster</b>.
            </Tip>
          ) : undefined
        }
      />
      {error && <FormError errors={[error]} />}
      {skills.isPending ? (
        <Spinner label="Loading your skills..." />
      ) : skills.isError ? (
        <ErrorState
          title="We could not load your skills"
          traceId={traceIdOf(skills.error)}
          onRetry={() => void skills.refetch()}
        />
      ) : list.length === 0 ? (
        <EmptyState
          mascot="thinking"
          title="No saved skills yet"
          description="In the agent editor, use “Save to library” on a skill to reuse it in later projects."
        />
      ) : (
        <ul className="skg" style={{ listStyle: "none", margin: 0, padding: 0 }}>
          {list.map((skill, i) => {
            const look = lookFor(skill);
            return (
              <li key={skill.id} className={cn("skc rise", `d${(i % 4) + 1}`)}>
                <span className="skic" style={{ background: look.bg, color: look.fg }}>
                  <look.icon aria-hidden width={20} height={20} />
                </span>
                <b>{skill.name}</b>
                <span className="skm">{summary(skill)}</span>
                <p className="skuse">Used for: {skill.whenToUse}</p>
                {skill.documents.length > 0 && (
                  <div className="sk-docs">
                    {skill.documents.map((d) => (
                      <span key={d.id} className="fact">
                        <FileText aria-hidden width={14} height={14} />
                        {d.fileName}
                      </span>
                    ))}
                  </div>
                )}
                <details>
                  <summary>Instructions</summary>
                  <p style={{ whiteSpace: "pre-wrap", margin: "6px 0 0" }}>
                    {skill.skill.instructions || "No instructions."}
                  </p>
                  {skill.skill.apiActions.length > 0 && (
                    <ul style={{ margin: "6px 0 0", paddingLeft: 18 }}>
                      {skill.skill.apiActions.map((action) => (
                        <li key={action.key}>
                          {action.name} ({action.method})
                        </li>
                      ))}
                    </ul>
                  )}
                </details>
                <div className="skf">
                  <span>Saved {formatShortDate(skill.createdAt)}</span>
                  <span>Import it in the agent editor</span>
                </div>
                <button
                  type="button"
                  className="icon-btn"
                  aria-label={`Delete ${skill.name}`}
                  onClick={() => setToDelete(skill)}
                >
                  <Trash2 aria-hidden width={15} height={15} />
                </button>
              </li>
            );
          })}
          <li className="skc add rise">
            <FoxStack mood="thinking" fh={64} />
            <b>Save a skill from any agent</b>
            <span className="skm">Open an agent, then “Save to library”.</span>
          </li>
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
    </main>
  );
}
