import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

describe("widget.ts", () => {
  beforeEach(() => {
    document.head.innerHTML = "";
    document.body.innerHTML = "";
    vi.resetModules();
  });

  afterEach(() => {
    document.head.innerHTML = "";
    document.body.innerHTML = "";
  });

  it("mounts one round bottom-right button, toggles the embed iframe, and makes no network request", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch");

    const script = document.createElement("script");
    script.src = "https://app.agentforge.test/widget.js";
    script.setAttribute("data-agent", "agt_demo123");
    document.body.appendChild(script);

    await import("@/widget/widget");

    const button = screen.getByRole("button", { name: "Open chat" });
    expect(button).toHaveStyle({
      width: "60px",
      height: "60px",
      borderRadius: "9999px",
    });
    expect(document.getElementById("af-widget-root")).toHaveStyle({
      position: "fixed",
      right: "24px",
      bottom: "24px",
    });
    expect(document.querySelector("iframe")).toBeNull();

    const user = userEvent.setup();
    await user.click(button);

    const iframe = document.querySelector("iframe");
    expect(iframe).not.toBeNull();
    expect(iframe?.getAttribute("src")).toBe(
      `https://app.agentforge.test/a/agt_demo123?embed=1&origin=${encodeURIComponent(window.location.origin)}`,
    );
    expect(screen.getByRole("button", { name: "Close chat" })).toHaveAttribute(
      "aria-expanded",
      "true",
    );

    await user.click(screen.getByRole("button", { name: "Close chat" }));

    expect(document.querySelector("iframe")).toBeNull();
    expect(screen.getByRole("button", { name: "Open chat" })).toHaveAttribute(
      "aria-expanded",
      "false",
    );
    expect(fetchSpy).not.toHaveBeenCalled();
  });

  it("does nothing when data-agent is missing", async () => {
    const script = document.createElement("script");
    script.src = "https://app.agentforge.test/widget.js";
    document.body.appendChild(script);

    await import("@/widget/widget");

    expect(document.getElementById("af-widget-root")).toBeNull();
    expect(screen.queryByRole("button")).toBeNull();
  });
});
