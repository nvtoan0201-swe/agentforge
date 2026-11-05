import { Trash2 } from "lucide-react";
import { useState } from "react";
import { Link, useParams } from "react-router";

import { isApiError } from "@/shared/api/errors";
import { useAuth } from "@/shared/auth/AuthProvider";
import { formatDateTime } from "@/shared/lib/dates";
import {
  Button,
  ConfirmDialog,
  ErrorState,
  FileDrop,
  FormError,
  Page,
  PageHeader,
  Spinner,
  StatusBadge,
  Table,
  toast,
} from "@/shared/ui";

import {
  useDeleteDocument,
  useProjectDocuments,
  useUploadDocument,
  type ProjectDocument,
} from "../api";
import { DOCUMENT_EXTENSIONS, documentProblem } from "../schemas";

function formatSize(bytes: number): string {
  return bytes >= 1048576
    ? `${(bytes / 1048576).toFixed(1)} MB`
    : `${Math.max(1, Math.round(bytes / 1024))} KB`;
}

export function ProjectDocumentsPage() {
  const { id: projectId = "" } = useParams<{ id: string }>();
  const { user } = useAuth();
  const documents = useProjectDocuments(projectId);
  const upload = useUploadDocument(projectId);
  const remove = useDeleteDocument(projectId);
  const [problems, setProblems] = useState<string[]>([]);
  const [toDelete, setToDelete] = useState<ProjectDocument | null>(null);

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

  return (
    <Page>
      <PageHeader
        title="Project documents"
        description="Upload the documents the agent should answer from. Each one is ready to search once its status is Ready."
        breadcrumb={[
          <Link key="projects" to="/projects">
            Projects
          </Link>,
          <Link key="project" to={`/projects/${projectId}`}>
            Project
          </Link>,
          "Documents",
        ]}
        actions={
          <Button asChild variant="secondary">
            <Link to={`/projects/${projectId}/agent`}>
              {user?.role === "BUILDER" ? "Agent editor" : "Agent versions"}
            </Link>
          </Button>
        }
      />
      <FileDrop
        label="Upload documents"
        accept={DOCUMENT_EXTENSIONS.join(",")}
        hint="PDF, DOCX, TXT or MD, up to 10 MB each and 20 per project"
        onFiles={(files) => void uploadFiles(files)}
      />
      {upload.isPending && <Spinner label="Uploading..." />}
      {problems.length > 0 && <FormError title="Some files were not added" errors={problems} />}

      {documents.isPending ? (
        <Spinner label="Loading documents..." />
      ) : documents.isError ? (
        <ErrorState
          title="We could not load the documents"
          traceId={isApiError(documents.error) ? (documents.error.traceId ?? undefined) : undefined}
          onRetry={() => void documents.refetch()}
        />
      ) : (
        <Table
          caption="Project documents"
          rows={documents.data}
          rowKey={(document) => document.id}
          empty="No documents yet. Upload the first one above."
          columns={[
            { key: "fileName", header: "File", render: (d) => d.fileName },
            { key: "status", header: "Status", render: (d) => <StatusBadge status={d.status} /> },
            { key: "size", header: "Size", align: "end", render: (d) => formatSize(d.sizeBytes) },
            { key: "uploadedBy", header: "Uploaded by", render: (d) => d.uploadedBy.displayName },
            { key: "createdAt", header: "Uploaded", render: (d) => formatDateTime(d.createdAt) },
            {
              key: "actions",
              header: <span className="sr-only">Actions</span>,
              align: "end",
              render: (d) =>
                canDelete(d) ? (
                  <Button
                    variant="ghost"
                    size="icon"
                    aria-label={`Remove ${d.fileName}`}
                    onClick={() => setToDelete(d)}
                  >
                    <Trash2 aria-hidden />
                  </Button>
                ) : null,
            },
          ]}
        />
      )}
      {documents.data?.some((d) => d.status === "FAILED") && (
        <p className="text-body-sm text-ink-muted">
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
    </Page>
  );
}
