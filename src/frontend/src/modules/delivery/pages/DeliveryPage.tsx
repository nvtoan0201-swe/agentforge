import { Download, Globe, Pause, Play } from "lucide-react";
import { useParams } from "react-router";
import { useMutation } from "@tanstack/react-query";
import { isApiError } from "@/shared/api/errors";
import { useAuth } from "@/shared/auth/AuthProvider";
import { Badge, ErrorState, FactPill, Page, ScreenHeader, ScreenTabs, Spinner } from "@/shared/ui";
import { downloadPackage, useDeliveryProject, useDeployment, useUpdateDeployment } from "../api";
import { ConversationList } from "../components/ConversationList";
import { ReviewForm } from "../components/ReviewForm";
import { ShareCard } from "../components/ShareCard";
import { UsageCards } from "../components/UsageCards";
import "./delivery.css";

export function DeliveryPage() {
  const { id = "" } = useParams();
  const { user } = useAuth();
  const project = useDeliveryProject(id);
  const isClient = Boolean(user && project.data?.client.id === user.id);
  const deployment = useDeployment(id, isClient && project.data?.status === "APPROVED");
  const update = useUpdateDeployment(id);
  const download = useMutation({ mutationFn: () => downloadPackage(id) });
  const error = project.error ?? deployment.error;
  if (error)
    return (
      <ErrorState
        title={
          isApiError(error) && error.code === "NOT_FOUND"
            ? "Delivery not found"
            : "Could not load delivery"
        }
        description={error.message}
      />
    );
  if (!project.data || !user) return <Spinner />;
  if (project.data.status !== "APPROVED")
    return (
      <ErrorState
        title="Delivery not found"
        description="Delivery is available after project approval."
      />
    );
  if (isClient && !deployment.data) return <Spinner />;
  const data = deployment.data;
  const base = "/projects/" + id;
  return (
    <Page className="pg-delivery">
      <ScreenHeader
        title="Delivery"
        facts={
          isClient &&
          data && (
            <>
              <Badge kind={data.status === "ACTIVE" ? "ok" : "neu"}>
                {data.status === "ACTIVE" ? "Live" : "Paused"}
              </Badge>
              {data.allowedOrigins.map((origin) => (
                <FactPill key={origin} icon={Globe}>
                  {origin.slice("https://".length)}
                </FactPill>
              ))}
            </>
          )
        }
        actions={
          isClient &&
          data && (
            <>
              <button
                className="btn btn-sec"
                disabled={update.isPending}
                onClick={() =>
                  update.mutate({ status: data.status === "ACTIVE" ? "PAUSED" : "ACTIVE" })
                }
              >
                {data.status === "ACTIVE" ? <Pause size={16} /> : <Play size={16} />}
                {data.status === "ACTIVE" ? "Pause agent" : "Resume agent"}
              </button>
              <button
                className="btn btn-sec"
                disabled={download.isPending}
                onClick={() => download.mutate()}
              >
                <Download size={16} />
                Download package
              </button>
            </>
          )
        }
      />
      {isClient && data?.lastIssue && (
        <p role="status">
          Last delivery issue:{" "}
          {
            {
              DAILY_LIMIT: "Daily answer limit reached",
              GLOBAL_LIMIT: "Platform limit reached",
              OUT_OF_CREDIT: "Insufficient wallet balance",
            }[data.lastIssue]
          }
        </p>
      )}
      <ScreenTabs
        label="Project"
        tabs={[
          { label: "Overview", to: base },
          { label: "Agent", to: base + "/agent" },
          { label: "Documents", to: base + "/documents" },
          { label: "Test chat", to: base + "/chat" },
          { label: "Delivery", to: base + "/delivery" },
        ]}
      />
      {(update.error || download.error) && (
        <p role="alert">{(update.error ?? download.error)?.message}</p>
      )}
      {isClient && data && <UsageCards deployment={data} />}
      {isClient && data && (
        <div className="g2">
          <ShareCard deployment={data} />
          <ConversationList key={id} projectId={id} />
        </div>
      )}
      <ReviewForm
        key={id}
        projectId={id}
        userId={user.id}
        name={isClient ? project.data.builder.displayName : project.data.client.displayName}
      />
    </Page>
  );
}
