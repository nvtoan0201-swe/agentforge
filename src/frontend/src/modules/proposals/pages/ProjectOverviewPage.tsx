import { useState } from "react";
import { Link, useParams } from "react-router";

import { useAuth } from "@/shared/auth/AuthProvider";
import { formatCents } from "@/shared/lib/money";
import {
  Button,
  ConfirmDialog,
  Detail,
  DetailSection,
  ErrorState,
  MoneyText,
  Page,
  PageHeader,
  Spinner,
  StatusBadge,
  TabLinks,
  tabLinkClass,
} from "@/shared/ui";

import { useCancelProject, useProject } from "../api";

export function ProjectOverviewPage() {
  const { id = "" } = useParams();
  const { user } = useAuth();
  const query = useProject(id);
  const cancel = useCancelProject(id);
  const [confirmOpen, setConfirmOpen] = useState(false);
  async function confirm() {
    try {
      await cancel.mutateAsync();
      setConfirmOpen(false);
    } catch {
      setConfirmOpen(false);
    }
  }
  if (query.isPending)
    return (
      <Page>
        <Spinner label="Loading project..." />
      </Page>
    );
  if (!query.data)
    return (
      <Page>
        <ErrorState
          title="Project unavailable"
          description={query.error?.message}
          onRetry={() => void query.refetch()}
        />
      </Page>
    );
  const project = query.data;
  const canCancel =
    user?.id === project.client.id &&
    project.status === "IN_PROGRESS" &&
    project.latestVersionNo === 0;
  return (
    <Page>
      <PageHeader
        title={project.title}
        description="Project overview"
        actions={
          canCancel && (
            <Button
              variant="danger"
              onClick={() => {
                cancel.reset();
                setConfirmOpen(true);
              }}
            >
              Cancel project
            </Button>
          )
        }
      />
      <TabLinks label="Project sections">
        <Link className={tabLinkClass} to={`/projects/${id}`} aria-current="page">
          Overview
        </Link>
        {["agent", "documents", "chat", "delivery", "report"].map((section) => (
          <Link className={tabLinkClass} key={section} to={`/projects/${id}/${section}`}>
            {section.charAt(0).toUpperCase() + section.slice(1)}
          </Link>
        ))}
      </TabLinks>
      {cancel.error && <p role="alert">{cancel.error.message}</p>}
      <Detail
        facts={[
          { label: "Status", value: <StatusBadge status={project.status} /> },
          { label: "Price", value: <MoneyText cents={project.priceCents} /> },
          { label: "Latest version", value: project.latestVersionNo },
          { label: "Revisions left", value: project.revisionsLeft },
        ]}
      >
        <DetailSection title="People">
          <p>Client: {project.client.displayName}</p>
          <p>Builder: {project.builder.displayName}</p>
        </DetailSection>
        <DetailSection title="Progress">
          <p>{project.revisionCount} of 2 revision requests used.</p>
          {project.hasOpenReport && (
            <p>A report is open. The project is awaiting an administrator's decision.</p>
          )}
          <Link to={`/requests/${project.requestId}`}>View the original request</Link>
        </DetailSection>
      </Detail>
      <ConfirmDialog
        open={confirmOpen}
        onOpenChange={setConfirmOpen}
        title="Cancel this project?"
        description={`${formatCents(project.priceCents)} will be refunded to your wallet. This cannot be undone.`}
        confirmLabel="Cancel and refund"
        cancelLabel="Keep project"
        tone="danger"
        pending={cancel.isPending}
        onConfirm={() => void confirm()}
      />
    </Page>
  );
}
