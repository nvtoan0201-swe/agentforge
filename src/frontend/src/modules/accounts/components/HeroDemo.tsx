import { Fragment, useEffect, useRef, useState } from "react";

import { css, StackFox, Tav, type StackMood } from "./landing-parts";

/**
 * Scripted product demo on the landing page, ported from the "Demo" design board.
 * A 28.7 s loop in four chapters: describe the need (chat with follow-up questions),
 * hire a builder, try the agent, pay. The fox follows the cursor. Visual only; no API calls.
 */

const T = 28700;
const CHAPTERS = [
  ["Describe", 0, 12600],
  ["Hire", 12600, 17400],
  ["Try it", 17400, 22900],
  ["Get paid", 22900, 28700],
] as const;

type Point = [number, number];
type Key = [number, number, number];

const IN: Point = [254, 437];
const SD: Point = [579, 437];
const O1: Point = [291, 369];
const PB: Point = [177, 367];
const KEYS: Key[] = [
  ...([
    [0, 900, 440],
    [300, 900, 440],
    [800, ...IN],
    [4000, 300, 437],
    [4300, ...SD],
    [4500, ...SD],
    [6200, ...O1],
    [6700, ...O1],
    [7900, ...IN],
    [8100, ...IN],
    [9600, 300, 437],
    [9900, ...SD],
    [10900, ...SD],
    [11500, ...PB],
    [12500, ...PB],
  ] as Key[]),
  ...(
    [
      [7600, 560, 450],
      [8300, 200, 220],
      [9300, 210, 230],
      [9900, 200, 375],
      [11800, 200, 375],
      [12300, 600, 300],
      [12800, 300, 445],
      [14500, 560, 445],
      [14900, 1004, 445],
      [17500, 1004, 445],
      [18200, 546, 428],
      [23500, 546, 428],
    ] as Key[]
  ).map((k): Key => [k[0] + 5200, k[1], k[2]]),
];
const CLICKS = [800, 4300, 6500, 8000, 9900, 11800, 15150, 18000, 20100, 23800];

function ease(x: number): number {
  return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
}

function cursorAt(t: number): Point {
  let prev: Key | undefined;
  for (const key of KEYS) {
    if (prev && t >= prev[0] && t <= key[0]) {
      const p = ease((t - prev[0]) / Math.max(1, key[0] - prev[0]));
      return [prev[1] + (key[1] - prev[1]) * p, prev[2] + (key[2] - prev[2]) * p];
    }
    prev = key;
  }
  return prev ? [prev[1], prev[2]] : [0, 0];
}

function money(cents: number): string {
  return (
    "$" +
    (cents / 100).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 })
  );
}

function typed(text: string, t: number, start: number, ms: number): string {
  if (t < start) return "";
  return text.slice(0, Math.min(text.length, Math.floor((t - start) / ms)));
}

function tail(s: string, n: number): string {
  return s.length > n ? "…" + s.slice(s.length - n) : s;
}

interface Clock {
  t: number;
  playing: boolean;
  tx: number;
  ty: number;
  vx: number;
}

function prefersReducedMotion(): boolean {
  return (
    typeof window !== "undefined" &&
    typeof window.matchMedia === "function" &&
    window.matchMedia("(prefers-reduced-motion: reduce)").matches
  );
}

function useClock() {
  const [clock, setClock] = useState<Clock>(() =>
    prefersReducedMotion()
      ? { t: 11000, playing: false, tx: 900, ty: 420, vx: 0 }
      : { t: 0, playing: true, tx: 900, ty: 420, vx: 0 },
  );

  useEffect(() => {
    let last = Date.now();
    const timer = window.setInterval(() => {
      const now = Date.now();
      const dt = Math.min(80, now - last);
      last = now;
      setClock((c) => {
        let t = c.t;
        if (c.playing) {
          t += dt;
          if (t >= T) t = 0;
        }
        const [cx, cy] = cursorAt(t);
        const gx = cx + (cx > 840 ? -84 : 34);
        const gy = Math.min(cy + 22, 428);
        const nx = c.tx + (gx - c.tx) * 0.09;
        const ny = c.ty + (gy - c.ty) * 0.09;
        return { ...c, t, tx: nx, ty: ny, vx: nx - c.tx };
      });
    }, 40);
    return () => window.clearInterval(timer);
  }, []);

  return [clock, setClock] as const;
}

