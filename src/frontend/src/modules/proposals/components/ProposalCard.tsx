import type { ReactNode } from "react";
import { Link } from "react-router";

import { Card, MoneyText, Rating, StatusBadge } from "@/shared/ui";

import type { Proposal } from "../api";

export function ProposalCard({ proposal, actions }: { proposal: Proposal; actions?: ReactNode }) {
  return (
    <Card as="article" title={proposal.builder.user.displayName} action={actions}>
      <div className="flex flex-col gap-3">
        <Link to={`/requests/${proposal.requestId}`}>{proposal.requestTitle}</Link>
        <p>{proposal.builder.headline}</p>
        <p className="text-body-sm text-ink-muted">{proposal.builder.skills.join(" · ")}</p>
        <Rating value={proposal.builder.ratingAvg} count={proposal.builder.ratingCount} />
        <p className="whitespace-pre-wrap break-words">{proposal.coverLetter}</p>
        <div className="flex flex-wrap items-center gap-4">
          <MoneyText cents={proposal.priceCents} />
          <span>{proposal.estimatedDays} days</span>
          <StatusBadge status={proposal.status} />
        </div>
      </div>
    </Card>
  );
}
