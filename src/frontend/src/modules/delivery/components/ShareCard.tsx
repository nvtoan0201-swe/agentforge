import { Copy, Link as LinkIcon } from "lucide-react";
import { toast } from "sonner";
import type { Deployment } from "../api";

import { SettingsForm } from "./SettingsForm";

async function copy(value: string) {
  try {
    await navigator.clipboard.writeText(value);
    toast.success("Copied to clipboard.");
  } catch {
    toast.error("Copy failed. Select the text and copy it manually.");
  }
}

export function ShareCard({ deployment }: { deployment: Deployment }) {
  return (
    <section className="card pad" style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      <h2 className="st-t">Put it on your website</h2>
      <div className="codex">
        <button
          className="cpy"
          aria-label="Copy widget code"
          onClick={() => void copy(deployment.widgetSnippet)}
        >
          <Copy size={14} />
          Copy
        </button>
        <code>
          {deployment.widgetSnippet
            .replace(" data-agent=", "\n        data-agent=")
            .split(/("[^"]*"|<script|><\/script>)/)
            .map((part, index) => (
              <span
                key={index}
                className={part.startsWith('"') ? "s" : part.includes("script") ? "k" : undefined}
              >
                {part}
              </span>
            ))}
        </code>
      </div>
      <div className="fldx">
        <span className="lbl">Or share this link</span>
        <div className="inpx">
          <LinkIcon size={16} />
          <a href={deployment.chatUrl}>{deployment.chatUrl}</a>
          <button
            className="btn btn-sec"
            style={{ marginLeft: "auto", height: 32 }}
            aria-label="Copy chat link"
            onClick={() => void copy(deployment.chatUrl)}
          >
            Copy
          </button>
        </div>
      </div>
      <SettingsForm deployment={deployment} />
    </section>
  );
}
