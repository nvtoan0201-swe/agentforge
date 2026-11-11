import { FileText, Trash2, Upload } from "lucide-react";
import { useRef, useState } from "react";
import { Link, useParams } from "react-router";

import { isApiError, traceIdOf } from "@/shared/api/errors";
import { useAuth } from "@/shared/auth/AuthProvider";
import { cn } from "@/shared/lib/utils";
import {
  Badge,
  ConfirmDialog,
  EmptyState,
  ErrorState,
  FactPill,
  FoxStack,
  ScreenHeader,
  ScreenTabs,
  Spinner,
  Tip,
  toast,
} from "@/shared/ui";

import {
  useDeleteDocument,
  useProjectDocuments,
  useUploadDocument,
  type ProjectDocument,
} from "../api";
import { DOCUMENT_EXTENSIONS, documentProblem } from "../schemas";
import "./documents.css";

const MAX_FILES = 20;

function formatSize(bytes: number): string {
  return bytes >= 1048576
    ? `${(bytes / 1048576).toFixed(1)} MB`
    : `${Math.max(1, Math.round(bytes / 1024))} KB`;
}

const KIND: Record<ProjectDocument["contentType"], { label: string; color: string }> = {
  "application/pdf": { label: "PDF", color: "#c2410c" },
  "application/vnd.openxmlformats-officedocument.wordprocessingml.document": {
    label: "DOC",
    color: "#1d4ed8",
  },
  "text/plain": { label: "TXT", color: "#57534e" },
  "text/markdown": { label: "MD", color: "#0f766e" },
};

