import type { CSSProperties, ReactNode } from "react";
import { cn } from "@/shared/lib/utils";

/**
 * Fox poses in public/mascot. Each mood has its own idle motion (globals.css, fx-*).
 * idle: default · thinking: AI is working out an answer · building: builder is configuring
 * waiting: waiting on someone else · happy: success · oops: error · sleeping: empty state
 * pointing: draws the eye to the next step · hero: landing page only
 */
export type MascotMood =
  | "idle"
  | "thinking"
  | "building"
  | "waiting"
  | "happy"
  | "oops"
  | "sleeping"
  | "pointing"
  | "hero";

/** Source pixel sizes, so every pose renders at the same visual scale. */
const POSE: Record<MascotMood, { w: number; h: number }> = {
  idle: { w: 185, h: 190 },
  thinking: { w: 161, h: 200 },
  building: { w: 212, h: 183 },
  waiting: { w: 146, h: 205 },
  happy: { w: 188, h: 233 },
  oops: { w: 167, h: 194 },
  sleeping: { w: 168, h: 180 },
  pointing: { w: 293, h: 160 },
  hero: { w: 468, h: 446 },
};

/** Height of the idle pose; other poses scale from it. */
const BASE_H = 190;

export interface MascotProps {
  mood?: MascotMood;
  /** Rendered height of the idle pose in px. Other poses keep the same scale. */
  size?: number;
  /** Stops the idle motion, e.g. inside dense tables. */
  still?: boolean;
  /** Decorative by default. Pass a label only when the fox carries meaning on its own. */
  label?: string;
  className?: string;
}

export function mascotSrc(mood: MascotMood): string {
  return `/mascot/fox-${mood}.png`;
}

export function Mascot({ mood = "idle", size = 64, still, label, className }: MascotProps) {
  const pose = POSE[mood];
  const scale = mood === "hero" ? size / pose.h : size / BASE_H;
  const h = Math.round(pose.h * scale);
  const w = Math.round(pose.w * scale);
  const box: CSSProperties = { width: Math.max(w, size * 0.9), height: Math.max(h, size) };

  return (
    <span
      className={cn("af-mascot", className)}
      data-mood={mood}
      data-still={still ? "" : undefined}
      style={box}
      role={label ? "img" : undefined}
      aria-label={label}
      aria-hidden={label ? undefined : true}
    >
      <img
        key={mood}
        src={mascotSrc(mood)}
        alt=""
        width={w}
        height={h}
        style={{ width: w, height: h }}
        draggable={false}
      />
    </span>
  );
}

export interface FoxTipProps {
  mood?: MascotMood;
  /** Fox height in px. */
  size?: number;
  /** One short sentence. Wrap the key fact in <b> to colour it. */
  children: ReactNode;
  /** Optional button or link under the text. */
  action?: ReactNode;
  className?: string;
}

/** The fox with a dark speech bubble. One per page at most, next to the thing it talks about. */
export function FoxTip({ mood = "idle", size = 58, children, action, className }: FoxTipProps) {
  return (
    <div
      role="note"
      className={cn("inline-flex animate-pop items-end gap-1.5 [animation-delay:.3s]", className)}
    >
      <Mascot mood={mood} size={size} className="drop-shadow-[0_8px_10px_rgba(12,10,9,.18)]" />
      <div
        className={cn(
          "relative mb-5 flex max-w-[280px] flex-col gap-2 rounded-2xl rounded-bl-sm bg-night px-3.5 py-2.5",
          "text-sm font-medium tracking-[-0.01em] text-on-night shadow-[0_12px_26px_-12px_rgba(12,10,9,.5)]",
          "[&_b]:font-semibold [&_b]:text-[#ff8a3d]",
        )}
      >
        <div>{children}</div>
        {action}
      </div>
    </div>
  );
}
