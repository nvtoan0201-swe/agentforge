import type { Role } from "@/shared/auth/session";

export type MenuIcon =
  | "inbox"
  | "folder"
  | "wallet"
  | "search"
  | "send"
  | "grid"
  | "users"
  | "user"
  | "flag"
  | "layers"
  | "list";

export interface MenuItem {
  label: string;
  to: string;
  icon: MenuIcon;
  roles: Role[];
  /** Hidden from builders whose profile is not approved yet. */
  approvedBuilder?: boolean;
}

/**
 * Side menu of AppLayout, as drawn in the design boards. Account and the builder profile live in
 * the avatar menu; "New request" is the primary button on My requests.
 */
export const MENU_ITEMS: MenuItem[] = [
  { label: "My requests", to: "/requests", icon: "inbox", roles: ["CLIENT"] },
  {
    label: "Find work",
    to: "/requests",
    icon: "search",
    roles: ["BUILDER"],
    approvedBuilder: true,
  },
  { label: "My proposals", to: "/proposals", icon: "send", roles: ["BUILDER"] },
  { label: "Projects", to: "/projects", icon: "folder", roles: ["CLIENT", "BUILDER"] },
  { label: "Skill library", to: "/skills", icon: "grid", roles: ["BUILDER"] },
  { label: "Wallet", to: "/wallet", icon: "wallet", roles: ["CLIENT"] },
  { label: "Earnings", to: "/wallet", icon: "wallet", roles: ["BUILDER"] },
  { label: "Builders", to: "/admin/builders", icon: "users", roles: ["ADMIN"] },
  { label: "Users", to: "/admin/users", icon: "user", roles: ["ADMIN"] },
  { label: "Reports", to: "/admin/reports", icon: "flag", roles: ["ADMIN"] },
  { label: "Templates", to: "/admin/templates", icon: "layers", roles: ["ADMIN"] },
  { label: "Transactions", to: "/admin/transactions", icon: "list", roles: ["ADMIN"] },
];

export function menuItemsFor(role: Role, isApprovedBuilder: boolean): MenuItem[] {
  return MENU_ITEMS.filter(
    (item) => item.roles.includes(role) && (!item.approvedBuilder || isApprovedBuilder),
  );
}