export function ProjectDocumentsPage() {
  const { id: projectId = "" } = useParams<{ id: string }>();
  const { user } = useAuth();
  const documents = useProjectDocuments(projectId);
  const upload = useUploadDocument(projectId);
  const remove = useDeleteDocument(projectId);
  const [problems, setProblems] = useState<string[]>([]);
  const [toDelete, setToDelete] = useState<ProjectDocument | null>(null);
  const [over, setOver] = useState(false);
  const input = useRef<HTMLInputElement>(null);

  async function uploadFiles(files: File[]) {
    const rejected = files.map(documentProblem).filter((p): p is string => p !== null);
    const accepted = files.filter((file) => documentProblem(file) === null);
    const failures: string[] = [];
    for (const file of accepted) {
      try {
        await upload.mutateAsync(file);
      } catch (error) {
        failures.push(`${file.name}: ${isApiError(error) ? error.message : "upload failed."}`);
      }
    }
    setProblems([...rejected, ...failures]);
    const uploaded = accepted.length - failures.length;
    if (uploaded > 0) {
      toast.success(uploaded === 1 ? "Document uploaded" : `${uploaded} documents uploaded`);
    }
  }

  function canDelete(document: ProjectDocument): boolean {
    return user?.role === "BUILDER" || document.uploadedBy.id === user?.id;
  }

  function confirmDelete() {
    if (!toDelete) return;
    remove.mutate(toDelete.id, {
      onSuccess: () => {
        toast.success(`${toDelete.fileName} removed`);
        setToDelete(null);
      },
      onError: (error) => {
        setProblems([isApiError(error) ? error.message : "The document could not be removed."]);
        setToDelete(null);
      },
    });
  }

  const list = documents.data ?? [];
  const ready = list.filter((d) => d.status === "READY").length;
  const reading = list.find((d) => d.status === "PROCESSING");
  const failed = list.some((d) => d.status === "FAILED");

  return (
    <main className="pc pg-documents">
      <ScreenHeader
        above={
          <nav aria-label="Breadcrumb" className="crumb2">
            <Link to="/projects">Projects</Link>
            <span aria-hidden>/</span>
            <Link to={`/projects/${projectId}`}>Project</Link>
            <span aria-hidden>/</span>
            <b aria-current="page">Documents</b>
          </nav>
        }
        title="Documents"
        facts={
          <>
            <FactPill icon={FileText}>
              {list.length} of {MAX_FILES} files
            </FactPill>
            <FactPill>{ready} ready</FactPill>
          </>
        }
        tip={
          reading ? (
            <Tip mood="building">
              Reading <b>{reading.fileName}</b>… almost there.
            </Tip>
          ) : list.length === 0 && !documents.isPending ? (
            <Tip mood="idle">
              Add the files your customers ask about: <b>menu, prices, FAQ</b>.
            </Tip>
          ) : undefined
        }
      />

      <ScreenTabs
        label="Project sections"
        tabs={[
          { label: "Overview", to: `/projects/${projectId}`, active: false },
          { label: "Agent", to: `/projects/${projectId}/agent`, active: false },
          { label: "Documents", to: `/projects/${projectId}/documents`, active: true },
          { label: "Test chat", to: `/projects/${projectId}/chat`, active: false },
          { label: "Delivery", to: `/projects/${projectId}/delivery`, active: false },
        ]}
      />

      <div
        className={cn("drop2 rise", over && "over")}
        onClick={() => input.current?.click()}
        onDragOver={(e) => {
          e.preventDefault();
          setOver(true);
        }}
        onDragLeave={() => setOver(false)}
        onDrop={(e) => {
          e.preventDefault();
          setOver(false);
          void uploadFiles(Array.from(e.dataTransfer.files));
        }}
      >
        <FoxStack mood={upload.isPending ? "building" : "idle"} fh={70} />
        <div style={{ display: "flex", flexDirection: "column", gap: 4 }}>
          <b>{upload.isPending ? "Uploading…" : "Drop files here"}</b>
          <span style={{ fontSize: 14, color: "#716a64" }}>
            PDF, DOCX, TXT or MD · up to 10 MB each, {MAX_FILES} per project
          </span>
        </div>
        <button
          type="button"
          className="btn btn-sec"
          style={{ marginLeft: 12 }}
          onClick={(e) => {
            e.stopPropagation();
            input.current?.click();
          }}
        >
          <Upload aria-hidden width={15} height={15} />
          Choose files
        </button>
        <input
          ref={input}
          type="file"
          multiple
          className="sr-only"
          aria-label="Upload documents"
          accept={DOCUMENT_EXTENSIONS.join(",")}
          onClick={(e) => e.stopPropagation()}
          onChange={(e) => {
            const files = Array.from(e.target.files ?? []);
            e.target.value = "";
            void uploadFiles(files);
          }}
        />
      </div>

      {upload.isPending && <Spinner label="Uploading..." />}
      {problems.length > 0 && (
        <div className="doc-problems" role="alert">
          <b>Some files were not added</b>
          <ul>
            {problems.map((p) => (
              <li key={p}>{p}</li>
            ))}
          </ul>
        </div>
      )}

      {documents.isPending ? (
        <Spinner label="Loading documents..." />
      ) : documents.isError ? (
        <ErrorState
          title="We could not load the documents"
          traceId={traceIdOf(documents.error)}
          onRetry={() => void documents.refetch()}
        />
      ) : list.length === 0 ? (
        <EmptyState mascot="sleeping" title="No documents yet. Upload the first one above." />
      ) : (
        <ul className="card doc-list" style={{ overflow: "hidden" }} aria-label="Project documents">
          {list.map((d, i) => {
            const kind = KIND[d.contentType];
            return (
              <li key={d.id} className={cn("li rise", `d${Math.min(i + 1, 4)}`)}>
                <span className="fic" style={{ background: kind.color }}>
                  {kind.label}
                </span>
                <div className="t">
                  <b>{d.fileName}</b>
                  <span>
                    {d.status === "PROCESSING"
                      ? "Reading…"
                      : d.status === "FAILED"
                        ? "This file could not be read. Remove it and upload a readable copy."
                        : `${formatSize(d.sizeBytes)} · added by ${d.uploadedBy.displayName}`}
                  </span>
                  {d.status === "PROCESSING" && (
                    <div className="prog" style={{ marginTop: 6, width: 260 }}>
                      <i style={{ width: "55%" }} />
                    </div>
                  )}
                </div>
                {d.status === "READY" ? (
                  <Badge kind="ok">Ready</Badge>
                ) : d.status === "PROCESSING" ? (
                  <Badge kind="hold">Reading</Badge>
                ) : (
                  <Badge kind="bad">Failed</Badge>
                )}
                {canDelete(d) && (
                  <button
                    type="button"
                    className="icon-btn"
                    aria-label={`Remove ${d.fileName}`}
                    onClick={() => setToDelete(d)}
                  >
                    <Trash2 aria-hidden width={16} height={16} />
                  </button>
                )}
              </li>
            );
          })}
        </ul>
      )}
      {failed && (
        <p style={{ fontSize: 13, color: "var(--muted)", margin: 0 }}>
          A failed document could not be read. Remove it and upload a readable copy.
        </p>
      )}

      <ConfirmDialog
        open={toDelete !== null}
        onOpenChange={(open) => !open && setToDelete(null)}
        title={`Remove ${toDelete?.fileName ?? "this document"}?`}
        description={
          <p>
            The agent draft stops using it. Versions that were already submitted keep their copy.
          </p>
        }
        confirmLabel="Remove document"
        cancelLabel="Keep document"
        pending={remove.isPending}
        onConfirm={confirmDelete}
      />
    </main>
  );
}
