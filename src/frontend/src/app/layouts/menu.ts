import type { Role } from "@/shared/auth/session";

export interface MenuItem {
  label: string;
  to: string;
  roles: Role[];
  /** Hidden from builders whose profile is not approved yet. */
  approvedBuilder?: boolean;
}

/**
 * Side menu of AppLayout: one entry for every route without a path parameter
 * (frontend-architecture.md, Section 3). Pages with an ID are reached through links.
 */
export const MENU_ITEMS: MenuItem[] = [
  { label: "Projects", to: "/projects", roles: ["CLIENT", "BUILDER"] },
  { label: "My requests", to: "/requests", roles: ["CLIENT"] },
  { label: "New request", to: "/requests/new", roles: ["CLIENT"] },
  { label: "Browse requests", to: "/requests", roles: ["BUILDER"], approvedBuilder: true },
  { label: "My proposals", to: "/proposals", roles: ["BUILDER"] },
  { label: "Skill library", to: "/skills", roles: ["BUILDER"] },
  { label: "Builder profile", to: "/builder/profile", roles: ["BUILDER"] },
  { label: "Wallet", to: "/wallet", roles: ["CLIENT", "BUILDER"] },
  { label: "Builder approvals", to: "/admin/builders", roles: ["ADMIN"] },
  { label: "Users", to: "/admin/users", roles: ["ADMIN"] },
  { label: "Reports", to: "/admin/reports", roles: ["ADMIN"] },
  { label: "Templates", to: "/admin/templates", roles: ["ADMIN"] },
  { label: "Transactions", to: "/admin/transactions", roles: ["ADMIN"] },
  { label: "Account", to: "/account", roles: ["CLIENT", "BUILDER", "ADMIN"] },
];

export function menuItemsFor(role: Role, isApprovedBuilder: boolean): MenuItem[] {
  return MENU_ITEMS.filter(
    (item) => item.roles.includes(role) && (!item.approvedBuilder || isApprovedBuilder),
  );
}