function useDemo() {
  const [clock, setClock] = useClock();
  const { t, playing, tx, ty, vx } = clock;
  const u = t - 1800;
  const rc = CLICKS.find((c) => t >= c && t < c + 550);
  const cp = cursorAt(rc ?? t);
  const pressed = (c: number) => (t >= c && t < c + 160 ? "press" : "");
  const pA = t < 12600;
  const pB = t >= 12600 && t < 17400;
  const pC = t >= 17400 && t < 22900;
  const pD = t >= 22900;
  const typing1 =
    t < 4300
      ? typed("Answer questions about opening hours, cake orders and delivery areas.", t, 1000, 40)
      : "";
  const typing2 = t >= 8000 && t < 9900 ? typed("Yes, but only orders over $50.", t, 8200, 45) : "";
  const typedA = tail(typing1 || typing2, 46);
  const asking = (t >= 5400 && t < 6500) || (t >= 7400 && t < 9900);
  const typedC = u < 18300 ? typed("Do you deliver to District 7?", u, 16400, 55) : "";
  const answer = typed(
    "Yes. We deliver to District 7 every day, 9:00 to 18:00. Orders over $30 ship free.",
    u,
    19400,
    18,
  );
  const raw = pD ? Math.min(1, Math.max(0, (u - 22100) / 1600)) : 0;
  const p = 1 - Math.pow(1 - raw, 3);
  const held = money(Math.round(135000 * p));
  const paid = raw >= 1;

  let mood: StackMood = "s-idle";
  if (pA)
    mood =
      t >= 10800
        ? "s-happy"
        : (t >= 4400 && t < 5400) || (t >= 6600 && t < 7400) || (t >= 9950 && t < 10800)
          ? "s-thinking"
          : (t > 1000 && t < 4300) || (t >= 8000 && t < 9900)
            ? "s-waiting"
            : "s-idle";
  if (pB) mood = u >= 13350 && u < 14800 ? "s-happy" : "s-waiting";
  if (pC) mood = u >= 18300 && u < 19400 ? "s-thinking" : u >= 19400 ? "s-happy" : "s-idle";
  if (pD) mood = paid ? "s-happy" : raw > 0 ? "s-building" : "s-waiting";

  const tilt = Math.max(-14, Math.min(14, vx * 2.2));
  const [curX, curY] = cursorAt(t);

  return {
    url: pA
      ? "agentforge.app/requests/new"
      : pB
        ? "agentforge.app/requests/rq-2041/proposals"
        : pC
          ? "agentforge.app/projects/af-128/try"
          : "agentforge.app/projects/af-128/payment",
    pA,
    pB,
    pC,
    pD,
    stepLabel:
      t < 4350 ? "Step 1 of 3" : t < 6600 ? "Step 2 of 3" : t < 10800 ? "Step 3 of 3" : "Done",
    m1: t >= 4350,
    d1: t >= 4500 && t < 5400,
    q1: t >= 5400,
    o1a: t >= 6500 ? "dim" : "",
    o1b: (t >= 6200 && t < 6500 ? "hov " : "") + pressed(6500) + (t >= 6500 ? " sel" : ""),
    o1c: t >= 6500 ? "dim" : "",
    m2: t >= 6600,
    d2: t >= 6700 && t < 7400,
    q2: t >= 7400,
    o2a: t >= 9950 ? "dim" : "",
    o2b: t >= 9950 ? "dim" : "",
    m3: t >= 9950,
    d3: t >= 10050 && t < 10800,
    q3: t >= 10800,
    typedA,
    caretA: (t >= 800 && t < 4300) || (t >= 8000 && t < 9900),
    phA: !typedA,
    phText: asking
      ? "Pick an answer or type your own…"
      : t >= 10800
        ? "Ask for a change…"
        : "Describe it in your own words…",
    inFocusA: (t >= 800 && t < 4400) || (t >= 8000 && t < 10000) ? "focus" : "",
    sendA: (typedA ? "on " : "") + pressed(4300) + " " + pressed(9900),
    btnA: (t > 11300 && t < 11900 ? "hov " : "") + pressed(11800),
    pubLabel: t >= 11800 ? "Published" : "Publish request",
    drafting: t >= 4400 && t < 10800,
    drafted: t >= 10800,
    briefIdle: t < 4400,
    sec1: t >= 5000,
    sec2: t >= 5600,
    sec3: t >= 6800,
    sec4: t >= 10200,
    toastA: t >= 11900 && t < 12600,
    c1: (u >= 11700 && u < 13350 ? "hov" : "") + (u >= 13350 ? " sel" : ""),
    btnB: (u > 13100 && u < 13500 ? "hov " : "") + pressed(15150),
    hireLabel: u >= 13350 ? "Hired" : "Hire Minh",
    toastB: u >= 13500 && pB,
    typedC,
    caretC: u >= 16200 && u < 18300,
    phC: u < 16400,
    inFocus: u >= 16200 && u < 18400 ? "focus" : "",
    btnC: (u > 18100 && u < 18500 ? "hov " : "") + pressed(20100),
    msgU: u >= 18350,
    typingC: u >= 18500 && u < 19400,
    msgA: u >= 19400,
    answer,
    srcC: u >= 20400,
    paid,
    notPaid: !paid,
    payWhole: held.slice(0, -3),
    payCents: held.slice(-3),
    payFill: "width: " + (p * 100).toFixed(1) + "%",
    payIn: paid ? "Paid in full" : raw > 0 ? "Sending…" : "$1,500 on hold",
    btnD: (u > 21700 && u < 22200 ? "hov " : "") + pressed(23800),
    payLabel: paid
      ? "Paid · agent is live"
      : raw > 0
        ? "Sending payment…"
        : "Approve and pay $1,500",
    ripple: rc !== undefined,
    rippleStyle: "left: " + cp[0].toFixed(0) + "px; top: " + cp[1].toFixed(0) + "px",
    cursorStyle: "transform: translate(" + curX.toFixed(1) + "px," + curY.toFixed(1) + "px)",
    tiloStyle: "transform: translate(" + tx.toFixed(1) + "px," + (ty - 20).toFixed(1) + "px)",
    tiloTilt: "transform: rotate(" + tilt.toFixed(1) + "deg)",
    mood,
    playing,
    paused: !playing,
    playLabel: playing ? "Pause demo" : "Play demo",
    toggle: () => setClock((c) => ({ ...c, playing: !c.playing })),
    chapters: CHAPTERS.map(([name, from, to]) => ({
      name,
      cls: t >= from && t < to ? "on" : "",
      fill:
        "width: " + Math.max(0, Math.min(100, ((t - from) / (to - from)) * 100)).toFixed(1) + "%",
      go: () => setClock((c) => ({ ...c, t: from })),
    })),
  };
}

