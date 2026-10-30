import { FileText, Upload, X } from "lucide-react";
import * as React from "react";
import { cn } from "@/shared/lib/utils";
import { Button } from "./button";
import { StatusBadge } from "./status-badge";

export interface FileDropItem {
  name: string;
  /** Bytes */
  size: number;
  status?: "PROCESSING" | "READY" | "FAILED";
  /** Page count, or why it failed and what to do. */
  note?: string;
}

export interface FileDropProps {
  label: string;
  id?: string;
  accept?: string;
  /** Allowed types and size, e.g. "PDF, DOCX or TXT, up to 10 MB each". */
  hint?: string;
  error?: string;
  multiple?: boolean;
  files?: FileDropItem[];
  onFiles: (files: File[]) => void;
  onRemove?: (file: FileDropItem) => void;
  className?: string;
}

function formatSize(bytes: number) {
  return bytes >= 1048576
    ? `${(bytes / 1048576).toFixed(1)} MB`
    : `${Math.max(1, Math.round(bytes / 1024))} KB`;
}

export function FileDrop({
  label,
  id,
  accept,
  hint = "PDF, DOCX or TXT, up to 10 MB each",
  error,
  multiple = true,
  files = [],
  onFiles,
  onRemove,
  className,
}: FileDropProps) {
  const auto = React.useId();
  const inputId = id ?? auto;
  const [over, setOver] = React.useState(false);

  return (
    <div className={cn("flex flex-col gap-1.5", className)}>
      <span id={`${inputId}-label`} className="text-label text-ink">
        {label}
      </span>
      <label
        htmlFor={inputId}
        onDragOver={(e) => {
          e.preventDefault();
          setOver(true);
        }}
        onDragLeave={() => setOver(false)}
        onDrop={(e) => {
          e.preventDefault();
          setOver(false);
          onFiles(Array.from(e.dataTransfer.files));
        }}
        className={cn(
          "flex cursor-pointer flex-col items-center gap-1 rounded-lg border-[1.5px] border-dashed border-line-control bg-surface-raised p-6 text-center transition-colors duration-150",
          "hover:border-forge hover:bg-forge-tint focus-within:outline focus-within:outline-2 focus-within:outline-offset-2 focus-within:outline-focus-ring",
          over && "border-forge bg-forge-tint",
          error && "border-danger",
        )}
      >
        <Upload className="mb-1 size-5 text-forge-ink" aria-hidden />
        <span className="text-body text-ink">
          <strong className="font-semibold text-forge-ink">Choose files</strong> or drag them here
        </span>
        <span className="text-body-sm text-ink-muted">{hint}</span>
        <input
          id={inputId}
          type="file"
          multiple={multiple}
          accept={accept}
          aria-labelledby={`${inputId}-label`}
          className="sr-only"
          onChange={(e) => {
            onFiles(Array.from(e.target.files ?? []));
            e.target.value = "";
          }}
        />
      </label>
      {error && <span className="text-body-sm text-danger">{error}</span>}
      {files.length > 0 && (
        <ul className="divide-y divide-line rounded-lg border border-line bg-surface-raised">
          {files.map((f) => (
            <li key={f.name} className="flex items-center gap-3 px-3 py-2">
              <FileText className="size-4 shrink-0 text-ink-muted" aria-hidden />
              <span className="flex min-w-0 flex-1 flex-col text-sm [overflow-wrap:anywhere]">
                {f.name}
                <span className="text-xs text-ink-muted">
                  {formatSize(f.size)}
                  {f.note ? ` · ${f.note}` : ""}
                </span>
              </span>
              {f.status && <StatusBadge status={f.status} />}
              {onRemove && (
                <Button
                  variant="ghost"
                  size="icon"
                  aria-label={`Remove ${f.name}`}
                  onClick={() => onRemove(f)}
                >
                  <X aria-hidden />
                </Button>
              )}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
