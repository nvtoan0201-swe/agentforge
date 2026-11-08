import { ArrowRight, Check, Sparkles } from "lucide-react";
import type { ReactNode } from "react";
import { Link } from "react-router";

import { Logo } from "@/app/layouts/AppLayout";
import { Badge } from "@/shared/ui";

import "../pages/auth.css";
import "../pages/forgot.css";

/** Split sign-in / register screen from the Auth board: dark brand side with the fox, form card. */
export function AuthShell({ mode, children }: { mode: "in" | "up"; children: ReactNode }) {
  const title = mode === "in" ? "Sign in" : "Register";
  return (
    <main className="pg-auth">
      <div className="auth">
        <div className="auth-l">
          <div className="aurora2" />
          <Link className="brand" to="/" style={{ padding: 0, fontSize: 18 }}>
            <Logo />
            AgentForge
          </Link>
          <div className="auth-h">
            Your shop’s own <span className="grx">AI agent.</span>
          </div>
          <img
            src="/mascot/fox-hero.png"
            alt=""
            className="auth-fox"
            width={400}
            height={381}
            draggable={false}
          />
          <div className="auth-q">
            <Badge kind="ok" icon={Check}>
              Paid only when it works
            </Badge>
            <Badge kind="info" icon={Sparkles}>
              No code
            </Badge>
          </div>
        </div>
        <div className="auth-r">
          <div className="auth-card rise">
            <h1 className="sr-only">{title}</h1>
            <div className="tabs2">
              <Link className={mode === "in" ? "on" : undefined} to="/sign-in">
                Sign in
              </Link>
              <Link className={mode === "up" ? "on" : undefined} to="/register">
                Create account
              </Link>
            </div>
            {children}
          </div>
        </div>
      </div>
    </main>
  );
}

export function SubmitArrow() {
  return <ArrowRight aria-hidden width={15} height={15} />;
}

/** Centred card used by forgot / reset password. */
export function CenterShell({ children }: { children: ReactNode }) {
  return (
    <main className="pg-forgot">
      <div className="fpw">
        <div className="fpw-c rise">{children}</div>
      </div>
    </main>
  );
}