function DemoView() {
  const v = useDemo();
  return (
    <div
      className="dm"
      aria-label="Product demo: posting a request, hiring a builder, trying the agent and paying"
    >
      <div className="bar">
        <i></i>
        <i></i>
        <i></i>
        <span className="url">{v.url}</span>
        <span className="rec">
          <b></b>Live demo
        </span>
      </div>
      <div className="screen">
        {v.pA && (
          <>
            <div className="pg">
              <div
                className="ab panel chatp"
                style={{ left: "40px", top: "24px", width: "580px", height: "452px" }}
              >
                <div className="chat-h">
                  <Tav />
                  <span className="chat-n">New request</span>
                  <span className="bdg b-wait">{v.stepLabel}</span>
                </div>
                <div className="msgs">
                  <div className="row-a">
                    <Tav />
                    <div className="cb a">Hi! What should your agent do for your business?</div>
                  </div>
                  {v.m1 && (
                    <>
                      <div className="cb u">
                        Answer questions about opening hours, cake orders and delivery areas.
                      </div>
                    </>
                  )}
                  {v.d1 && (
                    <>
                      <div className="row-a">
                        <Tav />
                        <div className="dots">
                          <i></i>
                          <i></i>
                          <i></i>
                        </div>
                      </div>
                    </>
                  )}
                  {v.q1 && (
                    <>
                      <div className="row-a">
                        <Tav />
                        <div className="cb a">
                          Got it. Which districts do you deliver to?
                          <div className="opts">
                            <span className={`opt ${v.o1a}`}>All of the city</span>
                            <span className={`opt ${v.o1b}`} id="o1b">
                              <svg
                                width="13"
                                height="13"
                                viewBox="0 0 24 24"
                                fill="none"
                                stroke="currentColor"
                                strokeWidth="3.2"
                                strokeLinecap="round"
                                strokeLinejoin="round"
                                aria-hidden="true"
                              >
                                <path d="M5 12.5l4.5 4.5L19 7.5" />
                              </svg>
                              District 1, 3 and 7
                            </span>
                            <span className={`opt ${v.o1c}`}>Only District 1</span>
                          </div>
                        </div>
                      </div>
                    </>
                  )}
                  {v.m2 && (
                    <>
                      <div className="cb u">District 1, 3 and 7</div>
                    </>
                  )}
                  {v.d2 && (
                    <>
                      <div className="row-a">
                        <Tav />
                        <div className="dots">
                          <i></i>
                          <i></i>
                          <i></i>
                        </div>
                      </div>
                    </>
                  )}
                  {v.q2 && (
                    <>
                      <div className="row-a">
                        <Tav />
                        <div className="cb a">
                          Should custom cake orders go to you?
                          <div className="opts">
                            <span className={`opt ${v.o2a}`}>Yes, send them to Lan</span>
                            <span className={`opt ${v.o2b}`}>No, the agent handles them</span>
                          </div>
                        </div>
                      </div>
                    </>
                  )}
                  {v.m3 && (
                    <>
                      <div className="cb u">Yes, but only orders over $50.</div>
                    </>
                  )}
                  {v.d3 && (
                    <>
                      <div className="row-a">
                        <Tav />
                        <div className="dots">
                          <i></i>
                          <i></i>
                          <i></i>
                        </div>
                      </div>
                    </>
                  )}
                  {v.q3 && (
                    <>
                      <div className="row-a">
                        <Tav />
                        <div className="cb a">
                          Your brief is ready.
                          <div className="opts">
                            <span
                              className={`btn btn-o ${v.btnA}`}
                              id="pub"
                              style={{ height: "38px", padding: "0 16px", fontSize: "14px" }}
                            >
                              {v.pubLabel}
                            </span>
                            <span className="opt">Edit brief</span>
                          </div>
                        </div>
                      </div>
                    </>
                  )}
                </div>
                <div className={`cin ${v.inFocusA}`}>
                  <span className="cin-t">
                    {v.typedA}
                    {v.caretA && (
                      <>
                        <i className="caret"></i>
                      </>
                    )}
                    {v.phA && (
                      <>
                        <span className="ph">{v.phText}</span>
                      </>
                    )}
                  </span>
                  <span className={`cin-s ${v.sendA}`} id="sendA">
                    <svg
                      width="18"
                      height="18"
                      viewBox="0 0 24 24"
                      fill="none"
                      stroke="currentColor"
                      strokeWidth="2.4"
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      aria-hidden="true"
                    >
                      <path d="M5 12h14" />
                      <path d="m13 6 6 6-6 6" />
                    </svg>
                  </span>
                </div>
              </div>
              <div
                className="ab panel"
                style={{
                  left: "644px",
                  top: "24px",
                  width: "408px",
                  height: "452px",
                  padding: "20px 22px",
                  display: "flex",
                  flexDirection: "column",
                  gap: "16px",
                }}
              >
                <div
                  style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}
                >
                  <span style={{ fontSize: "17px", fontWeight: "600", letterSpacing: "-.02em" }}>
                    Brief
                  </span>
                  {v.drafting && (
                    <>
                      <span className="bdg b-hold">
                        <i className="spin"></i>Drafting
                      </span>
                    </>
                  )}
                  {v.drafted && (
                    <>
                      <span className="bdg b-ok">Ready to publish</span>
                    </>
                  )}
                  {v.briefIdle && (
                    <>
                      <span className="bdg b-wait">Waiting for you</span>
                    </>
                  )}
                </div>
                {v.sec1 && (
                  <>
                    <div className="sec">
                      <b>Goal</b>
                      <p>Answer questions about hours, cake orders and delivery.</p>
                    </div>
                  </>
                )}
                {v.sec2 && (
                  <>
                    <div className="sec">
                      <b>Must do</b>
                      <div>
                        <span className="tg">Menu prices only</span>
                        <span className="tg">Vietnamese + English</span>
                      </div>
                    </div>
                  </>
                )}
                {v.sec3 && (
                  <>
                    <div className="sec">
                      <b>Delivery</b>
                      <p>District 1, 3 and 7</p>
                    </div>
                  </>
                )}
                {v.sec4 && (
                  <>
                    <div className="sec">
                      <b>Custom cakes</b>
                      <p>Hand off to Lan when the order is over $50</p>
                    </div>
                  </>
                )}
              </div>
              {v.toastA && (
                <>
                  <div className="toast">
                    <span className="bdg b-ok" style={{ height: "22px" }}>
                      Live
                    </span>
                    Request published. Builders are on it.
                  </div>
                </>
              )}
            </div>
          </>
        )}

        {v.pB && (
          <>
            <div className="pg">
              <div className="ab crumb" style={{ left: "40px", top: "30px" }}>
                Lan’s Bakery support bot
              </div>
              <div className="ab h" style={{ left: "40px", top: "52px" }}>
                3 builders want this job
              </div>
              <div
                className={`ab panel pc ${v.c1}`}
                style={{ left: "40px", top: "108px", width: "320px", height: "300px" }}
              >
                <div style={{ display: "flex", gap: "12px", alignItems: "center" }}>
                  <span className="pav" style={{ background: "#c2410c" }}>
                    MQ
                  </span>
                  <div>
                    <div style={{ fontSize: "16px", fontWeight: "600" }}>Minh Q.</div>
                    <span className="stars">★★★★★</span>
                  </div>
                </div>
                <div className="price">$1,350</div>
                <div className="kv">
                  <span>Delivery</span>
                  <span>6 days</span>
                </div>
                <div className="kv">
                  <span>Skills matched</span>
                  <span>4 of 4</span>
                </div>
                <div
                  className={`btn btn-o ${v.btnB}`}
                  style={{ height: "44px", marginTop: "auto" }}
                >
                  {v.hireLabel}
                </div>
              </div>
              <div
                className="ab panel pc"
                style={{
                  left: "386px",
                  top: "108px",
                  width: "320px",
                  height: "300px",
                  animation: "pop .45s var(--ease) .1s both",
                }}
              >
                <div style={{ display: "flex", gap: "12px", alignItems: "center" }}>
                  <span className="pav" style={{ background: "#0c0a09" }}>
                    TH
                  </span>
                  <div>
                    <div style={{ fontSize: "16px", fontWeight: "600" }}>Thu H.</div>
                    <span className="stars">★★★★☆</span>
                  </div>
                </div>
                <div className="price">$1,500</div>
                <div className="kv">
                  <span>Delivery</span>
                  <span>4 days</span>
                </div>
                <div className="kv">
                  <span>Skills matched</span>
                  <span>3 of 4</span>
                </div>
                <div
                  className="btn btn-d"
                  style={{ height: "44px", marginTop: "auto", opacity: ".9" }}
                >
                  Hire Thu
                </div>
              </div>
              <div
                className="ab panel pc"
                style={{
                  left: "732px",
                  top: "108px",
                  width: "320px",
                  height: "300px",
                  animation: "pop .45s var(--ease) .2s both",
                }}
              >
                <div style={{ display: "flex", gap: "12px", alignItems: "center" }}>
                  <span className="pav" style={{ background: "#0f766e" }}>
                    KD
                  </span>
                  <div>
                    <div style={{ fontSize: "16px", fontWeight: "600" }}>Khang D.</div>
                    <span className="stars">★★★★☆</span>
                  </div>
                </div>
                <div className="price">$1,200</div>
                <div className="kv">
                  <span>Delivery</span>
                  <span>9 days</span>
                </div>
                <div className="kv">
                  <span>Skills matched</span>
                  <span>3 of 4</span>
                </div>
                <div
                  className="btn btn-d"
                  style={{ height: "44px", marginTop: "auto", opacity: ".9" }}
                >
                  Hire Khang
                </div>
              </div>
              {v.toastB && (
                <>
                  <div className="toast">
                    <span className="bdg b-hold" style={{ height: "22px" }}>
                      On hold
                    </span>
                    Minh is hired. $1,350 is safe until you approve.
                  </div>
                </>
              )}
            </div>
          </>
        )}

        {v.pC && (
          <>
            <div className="pg">
              <div
                className="ab"
                style={{
                  left: "40px",
                  top: "26px",
                  right: "40px",
                  display: "flex",
                  alignItems: "center",
                  gap: "12px",
                  paddingBottom: "14px",
                  borderBottom: "1px solid #e7e5e4",
                }}
              >
                <span style={{ fontSize: "18px", fontWeight: "600", letterSpacing: "-.02em" }}>
                  Try your agent
                </span>
                <span className="bdg b-wait">Version 3</span>
              </div>
              <div
                className="ab"
                style={{
                  left: "40px",
                  right: "40px",
                  top: "90px",
                  bottom: "96px",
                  display: "flex",
                  flexDirection: "column",
                  justifyContent: "flex-end",
                  gap: "12px",
                }}
              >
                {v.msgU && (
                  <>
                    <div className="cb u">Do you deliver to District 7?</div>
                  </>
                )}
                {v.typingC && (
                  <>
                    <div className="dots">
                      <i></i>
                      <i></i>
                      <i></i>
                    </div>
                  </>
                )}
                {v.msgA && (
                  <>
                    <div className="cb a">{v.answer}</div>
                  </>
                )}
                {v.srcC && (
                  <>
                    <div className="src">delivery-faq.docx · Areas</div>
                  </>
                )}
              </div>
              <div
                className={`ab inp ${v.inFocus}`}
                style={{ left: "40px", top: "420px", width: "900px", height: "50px" }}
              >
                <span>{v.typedC}</span>
                {v.caretC && (
                  <>
                    <i className="caret"></i>
                  </>
                )}
                {v.phC && (
                  <>
                    <span className="ph">Ask what your customers would ask…</span>
                  </>
                )}
              </div>
              <div
                className={`ab btn btn-o ${v.btnC}`}
                style={{ left: "956px", top: "420px", width: "96px", height: "50px" }}
              >
                Send
              </div>
            </div>
          </>
        )}

        {v.pD && (
          <>
            <div className="pg">
              <div
                className="ab panel"
                style={{
                  left: "296px",
                  top: "40px",
                  width: "500px",
                  height: "420px",
                  padding: "30px",
                  display: "flex",
                  flexDirection: "column",
                  gap: "22px",
                }}
              >
                <div
                  style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}
                >
                  <span style={{ fontSize: "17px", fontWeight: "600" }}>Payment</span>
                  {v.paid && (
                    <>
                      <span className="bdg b-ok">Paid</span>
                    </>
                  )}
                  {v.notPaid && (
                    <>
                      <span className="bdg b-hold">On hold</span>
                    </>
                  )}
                </div>
                <div className="amt">
                  {v.payWhole}
                  <span>{v.payCents}</span>
                </div>
                <div className="track">
                  <i style={css(v.payFill)}></i>
                </div>
                <div
                  style={{ display: "flex", alignItems: "center", gap: "10px", fontSize: "15px" }}
                >
                  <span
                    className="pav"
                    style={{
                      background: "#c2410c",
                      width: "28px",
                      height: "28px",
                      fontSize: "10px",
                    }}
                  >
                    MQ
                  </span>
                  <b>Minh Q.</b>
                  <span
                    style={{
                      marginLeft: "auto",
                      fontSize: "22px",
                      fontWeight: "650",
                      letterSpacing: "-.03em",
                      color: "#0f766e",
                    }}
                  >
                    {v.payIn}
                  </span>
                </div>
                <div
                  className={`btn btn-t ${v.btnD}`}
                  style={{ height: "52px", marginTop: "auto" }}
                >
                  {v.payLabel}
                </div>
              </div>
            </div>
          </>
        )}

        {v.ripple && (
          <>
            <span className="ripple" style={css(v.rippleStyle)}></span>
          </>
        )}
        <div className="tf" style={css(v.tiloStyle)} aria-hidden="true">
          <div className="tf-in" style={css(v.tiloTilt)}>
            <StackFox mood={v.mood} fh={83} />
          </div>
        </div>
        <div className="cursor" style={css(v.cursorStyle)} aria-hidden="true">
          <svg width="22" height="22" viewBox="0 0 24 24" aria-hidden="true">
            <path
              d="M5 3l14 8-6.5 1.5L10 19z"
              fill="#0c0a09"
              stroke="#fff"
              strokeWidth="1.6"
              strokeLinejoin="round"
            />
          </svg>
        </div>
      </div>
      <div className="ctrl">
        <button className="play" type="button" onClick={v.toggle} aria-label={v.playLabel}>
          {v.playing && (
            <>
              <svg
                width="16"
                height="16"
                viewBox="0 0 24 24"
                fill="currentColor"
                aria-hidden="true"
              >
                <rect x="6" y="5" width="4" height="14" rx="1.2" />
                <rect x="14" y="5" width="4" height="14" rx="1.2" />
              </svg>
            </>
          )}
          {v.paused && (
            <>
              <svg
                width="16"
                height="16"
                viewBox="0 0 24 24"
                fill="currentColor"
                aria-hidden="true"
              >
                <path d="M8 5.5v13a1 1 0 0 0 1.5.86l10.5-6.5a1 1 0 0 0 0-1.72L9.5 4.64A1 1 0 0 0 8 5.5z" />
              </svg>
            </>
          )}
        </button>
        {v.chapters.map((c) => (
          <Fragment key={c.name}>
            <button className={`chap ${c.cls}`} type="button" onClick={c.go}>
              <span className="chap-t">{c.name}</span>
              <span className="chap-bar">
                <i style={css(c.fill)}></i>
              </span>
            </button>
          </Fragment>
        ))}
      </div>
    </div>
  );
}

/** The demo is laid out at 1120px; on narrower screens it scales down to fit. */
export function HeroDemo() {
  const slot = useRef<HTMLDivElement>(null);
  const inner = useRef<HTMLDivElement>(null);
  const [fit, setFit] = useState({ scale: 1, height: 0 });

  useEffect(() => {
    const el = slot.current;
    if (!el || typeof ResizeObserver === "undefined") return;
    const ro = new ResizeObserver(() => {
      const scale = Math.min(1, el.clientWidth / 1120);
      setFit({ scale, height: (inner.current?.offsetHeight ?? 0) * scale });
    });
    ro.observe(el);
    return () => ro.disconnect();
  }, []);

  const scaled = fit.scale < 1;
  return (
    <div ref={slot} style={scaled ? { height: fit.height, overflow: "hidden" } : undefined}>
      <div
        ref={inner}
        style={scaled ? { transform: `scale(${fit.scale})`, transformOrigin: "0 0" } : undefined}
      >
        <DemoView />
      </div>
    </div>
  );
}
