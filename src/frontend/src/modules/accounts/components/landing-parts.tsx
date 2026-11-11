import type { CSSProperties } from "react";

/** "left: 10px; top: 4px" -> { left: "10px", top: "4px" }. The demo script builds styles as text. */
export function css(text: string): CSSProperties {
  const style: Record<string, string> = {};
  for (const decl of text.split(";")) {
    const i = decl.indexOf(":");
    if (i < 0) continue;
    const key = decl.slice(0, i).trim();
    if (!key) continue;
    const prop = key.startsWith("--")
      ? key
      : key.replace(/-([a-z])/g, (_, c: string) => c.toUpperCase());
    style[prop] = decl.slice(i + 1).trim();
  }
  return style as CSSProperties;
}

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

export type StackMood = `s-${(typeof POSES)[number][0]}`;

/**
 * Every pose stacked; the `s-<mood>` class shows one and cross-fades on change (landing.css).
 * Used by the landing page only; elsewhere use <Mascot> from shared/ui.
 */
export function StackFox({ mood, fh }: { mood: StackMood; fh: number }) {
  return (
    <span
      className={`fox ${mood}`}
      style={{ "--fh": `${fh}px` } as CSSProperties}
      role="img"
      aria-label="AgentForge fox"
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

/** Small AgentForge mark used as the assistant avatar in the demo chat. */
export function Tav() {
  return (
    <span className="tav" aria-hidden="true">
      <svg width="16" height="16" viewBox="0 0 20 20">
        <rect x="0" y="0" width="9" height="9" rx="2" fill="#fff" />
        <rect x="11" y="0" width="9" height="9" rx="2" fill="#fff" />
        <rect x="0" y="11" width="9" height="9" rx="2" fill="#fff" opacity=".55" />
        <rect x="11" y="11" width="9" height="9" rx="2" fill="#fff" />
      </svg>
    </span>
  );
}
