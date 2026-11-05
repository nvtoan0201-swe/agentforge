import { zodResolver } from "@hookform/resolvers/zod";
import { Controller, useForm } from "react-hook-form";
import { Link, useNavigate, useParams } from "react-router";

import { applyServerErrors } from "@/shared/lib/forms";
import {
  Button,
  ErrorState,
  Form,
  FormRow,
  FormSection,
  MoneyInput,
  Page,
  PageHeader,
  Spinner,
  TextArea,
  TextField,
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
  if (request.data.status !== "PUBLISHED")
    return (
      <Page>
        <PageHeader title="This request is not open for proposals" />
        <Link to={`/requests/${id}`}>Back to request</Link>
      </Page>
    );
  return (
    <Page>
      <PageHeader title="Send a proposal" description={request.data.title ?? undefined} />
      <Form
        aria-label="Proposal"
        onSubmit={form.handleSubmit(save)}
        errors={submit.error ? [{ message: submit.error.message }] : []}
        actions={
          <Button type="submit" disabled={submit.isPending}>
            {submit.isPending ? "Sending..." : "Send proposal"}
          </Button>
        }
      >
        <FormSection
          title="Your offer"
          description="Explain how you will meet the brief. You can send one proposal per request."
        >
          <TextArea
            label="Cover letter"
            {...form.register("coverLetter")}
            error={form.formState.errors.coverLetter?.message}
            maxLength={3000}
          />
          <FormRow>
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
          </FormRow>
        </FormSection>
      </Form>
    </Page>
  );
}
