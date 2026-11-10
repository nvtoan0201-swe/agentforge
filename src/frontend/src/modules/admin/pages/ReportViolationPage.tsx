import { zodResolver } from "@hookform/resolvers/zod";
import { Check, Flag } from "lucide-react";
import { useId, useState } from "react";
import { useForm, useWatch } from "react-hook-form";
import { Link, useNavigate, useParams } from "react-router";

import { isApiError, NETWORK_ERROR_MESSAGE, traceIdOf } from "@/shared/api/errors";
import { applyServerErrors } from "@/shared/lib/forms";
import { cn } from "@/shared/lib/utils";
import { ErrorState, FormError, FoxStack, ScreenHeader, Spinner, toast } from "@/shared/ui";

import { useReportProject, useReportViolation, type ReportReason } from "../reportsApi";
import { REPORT_LIMITS, reportFormSchema, type ReportFormValues } from "../schemas";
import "./report.css";

const REASON_OPTIONS: readonly { value: ReportReason; label: string }[] = [
  { value: "NON_DELIVERY", label: "Non-delivery" },
  { value: "POOR_QUALITY", label: "Poor quality" },
  { value: "ABUSE", label: "Abuse" },
  { value: "OTHER", label: "Other" },
];

export function ReportViolationPage() {
  const { id: projectId = "" } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const descId = useId();
  const descErrId = `${descId}-error`;

  const projectQuery = useReportProject(projectId);
  const reportMutation = useReportViolation(projectId);
  const [serverErrors, setServerErrors] = useState<string[]>([]);
  const [notFoundError, setNotFoundError] = useState<unknown>(null);

  const form = useForm<ReportFormValues>({
    resolver: zodResolver(reportFormSchema),
    defaultValues: {
      reason: "" as ReportReason,
      description: "",
    },
  });

  const selectedReason = useWatch({ control: form.control, name: "reason" });
  const descriptionValue = useWatch({ control: form.control, name: "description" }) ?? "";
  const { errors } = form.formState;

  if (projectQuery.isPending) {
    return (
      <main className="pc pg-report">
        <Spinner label="Loading project..." />
      </main>
    );
  }

  const missingErr =
    notFoundError ??
    (projectQuery.isError &&
    isApiError(projectQuery.error) &&
    projectQuery.error.code === "NOT_FOUND"
      ? projectQuery.error
      : null);

  if (missingErr) {
    return (
      <main className="pc pg-report">
        <ErrorState
          title="Project not found"
          description="This project does not exist, or you are not one of its members."
          traceId={traceIdOf(missingErr)}
        />
      </main>
    );
  }

  if (projectQuery.isError) {
    return (
      <main className="pc pg-report">
        <ErrorState
          title="We could not load the project"
          description={
            isApiError(projectQuery.error) ? projectQuery.error.message : NETWORK_ERROR_MESSAGE
          }
          traceId={traceIdOf(projectQuery.error)}
          onRetry={() => void projectQuery.refetch()}
        />
      </main>
    );
  }

  const project = projectQuery.data;

  function onSubmit(values: ReportFormValues) {
    setServerErrors([]);
    reportMutation.mutate(
      { reason: values.reason, description: values.description.trim() },
      {
        onSuccess: () => {
          toast.success("Report submitted. An administrator will review it.");
          void navigate(`/projects/${projectId}`);
        },
        onError: (error) => {
          if (applyServerErrors(form, error)) return;
          if (isApiError(error) && error.code === "NOT_FOUND") {
            setNotFoundError(error);
            return;
          }
          setServerErrors([isApiError(error) ? error.message : NETWORK_ERROR_MESSAGE]);
        },
      },
    );
  }

  return (
    <main className="pc pg-report">
      <ScreenHeader
        above={
          <nav aria-label="Breadcrumb" className="crumb2">
            <Link to="/projects">Projects</Link>
            <span aria-hidden>/</span>
            <Link to={`/projects/${project.id}`}>{project.title}</Link>
            <span aria-hidden>/</span>
            <b aria-current="page">Report</b>
          </nav>
        }
        title="Report a problem"
      />
      <div className="g2">
        <form
          aria-label="Report a problem"
          noValidate
          onSubmit={(event) => void form.handleSubmit(onSubmit)(event)}
          className="card pad"
          style={{ display: "flex", flexDirection: "column", gap: 18 }}
        >
          <FormError errors={serverErrors} />

          <fieldset className="fldx" style={{ border: 0, margin: 0, padding: 0 }}>
            <legend className="lbl" style={{ marginBottom: 7 }}>
              What happened?
            </legend>
            <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
              {REASON_OPTIONS.map((option) => {
                const active = selectedReason === option.value;
                return (
                  <label key={option.value} className={cn("opt2", active && "on")}>
                    <input
                      type="radio"
                      className="sr-only"
                      value={option.value}
                      {...form.register("reason")}
                    />
                    {active && <Check aria-hidden width={14} height={14} />}
                    {option.label}
                  </label>
                );
              })}
            </div>
            {errors.reason && (
              <p role="alert" className="err">
                {errors.reason.message}
              </p>
            )}
          </fieldset>

          <div className="fldx">
            <div className="lbl-row">
              <label htmlFor={descId} className="lbl">
                Tell us more
              </label>
              <span
                aria-live="polite"
                className={cn(
                  "cnt",
                  descriptionValue.trim().length > REPORT_LIMITS.descriptionMax && "over",
                )}
              >
                {descriptionValue.trim().length} / {REPORT_LIMITS.descriptionMax}
              </span>
            </div>
            <textarea
              id={descId}
              rows={5}
              placeholder="Explain what went wrong (20 to 2,000 characters)."
              className="tax rep-ta"
              aria-invalid={Boolean(errors.description) || undefined}
              aria-describedby={errors.description ? descErrId : undefined}
              {...form.register("description")}
            />
            {errors.description && (
              <p id={descErrId} role="alert" className="err">
                {errors.description.message}
              </p>
            )}
          </div>

          <div style={{ display: "flex", justifyContent: "flex-end", gap: 10 }}>
            <Link className="btn btn-sec" to={`/projects/${projectId}`}>
              Cancel
            </Link>
            <button className="btn btn-danger" type="submit" disabled={reportMutation.isPending}>
              <Flag aria-hidden width={15} height={15} />
              {reportMutation.isPending ? "Sending..." : "Send report"}
            </button>
          </div>
        </form>

        <aside className="card pad repf">
          <FoxStack mood="oops" fh={110} />
          <b style={{ fontSize: 18 }}>We read every report</b>
          <div className="kv" style={{ width: "100%" }}>
            <span>Reply within</span>
            <b>24 hours</b>
          </div>
          <div className="kv" style={{ width: "100%" }}>
            <span>Money on hold</span>
            <b>Stays safe</b>
          </div>
        </aside>
      </div>
    </main>
  );
}
