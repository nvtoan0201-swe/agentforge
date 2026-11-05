import { Bot, CheckCircle2, FileText, ShieldCheck, Sparkles } from "lucide-react";
import { Link } from "react-router";

import { useAuth } from "@/shared/auth/AuthProvider";
import { homePathFor } from "@/shared/auth/RequireRole";
import { Button, Card, Page } from "@/shared/ui";

const WORKFLOW_STEPS = [
  {
    icon: Sparkles,
    title: "1. Describe your need",
    description:
      "Answer two or three AI follow-up questions to turn a plain-language problem into a structured agent brief.",
  },
  {
    icon: ShieldCheck,
    title: "2. Hire with escrow protection",
    description:
      "Compare proposals from approved builders, fund your platform wallet, and hold payment safely until approval.",
  },
  {
    icon: FileText,
    title: "3. Test on your own documents",
    description:
      "Builders configure no-code skills, sample answers, knowledge documents, handoff rules, and mock API actions.",
  },
  {
    icon: Bot,
    title: "4. Share or download your agent",
    description:
      "Approve a tested version to release payment and launch a hosted public link, website widget, or downloadable package.",
  },
];

export function LandingPage() {
  const { status, user } = useAuth();
  const signedIn = status === "signedIn" && user !== null;

  return (
    <Page>
      <section className="flex flex-col gap-6 rounded-lg border border-line bg-surface-raised p-6 shadow-raised sm:p-10">
        <div className="flex flex-col gap-3">
          <span className="w-fit rounded-sm bg-forge-tint px-2.5 py-1 text-xs font-semibold text-forge-ink">
            Custom AI Agent Marketplace
          </span>
          <h1 className="max-w-[720px] font-display text-display-lg text-ink">
            Hire vetted builders to craft grounded AI agents for your business
          </h1>
          <p className="max-w-[640px] text-body text-ink-muted">
            AgentForge connects clients who need reliable support and workflow assistants with
            no-code builders—backed by AI-generated project briefs, RAG test chat, and simulated
            escrow milestones.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-3">
          {signedIn ? (
            <>
              <Button asChild>
                <Link to={homePathFor(user.role)}>Go to workspace</Link>
              </Button>
              {user.role === "BUILDER" && (
                <Button asChild variant="secondary">
                  <Link to="/builder/profile">My builder profile</Link>
                </Button>
              )}
              <Button asChild variant="ghost">
                <Link to="/account">Account settings</Link>
              </Button>
            </>
          ) : (
            <>
              <Button asChild>
                <Link to="/register">Get started</Link>
              </Button>
              <Button asChild variant="secondary">
                <Link to="/sign-in">Sign in</Link>
              </Button>
            </>
          )}
        </div>
      </section>

      <section aria-labelledby="how-it-works-heading" className="flex flex-col gap-4">
        <h2 id="how-it-works-heading" className="font-display text-heading text-ink">
          How AgentForge works
        </h2>
        <div className="grid gap-4 sm:grid-cols-2">
          {WORKFLOW_STEPS.map((step) => {
            const Icon = step.icon;
            return (
              <Card key={step.title} title={step.title} as="article">
                <div className="flex items-start gap-3">
                  <div
                    aria-hidden
                    className="grid size-9 shrink-0 place-items-center rounded-md bg-forge-tint text-forge-ink"
                  >
                    <Icon className="size-5" />
                  </div>
                  <p className="text-body-sm text-ink-muted">{step.description}</p>
                </div>
              </Card>
            );
          })}
        </div>
      </section>

      <div className="grid gap-4 sm:grid-cols-2">
        <Card
          title="For clients"
          meta="Launch support, FAQ, and intake assistants without writing prompts"
          footer={
            !signedIn ? (
              <Button asChild variant="secondary" size="sm">
                <Link to="/register">Register as a client</Link>
              </Button>
            ) : undefined
          }
        >
          <ul className="flex flex-col gap-2 text-body-sm text-ink">
            <li className="flex items-center gap-2">
              <CheckCircle2 className="size-4 shrink-0 text-forge-ink" aria-hidden />
              AI brief wizard turns your goal into clear scope and sample questions
            </li>
            <li className="flex items-center gap-2">
              <CheckCircle2 className="size-4 shrink-0 text-forge-ink" aria-hidden />
              Test every submitted agent version with citations before releasing escrow
            </li>
          </ul>
        </Card>

        <Card
          title="For builders"
          meta="Configure reusable skills and deliver verified no-code agents"
          footer={
            !signedIn ? (
              <Button asChild variant="secondary" size="sm">
                <Link to="/register">Apply as a builder</Link>
              </Button>
            ) : undefined
          }
        >
          <ul className="flex flex-col gap-2 text-body-sm text-ink">
            <li className="flex items-center gap-2">
              <CheckCircle2 className="size-4 shrink-0 text-forge-ink" aria-hidden />
              Start from platform templates and save skills to your personal library
            </li>
            <li className="flex items-center gap-2">
              <CheckCircle2 className="size-4 shrink-0 text-forge-ink" aria-hidden />
              Showcase your skills, portfolio, and verified client ratings
            </li>
          </ul>
        </Card>
      </div>
    </Page>
  );
}
