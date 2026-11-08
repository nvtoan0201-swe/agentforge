import {
  Banknote,
  Flag,
  Folder,
  Inbox,
  Layers,
  LayoutGrid,
  List,
  LogOut,
  Search,
  Send,
  User,
  UserRoundPen,
  Users,
  Wallet as WalletIcon,
  type LucideIcon,
} from "lucide-react";
import { DropdownMenu } from "radix-ui";
import { useState, type FormEvent } from "react";
import { Link, NavLink, Outlet, useNavigate } from "react-router";

import { useWallet } from "@/modules/wallet/api";
import { useAuth } from "@/shared/auth/AuthProvider";
import { isApprovedBuilder } from "@/shared/auth/RequireRole";
import type { SessionUser } from "@/shared/auth/session";
import { cn } from "@/shared/lib/utils";

import { menuItemsFor, type MenuIcon } from "./menu";

const ICONS: Record<MenuIcon, LucideIcon> = {
  inbox: Inbox,
  folder: Folder,
  wallet: WalletIcon,
  search: Search,
  send: Send,
  grid: LayoutGrid,
  users: Users,
  user: User,
  flag: Flag,
  layers: Layers,
  list: List,
};

const AVATAR_BG = { CLIENT: "#0c0a09", BUILDER: "#c2410c", ADMIN: "#0f766e" } as const;

export function Logo() {
  return (
    <svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true">
      <rect x="0" y="0" width="9" height="9" rx="2" fill="#f0803f" />
      <rect x="11" y="0" width="9" height="9" rx="2" fill="#f0803f" />
      <rect x="0" y="11" width="9" height="9" rx="2" fill="#ffffff" />
      <rect x="11" y="11" width="9" height="9" rx="2" fill="#f0803f" />
    </svg>
  );
}

function initials(name: string): string {
  return name
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((p) => p[0]?.toUpperCase())
    .join("");
}

function shortName(name: string): string {
  const [first, last] = name.split(/\s+/);
  return last ? `${first} ${last[0]}.` : (first ?? name);
}

function money(cents: number): [string, string] {
  const text = (cents / 100).toLocaleString("en-US", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
  const [whole, frac] = text.split(".");
  return [`$${whole}`, `.${frac}`];
}

function WalletMini({ user }: { user: SessionUser }) {
  const wallet = useWallet();
  if (user.role === "ADMIN") {
    return (
      <div className="wallet-mini">
        <span style={{ fontSize: 12 }}>Signed in as</span>
        <span style={{ fontSize: 15, fontWeight: 600, color: "#fff" }}>
          Admin · {shortName(user.displayName)}
        </span>
      </div>
    );
  }
  if (!wallet.data) return null;
  const [whole, frac] = money(wallet.data.balanceCents);
  return (
    <Link to="/wallet" className="wallet-mini" style={{ textDecoration: "none", color: "inherit" }}>
      <span style={{ fontSize: 12 }}>{user.role === "BUILDER" ? "Available" : "Wallet"}</span>
      <span
        className="num"
        style={{
          fontSize: 22,
          lineHeight: "28px",
          fontWeight: 600,
          color: "#fff",
          letterSpacing: "-.03em",
        }}
      >
        {whole}
        <span style={{ color: "#8a8278" }}>{frac}</span>
      </span>
      {wallet.data.heldCents > 0 && (
        <span style={{ fontSize: 12, color: "#7fd1c6" }}>
          {money(wallet.data.heldCents).join("")} on hold
        </span>
      )}
    </Link>
  );
}

function TopSearch() {
  const navigate = useNavigate();
  const [q, setQ] = useState("");
  function submit(e: FormEvent) {
    e.preventDefault();
    navigate(q.trim() ? `/requests?q=${encodeURIComponent(q.trim())}` : "/requests");
  }
  return (
    <form role="search" className="search" onSubmit={submit}>
      <Search aria-hidden width={16} height={16} />
      <input
        aria-label="Search requests"
        placeholder="Search requests, projects, people"
        value={q}
        onChange={(e) => setQ(e.target.value)}
      />
      <span className="kbd">Enter</span>
    </form>
  );
}

function AvatarMenu({ user, onSignOut }: { user: SessionUser; onSignOut: () => void }) {
  return (
    <DropdownMenu.Root>
      <DropdownMenu.Trigger asChild>
        <button
          type="button"
          className="avatar"
          aria-label={`Account menu for ${user.displayName}`}
          style={{ background: AVATAR_BG[user.role], border: 0, cursor: "pointer" }}
        >
          {initials(user.displayName)}
        </button>
      </DropdownMenu.Trigger>
      <DropdownMenu.Portal>
        <DropdownMenu.Content align="end" sideOffset={8} className="af-menu">
          <div className="af-menu-h">
            <b>{user.displayName}</b>
            <span>{user.email}</span>
          </div>
          <DropdownMenu.Item asChild>
            <Link to="/account">
              <User aria-hidden width={15} height={15} /> Account
            </Link>
          </DropdownMenu.Item>
          {user.role === "BUILDER" && (
            <DropdownMenu.Item asChild>
              <Link to="/builder/profile">
                <UserRoundPen aria-hidden width={15} height={15} /> Builder profile
              </Link>
            </DropdownMenu.Item>
          )}
          {user.role !== "ADMIN" && (
            <DropdownMenu.Item asChild>
              <Link to="/wallet">
                <Banknote aria-hidden width={15} height={15} /> Wallet
              </Link>
            </DropdownMenu.Item>
          )}
          <DropdownMenu.Separator className="af-menu-sep" />
          <DropdownMenu.Item onSelect={onSignOut}>
            <LogOut aria-hidden width={15} height={15} /> Sign out
          </DropdownMenu.Item>
        </DropdownMenu.Content>
      </DropdownMenu.Portal>
    </DropdownMenu.Root>
  );
}

/** Dark side menu and top bar, as in the design boards. Pages render their own <Page>. */
export function AppLayout() {
  const { user, signOut } = useAuth();
  const items = user ? menuItemsFor(user.role, isApprovedBuilder(user)) : [];

  return (
    <div className="af">
      <div className="shell">
        {user && (
          <aside className="side">
            <Link className="brand" to="/">
              <Logo />
              AgentForge
            </Link>
            <nav aria-label="Main menu" className="side-nav">
              {items.map((item) => {
                const Icon = ICONS[item.icon];
                return (
                  <NavLink
                    key={item.label}
                    to={item.to}
                    end={item.to !== "/projects"}
                    className={({ isActive }) => cn("nav-i", isActive && "on")}
                  >
                    <Icon aria-hidden />
                    {item.label}
                  </NavLink>
                );
              })}
            </nav>
            <WalletMini user={user} />
          </aside>
        )}
        <div className="main">
          <header className="top">
            {user && user.role !== "ADMIN" ? <TopSearch /> : <span />}
            {user && (
              <div style={{ marginLeft: "auto", display: "flex", alignItems: "center", gap: 10 }}>
                <AvatarMenu user={user} onSignOut={() => void signOut()} />
              </div>
            )}
          </header>
          <Outlet />
        </div>
      </div>
    </div>
  );
}
