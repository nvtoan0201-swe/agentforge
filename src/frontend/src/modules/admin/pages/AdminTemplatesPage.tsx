import {
  Check,
  Clock,
  Layers,
  Mail,
  MessageSquare,
  Plus,
  Users,
  type LucideIcon,
} from "lucide-react";
import { useState } from "react";

import { errorStateFor, isApiError, NETWORK_ERROR_MESSAGE } from "@/shared/api/errors";
import { formatShortDate } from "@/shared/lib/dates";
import { cn } from "@/shared/lib/utils";
import {
  EmptyState,
  ErrorState,
  FactPill,
  FormError,
  ScreenHeader,
  Spinner,
  Tip,
  toast,
} from "@/shared/ui";

import { TemplateForm } from "../components/TemplateForm";
import { useAdminTemplates, useUpdateTemplate, type AgentTemplate } from "../templatesApi";
import "./admin-templates.css";

type TemplateLook = { icon: LucideIcon; bg: string; fg: string };

const ACTIVE_LOOKS: readonly TemplateLook[] = [
  { icon: MessageSquare, bg: "#fff1e8", fg: "#c2410c" },
  { icon: Users, bg: "#e6f4f2", fg: "#0f766e" },
  { icon: Clock, bg: "#eef2ff", fg: "#4338ca" },
];

const INACTIVE_LOOK: TemplateLook = { icon: Mail, bg: "#f5f5f4", fg: "#57534e" };

function lookFor(template: AgentTemplate, index: number): TemplateLook {
  if (!template.isActive) return INACTIVE_LOOK;
  return ACTIVE_LOOKS[index % ACTIVE_LOOKS.length] ?? INACTIVE_LOOK;
}

function footerLabel(template: AgentTemplate): string {
  if (!template.isActive) return "Off";
  return `Updated ${formatShortDate(template.updatedAt)}`;
}

type EditorState =
  { mode: "closed" } | { mode: "create" } | { mode: "edit"; template: AgentTemplate };

export function AdminTemplatesPage() {
  const templatesQuery = useAdminTemplates();
  const updateMutation = useUpdateTemplate();
  const [editor, setEditor] = useState<EditorState>({ mode: "closed" });
  const [toggleError, setToggleError] = useState<string | null>(null);
  const [togglingId, setTogglingId] = useState<string | null>(null);

  const templates = templatesQuery.data ?? [];
  const activeCount = templates.filter((item) => item.isActive).length;

  function toggleActive(template: AgentTemplate) {
    setToggleError(null);
    setTogglingId(template.id);
    const nextActive = !template.isActive;
    updateMutation.mutate(
      { templateId: template.id, body: { isActive: nextActive } },
      {
        onSuccess: (updated) => {
          setTogglingId(null);
          toast.success(
            updated.isActive
              ? `Template “${updated.name}” activated.`
              : `Template “${updated.name}” deactivated.`,
          );
        },
        onError: (error) => {
          setTogglingId(null);
          setToggleError(isApiError(error) ? error.message : NETWORK_ERROR_MESSAGE);
        },
      },
    );
  }

  return (
    <main className="pc pg-admintemplates">
      <ScreenHeader
        title="Agent templates"
        facts={
          templatesQuery.data ? (
            <>
              <FactPill icon={Layers}>
                {templates.length} {templates.length === 1 ? "template" : "templates"}
              </FactPill>
              <FactPill icon={Check}>{activeCount} on</FactPill>
            </>
          ) : undefined
        }
        tip={
          <Tip mood="building">
            Templates help builders <b>start faster</b>.
          </Tip>
        }
        actions={
          <button
            type="button"
            className="btn btn-primary"
            onClick={() => setEditor({ mode: "create" })}
          >
            <Plus aria-hidden width={15} height={15} />
            New template
          </button>
        }
      />

      {toggleError && <FormError errors={[toggleError]} />}

      {editor.mode !== "closed" && (
        <TemplateForm
          template={editor.mode === "edit" ? editor.template : null}
          onCancel={() => setEditor({ mode: "closed" })}
          onSaved={() => setEditor({ mode: "closed" })}
        />
      )}

      {templatesQuery.isPending ? (
        <Spinner label="Loading templates..." />
      ) : templatesQuery.isError ? (
        <ErrorState
          {...errorStateFor("We could not load templates", templatesQuery.error)}
          onRetry={() => void templatesQuery.refetch()}
        />
      ) : templates.length === 0 ? (
        <EmptyState
          mascot="building"
          title="No templates yet"
          description="Create a starting template so builders can set up agents faster."
          action={
            <button
              type="button"
              className="btn btn-primary"
              onClick={() => setEditor({ mode: "create" })}
            >
              <Plus aria-hidden width={15} height={15} />
              New template
            </button>
          }
        />
      ) : (
        <div className="tplg">
          {templates.map((template, index) => {
            const look = lookFor(template, index);
            return (
              <article
                key={template.id}
                aria-label={template.name}
                className={cn("tpl rise", `d${(index % 4) + 1}`)}
              >
                <div
                  style={{
                    display: "flex",
                    justifyContent: "space-between",
                    alignItems: "center",
                  }}
                >
                  <span className="skic2" style={{ background: look.bg, color: look.fg }}>
                    <look.icon aria-hidden width={22} height={22} />
                  </span>
                  <button
                    type="button"
                    role="switch"
                    aria-checked={template.isActive}
                    aria-label={
                      template.isActive
                        ? `Deactivate ${template.name}`
                        : `Reactivate ${template.name}`
                    }
                    disabled={togglingId === template.id}
                    className={cn("swx", template.isActive && "on")}
                    onClick={() => toggleActive(template)}
                  />
                </div>
                <b>{template.name}</b>
                <span>{template.description || "No description"}</span>
                <div className="tpf">
                  <span>{footerLabel(template)}</span>
                  <button
                    type="button"
                    className="btn btn-sec"
                    style={{ height: 32, fontSize: 13 }}
                    onClick={() => setEditor({ mode: "edit", template })}
                  >
                    Edit
                  </button>
                </div>
              </article>
            );
          })}
        </div>
      )}
    </main>
  );
}
