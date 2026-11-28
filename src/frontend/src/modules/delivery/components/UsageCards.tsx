import { formatCents } from "@/shared/lib/money";
import type { Deployment } from "../api";

export function UsageCards({ deployment }: { deployment: Deployment }) {
  return (
    <section className="g3" aria-label="Deployment usage">
      <div className="card pad stat">
        <span>Answers today</span>
        <b>
          {deployment.answersToday} / {deployment.dailyMessageLimit}
        </b>
      </div>
      <div className="card pad stat">
        <span>Total answers</span>
        <b>{deployment.totalAnswers}</b>
      </div>
      <div className="card pad stat">
        <span>Total charged</span>
        <b>{formatCents(deployment.totalChargedCents)}</b>
        <small>{formatCents(deployment.answerPriceCents)} per answer</small>
      </div>
    </section>
  );
}
