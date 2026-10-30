import { LogOut } from "lucide-react";
import { NavLink, Outlet } from "react-router";

import { useAuth } from "@/shared/auth/AuthProvider";
import { isApprovedBuilder } from "@/shared/auth/RequireRole";
import { cn } from "@/shared/lib/utils";
import { Button } from "@/shared/ui";

import { menuItemsFor } from "./menu";

/** Top bar and side menu by role. Pages render their own <Page> (the <main> landmark). */
export function AppLayout() {
  const { user, signOut } = useAuth();
  const items = user ? menuItemsFor(user.role, isApprovedBuilder(user)) : [];

  return (
    <div className="flex min-h-screen flex-col">
      <header className="flex items-center justify-between gap-4 border-b border-line bg-surface-raised px-4 py-3">
        <NavLink to="/" className="font-display text-heading text-ink">
          AgentForge
        </NavLink>
        {user && (
          <div className="flex items-center gap-3">
            <span className="text-body-sm text-ink-muted">{user.displayName}</span>
            <Button variant="ghost" size="sm" onClick={() => void signOut()}>
              <LogOut aria-hidden />
              Sign out
            </Button>
          </div>
        )}
      </header>
      <div className="flex flex-1 flex-col md:flex-row">
        {items.length > 0 && (
          <nav
            aria-label="Main menu"
            className="border-b border-line bg-surface-raised p-2 md:w-56 md:border-b-0 md:border-r md:p-3"
          >
            <ul className="flex gap-1 overflow-x-auto md:flex-col">
              {items.map((item) => (
                <li key={item.label}>
                  <NavLink
                    to={item.to}
                    end
                    className={({ isActive }) =>
                      cn(
                        "block whitespace-nowrap rounded-md px-3 py-2 text-label text-ink hover:bg-surface-sunken",
                        isActive && "bg-forge-tint text-forge-ink",
                      )
                    }
                  >
                    {item.label}
                  </NavLink>
                </li>
              ))}
            </ul>
          </nav>
        )}
        <div className="min-w-0 flex-1">
          <Outlet />
        </div>
      </div>
    </div>
  );
}
