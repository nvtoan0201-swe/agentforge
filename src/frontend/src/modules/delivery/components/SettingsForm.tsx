import { ChevronDown } from "lucide-react";
import { useState } from "react";
import { isApiError } from "@/shared/api/errors";
import { ConfirmDialog } from "@/shared/ui";
import { type Deployment, useUpdateDeployment, useRotateKey } from "../api";
import { settingsSchema } from "../schemas";

export function SettingsForm({ deployment }: { deployment: Deployment }) {
  const save = useUpdateDeployment(deployment.projectId);
  const rotate = useRotateKey(deployment.projectId);
  const [confirm, setConfirm] = useState(false);
  const [issues, setIssues] = useState<Record<string, string>>({});
  const [saved, setSaved] = useState(false);
  return (
    <details className="deployment-settings">
      <summary>
        Deployment settings <ChevronDown size={16} aria-hidden />
      </summary>
      <form
        className="fldx"
        onChange={() => setSaved(false)}
        onSubmit={(event) => {
          event.preventDefault();
          setSaved(false);
          setIssues({});
          const fields = new FormData(event.currentTarget);
          const result = settingsSchema.safeParse({
            welcomeMessage: String(fields.get("welcomeMessage")),
            dailyMessageLimit: Number(fields.get("dailyMessageLimit")),
            allowedOrigins: String(fields.get("allowedOrigins")).split(/\s+/).filter(Boolean),
          });
          if (!result.success) {
            setIssues(
              Object.fromEntries(result.error.issues.map((i) => [String(i.path[0]), i.message])),
            );
            return;
          }
          save.mutate(result.data, {
            onSuccess: () => setSaved(true),
            onError: (error) => {
              if (isApiError(error))
                setIssues(
                  Object.fromEntries(
                    error.details.map((d) => [d.field.replace(/[.[].*$/, ""), d.issue]),
                  ),
                );
            },
          });
        }}
      >
        <label>
          Welcome message
          <textarea name="welcomeMessage" defaultValue={deployment.welcomeMessage} />
        </label>
        {issues.welcomeMessage && <small role="alert">{issues.welcomeMessage}</small>}
        <label>
          Daily answer limit
          <input
            type="number"
            name="dailyMessageLimit"
            defaultValue={deployment.dailyMessageLimit}
          />
        </label>
        {issues.dailyMessageLimit && <small role="alert">{issues.dailyMessageLimit}</small>}
        <label>
          Allowed website origins (one per line)
          <textarea name="allowedOrigins" defaultValue={deployment.allowedOrigins.join("\n")} />
        </label>
        {issues.allowedOrigins && <small role="alert">{issues.allowedOrigins}</small>}
        {save.error && <p role="alert">{save.error.message}</p>}
        {saved && <p role="status">Settings saved.</p>}
        <button className="btn btn-sec" disabled={save.isPending}>
          Save settings
        </button>
      </form>
      <button className="btn btn-sec" onClick={() => setConfirm(true)}>
        Rotate share key
      </button>
      {rotate.error && <p role="alert">{rotate.error.message}</p>}
      <ConfirmDialog
        open={confirm}
        onOpenChange={setConfirm}
        title="Replace the share key?"
        description="The old chat link and embedded widget will stop working. Update your website with the new code."
        confirmLabel="Replace key"
        pending={rotate.isPending}
        onConfirm={() => rotate.mutate(undefined, { onSettled: () => setConfirm(false) })}
      />
    </details>
  );
}
