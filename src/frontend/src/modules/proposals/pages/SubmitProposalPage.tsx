import { zodResolver } from "@hookform/resolvers/zod";
import { CalendarDays, FileText, Send, Wallet } from "lucide-react";
import { Controller, useForm, useWatch } from "react-hook-form";
import { Link, useNavigate, useParams } from "react-router";

import { formatShortDate } from "@/shared/lib/dates";
import { formatCents } from "@/shared/lib/money";
import { applyServerErrors } from "@/shared/lib/forms";
import {
  Badge,
  Cents,
  EmptyState,
  ErrorState,
  FactPill,
  FormError,
  MoneyInput,
  Page,
  ScreenHeader,
  Spinner,
  TextArea,
  TextField,
  Tip,
  dollars,
  toast,
} from "@/shared/ui";

import { useRequestForProposal, useSubmitProposal } from "../api";
import { proposalSchema, type ProposalValues } from "../schemas";

export function SubmitProposalPage() {
  const { id = "" } = useParams();
  const navigate = useNavigate();
  const request = useRequestForProposal(id);
  const submit = useSubmitProposal(id);
  const form = useForm<ProposalValues>({
    resolver: zodResolver(proposalSchema),
    defaultValues: { coverLetter: "", priceCents: 0, estimatedDays: 14 },
  });
  const price = useWatch({ control: form.control, name: "priceCents" }) ?? 0;

  async function save(values: ProposalValues) {
    try {
      await submit.mutateAsync(values);
      toast.success("Proposal sent.");
      void navigate("/proposals");
    } catch (error) {
      applyServerErrors(form, error);
    }
  }

  if (request.isPending)
    return (
      <Page>
        <Spinner label="Loading request..." />
      </Page>
    );
  if (!request.data)
    return (
      <Page>
        <ErrorState title="We could not load the request" onRetry={() => void request.refetch()} />
      </Page>
    );
  const r = request.data;
  if (r.status !== "PUBLISHED")
    return (
      <Page>
        <ScreenHeader title="Send a proposal" />
        <EmptyState
          mascot="sleeping"
          title="This request is not open for proposals"
          action={
            <Link className="btn btn-sec" to={`/requests/${id}`}>
              Back to request
            </Link>
          }
        />
      </Page>
    );

  const receive = Math.round(price * 0.9);
  const fee = price - receive;
  const clientFirst = r.client?.displayName?.split(/\s+/)[0] ?? "the client";

  return (
    <Page>
      <ScreenHeader
        above={
          <nav aria-label="Breadcrumb" className="crumb2">
            <Link to="/requests">Find work</Link>
            <span aria-hidden>/</span>
            <Link to={`/requests/${id}`}>{r.title ?? "Request"}</Link>
            <span aria-hidden>/</span>
            <b aria-current="page">Proposal</b>
          </nav>
        }
        title="Send a proposal"
        facts={
          <>
            <FactPill icon={FileText}>{r.title ?? "Request"}</FactPill>
            {r.budgetCents != null && (
              <FactPill icon={Wallet}>Budget {dollars(r.budgetCents)}</FactPill>
            )}
            {r.deadline && (
              <FactPill icon={CalendarDays}>Due {formatShortDate(r.deadline)}</FactPill>
            )}
          </>
        }
        tip={
          <Tip mood="thinking">
            Say <b>how you will build it</b>, not just that you can.
          </Tip>
        }
      />
      <div className="g2">
        <form
          aria-label="Proposal"
          className="card pad"
          style={{ display: "flex", flexDirection: "column", gap: 18 }}
          onSubmit={form.handleSubmit(save)}
          noValidate
        >
          {submit.error && <FormError errors={[{ message: submit.error.message }]} />}
          <div className="g2" style={{ gridTemplateColumns: "1fr 1fr", gap: 14 }}>
            <Controller
              control={form.control}
              name="priceCents"
              render={({ field }) => (
                <MoneyInput
                  label="Price"
                  valueCents={field.value}
                  onChangeCents={(value) => field.onChange(value ?? 0)}
                  error={form.formState.errors.priceCents?.message}
                />
              )}
            />
            <TextField
              label="Estimated days"
              type="number"
              min={1}
              max={365}
              {...form.register("estimatedDays", { valueAsNumber: true })}
              error={form.formState.errors.estimatedDays?.message}
            />
          </div>
          <TextArea
            label="Cover letter"
            help="How you will build it: documents, samples, handoffs. One proposal per request."
            rows={6}
            {...form.register("coverLetter")}
            error={form.formState.errors.coverLetter?.message}
            maxLength={3000}
          />
          <div style={{ display: "flex", gap: 10, justifyContent: "flex-end" }}>
            <Link className="btn btn-sec" to={`/requests/${id}`}>
              Cancel
            </Link>
            <button type="submit" className="btn btn-primary" disabled={submit.isPending}>
              <Send aria-hidden width={15} height={15} />
              {submit.isPending ? "Sending..." : "Send proposal"}
            </button>
          </div>
        </form>

        <section
          className="card pad"
          style={{ display: "flex", flexDirection: "column", gap: 2 }}
          aria-label="You will receive"
        >
          <h2 className="st-t" style={{ marginBottom: 8 }}>
            You’ll receive
          </h2>
          <Cents className="bigm" cents={receive} />
          <div className="prog t" style={{ margin: "12px 0 6px" }}>
            <i style={{ width: price > 0 ? "90%" : "0%" }} />
          </div>
          <div className="kv">
            <span>Your price</span>
            <b>{formatCents(price)}</b>
          </div>
          <div className="kv">
            <span>Service fee 10%</span>
            <b>−{formatCents(fee)}</b>
          </div>
          <div className="kv">
            <span>Paid when {clientFirst} approves</span>
            <Badge kind="hold">On hold</Badge>
          </div>
        </section>
      </div>
    </Page>
  );
}
