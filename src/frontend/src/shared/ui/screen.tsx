/**
 * Building blocks of the app screens, matching the design boards. They use the class names in
 * src/styles/board.css and must render inside an `.af` element (AppLayout and AuthLayout set it).
 */
import { Check, Clock, Lock, Sparkles, X, type LucideIcon } from "lucide-react";
import type { CSSProperties, ReactNode } from "react";
import { NavLink } from "react-router";

import { STATUS_TONE, statusLabel, type Status, type StatusTone } from "@/shared/lib/status";
import { cn } from "@/shared/lib/utils";

/* ---------- Fox ---------- */

/** Ratio of each pose's height to the thinking pose, so moods swap without a size jump. */
const POSES = [
  ["idle", 0.947],
  ["thinking", 1],
  ["building", 0.913],
  ["waiting", 1.027],
  ["happy", 1.167],
  ["oops", 0.973],
  ["sleeping", 0.9],
] as const;

export type FoxMood = (typeof POSES)[number][0];

/**
 * Every pose stacked; `mood` shows one and cross-fades on change. `fh` is the thinking pose height.
 * Needs an `.af` or `.af-landing` ancestor for its styles.
 */
export function FoxStack({
  mood,
  fh,
  className,
  label,
}: {
  mood: FoxMood;
  fh: number;
  className?: string;
  label?: string;
}) {
  return (
    <span
      className={cn("fox", `s-${mood}`, className)}
      style={{ "--fh": `${fh}px` } as CSSProperties}
      role={label ? "img" : undefined}
      aria-label={label}
      aria-hidden={label ? undefined : true}
    >
      {POSES.map(([pose, ratio]) => (
        <img
          key={pose}
          className={`fx fx-${pose}`}
          src={`/mascot/fox-${pose}.png`}
          alt=""
          style={{ height: Math.round(fh * ratio) }}
        />
      ))}
    </span>
  );
}

/** The fox with a dark speech bubble. Wrap the key fact in <b>. One per screen. */
export function Tip({
  mood = "idle",
  fh = 56,
  children,
}: {
  mood?: FoxMood;
  fh?: number;
  children: ReactNode;
}) {
  return (
    <div className="ftip" role="note">
      <FoxStack mood={mood} fh={fh} />
      <div className="ftip-b">{children}</div>
    </div>
  );
}

/* ---------- Badges and facts ---------- */

export type BadgeKind = "ok" | "wait" | "hold" | "neu" | "bad" | "info";

const KIND_ICON: Record<BadgeKind, LucideIcon | null> = {
  ok: Check,
  wait: Clock,
  hold: Lock,
  neu: null,
  bad: X,
  info: Sparkles,
};

const TONE_KIND: Record<StatusTone, BadgeKind> = {
  neutral: "neu",
  info: "wait",
  progress: "hold",
  warning: "hold",
  success: "ok",
  danger: "bad",
};

export function Badge({
  kind,
  children,
  icon,
}: {
  kind: BadgeKind;
  children: ReactNode;
  /** Overrides the kind's icon; pass null for none. */
  icon?: LucideIcon | null;
}) {
  const Icon = icon === undefined ? KIND_ICON[kind] : icon;
  return (
    <span className={`bdg b-${kind}`}>
      {Icon && <Icon aria-hidden width={12} height={12} strokeWidth={2.6} />}
      {children}
    </span>
  );
}

/** Badge for an API status; the label can be replaced with words the user knows. */
export function StatusPill({ status, children }: { status: Status; children?: ReactNode }) {
  return <Badge kind={TONE_KIND[STATUS_TONE[status]]}>{children ?? statusLabel(status)}</Badge>;
}

export function FactPill({ icon: Icon, children }: { icon?: LucideIcon; children: ReactNode }) {
  return (
    <span className="fact">
      {Icon && <Icon aria-hidden width={14} height={14} />}
      {children}
    </span>
  );
}

/* ---------- Screen header ---------- */

export function ScreenHeader({
  title,
  facts,
  tip,
  actions,
  above,
}: {
  title: ReactNode;
  /** <FactPill> chips under the title. */
  facts?: ReactNode;
  /** A <Tip> shown between the title and the actions. */
  tip?: ReactNode;
  actions?: ReactNode;
  /** Small line above the title, e.g. a breadcrumb. */
  above?: ReactNode;
}) {
  return (
    <div className="pgh">
      <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
        {above}
        <h1 className="h1">{title}</h1>
        {facts && <div className="facts-row">{facts}</div>}
      </div>
      {tip && <div className="tipwrap">{tip}</div>}
      {actions && <div className="acts">{actions}</div>}
    </div>
  );
}

/* ---------- Tabs as links or buttons ---------- */

export interface ScreenTab {
  label: ReactNode;
  /** Router link target, or omit and pass onSelect. */
  to?: string;
  active?: boolean;
  onSelect?: () => void;
  count?: number;
}

export function ScreenTabs({ tabs, label }: { tabs: ScreenTab[]; label: string }) {
  return (
    <nav className="tabs2" aria-label={label}>
      {tabs.map((t, i) =>
        t.to ? (
          <NavLink
            key={i}
            to={t.to}
            end
            className={({ isActive }) => cn((t.active ?? isActive) && "on")}
          >
            {t.label}
          </NavLink>
        ) : (
          <a
            key={i}
            href="#"
            className={cn(t.active && "on")}
            aria-current={t.active ? "page" : undefined}
            onClick={(e) => {
              e.preventDefault();
              t.onSelect?.();
            }}
          >
            {t.label}
          </a>
        ),
      )}
    </nav>
  );
}

/* ---------- Money with faded cents ---------- */

export function Cents({ cents, className }: { cents: number; className?: string }) {
  const text = (Math.abs(cents) / 100).toLocaleString("en-US", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
  const [whole, frac] = text.split(".");
  return (
    <span className={className}>
      {cents < 0 ? "−" : ""}${whole}
      <span>.{frac}</span>
    </span>
  );
}

/** Whole dollars, e.g. $1,500. */
export function dollars(cents: number): string {
  return "$" + Math.round(cents / 100).toLocaleString("en-US");
}

/* ---------- People ---------- */

const AVATAR_COLORS = ["#c2410c", "#0c0a09", "#0f766e", "#2563eb", "#7c3aed", "#b45309", "#db2777"];

export function initialsOf(name: string): string {
  return name
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((p) => p[0]?.toUpperCase())
    .join("");
}

/** "Minh Quan" -> "Minh Q." */
export function shortNameOf(name: string): string {
  const [first, last] = name.split(/\s+/);
  return last ? `${first} ${last[0]}.` : (first ?? name);
}

/** A stable colour per person, so the same builder looks the same on every screen. */
export function colorOf(seed: string): string {
  let h = 0;
  for (const ch of seed) h = (h * 31 + ch.charCodeAt(0)) >>> 0;
  return AVATAR_COLORS[h % AVATAR_COLORS.length] ?? "#c2410c";
}

export function Avatar({ name, id, size = 34 }: { name: string; id?: string; size?: number }) {
  return (
    <span
      className="avc"
      aria-hidden
      style={{
        width: size,
        height: size,
        background: colorOf(id ?? name),
        fontSize: Math.round(size * 0.34),
      }}
    >
      {initialsOf(name)}
    </span>
  );
}
