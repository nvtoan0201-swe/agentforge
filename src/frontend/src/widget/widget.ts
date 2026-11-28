// Entry of dist/widget.js, the website widget for hosted agents (frontend-architecture.md,
// Section 3.1). Built separately from the app, without React, imports, or API calls.
(() => {
  const ROOT_ID = "af-widget-root";
  const BUTTON_ID = "af-widget-button";
  const PANEL_ID = "af-widget-panel";
  const FRAME_ID = "af-widget-frame";
  const SVG_NS = "http://www.w3.org/2000/svg";

  function resolveScriptElement(): HTMLScriptElement | null {
    if (document.currentScript instanceof HTMLScriptElement) {
      return document.currentScript;
    }
    return document.querySelector<HTMLScriptElement>("script[data-agent]");
  }

  function resolveAppOrigin(script: HTMLScriptElement): string {
    const rawSrc = script.getAttribute("src");
    if (!rawSrc) {
      return window.location.origin;
    }
    try {
      return new URL(rawSrc, window.location.href).origin;
    } catch {
      return window.location.origin;
    }
  }

  function createIcon(kind: "chat" | "close"): SVGSVGElement {
    const svg = document.createElementNS(SVG_NS, "svg");
    svg.setAttribute("width", "24");
    svg.setAttribute("height", "24");
    svg.setAttribute("viewBox", "0 0 24 24");
    svg.setAttribute("fill", "none");
    svg.setAttribute("stroke", "currentColor");
    svg.setAttribute("stroke-width", "2");
    svg.setAttribute("stroke-linecap", "round");
    svg.setAttribute("stroke-linejoin", "round");
    svg.setAttribute("aria-hidden", "true");

    if (kind === "chat") {
      const path = document.createElementNS(SVG_NS, "path");
      path.setAttribute("d", "M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z");
      svg.appendChild(path);
      return svg;
    }

    const line1 = document.createElementNS(SVG_NS, "path");
    line1.setAttribute("d", "M18 6 6 18");
    const line2 = document.createElementNS(SVG_NS, "path");
    line2.setAttribute("d", "m6 6 12 12");
    svg.appendChild(line1);
    svg.appendChild(line2);
    return svg;
  }

  function mountWidget(publicKey: string, appOrigin: string): void {
    if (!document.body || document.getElementById(ROOT_ID)) {
      return;
    }

    const iframeUrl = `${appOrigin}/a/${encodeURIComponent(publicKey)}?embed=1&origin=${encodeURIComponent(window.location.origin)}`;

    const root = document.createElement("div");
    root.id = ROOT_ID;
    root.style.cssText =
      "all:initial;position:fixed;right:24px;bottom:24px;z-index:2147483647;font-family:system-ui,-apple-system,sans-serif;";

    const button = document.createElement("button");
    button.id = BUTTON_ID;
    button.type = "button";
    button.setAttribute("aria-label", "Open chat");
    button.setAttribute("aria-expanded", "false");
    button.style.cssText =
      "width:60px;height:60px;border-radius:9999px;border:0;padding:0;margin:0;background:#7c2d12;color:#ffffff;cursor:pointer;display:flex;align-items:center;justify-content:center;box-shadow:0 14px 30px -8px rgba(124,45,18,0.6);";
    button.appendChild(createIcon("chat"));

    let panel: HTMLDivElement | null = null;

    function setOpen(nextOpen: boolean): void {
      if (nextOpen && !panel) {
        panel = document.createElement("div");
        panel.id = PANEL_ID;
        panel.style.cssText =
          "position:fixed;right:24px;bottom:96px;z-index:2147483647;width:380px;max-width:calc(100vw - 32px);height:560px;max-height:calc(100vh - 120px);border-radius:22px;overflow:hidden;background:#ffffff;box-shadow:0 30px 70px -20px rgba(12,10,9,0.45);";

        const iframe = document.createElement("iframe");
        iframe.id = FRAME_ID;
        iframe.title = "AgentForge chat";
        iframe.src = iframeUrl;
        iframe.style.cssText = "width:100%;height:100%;border:0;display:block;";

        panel.appendChild(iframe);
        root.appendChild(panel);
        button.setAttribute("aria-expanded", "true");
        button.setAttribute("aria-label", "Close chat");
        button.replaceChildren(createIcon("close"));
        return;
      }

      if (!nextOpen && panel) {
        panel.remove();
        panel = null;
        button.setAttribute("aria-expanded", "false");
        button.setAttribute("aria-label", "Open chat");
        button.replaceChildren(createIcon("chat"));
      }
    }

    button.addEventListener("click", () => {
      setOpen(panel === null);
    });

    window.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && panel !== null) {
        setOpen(false);
        button.focus();
      }
    });

    root.appendChild(button);
    document.body.appendChild(root);
  }

  const script = resolveScriptElement();
  const publicKey = script?.getAttribute("data-agent")?.trim() ?? "";
  if (!script || !publicKey) {
    return;
  }

  const appOrigin = resolveAppOrigin(script);
  if (document.readyState === "loading") {
    document.addEventListener(
      "DOMContentLoaded",
      () => {
        mountWidget(publicKey, appOrigin);
      },
      { once: true },
    );
  } else {
    mountWidget(publicKey, appOrigin);
  }
})();

export {};
