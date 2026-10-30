import { Link, Outlet } from "react-router";

import { Button } from "@/shared/ui";

/** Layout of the landing page, sign-in, register and password reset. */
export function PublicLayout() {
  return (
    <div className="flex min-h-screen flex-col">
      <header className="flex items-center justify-between gap-4 border-b border-line bg-surface-raised px-4 py-3">
        <Link to="/" className="font-display text-heading text-ink">
          AgentForge
        </Link>
        <nav aria-label="Account" className="flex gap-2">
          <Button asChild variant="ghost" size="sm">
            <Link to="/sign-in">Sign in</Link>
          </Button>
          <Button asChild variant="secondary" size="sm">
            <Link to="/register">Register</Link>
          </Button>
        </nav>
      </header>
      <Outlet />
    </div>
  );
}
