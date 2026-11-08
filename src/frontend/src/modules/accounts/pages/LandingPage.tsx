import { Link } from "react-router";

import { useAuth } from "@/shared/auth/AuthProvider";
import { homePathFor } from "@/shared/auth/RequireRole";

import { HeroDemo as DemoFrame } from "../components/HeroDemo";
import { StackFox } from "../components/landing-parts";
import "./landing.css";

/**
 * Public landing page, ported 1:1 from the "Main" design board. Styles live in landing.css,
 * scoped under .af-landing so they never leak into the app.
 */
export function LandingPage() {
  const { status, user } = useAuth();
  const signedIn = status === "signedIn" && user !== null;
  const primary = signedIn
    ? { to: homePathFor(user.role), label: "Go to workspace" }
    : { to: "/register", label: "Post a request" };
  const builderTo = signedIn ? homePathFor(user.role) : "/register";

  return (
    <main className="af-landing scrolly">
      <div className="af">
        <div className="hero-wrap dark">
          <div className="aurora a1"></div>
          <div className="aurora a2"></div>
          <div className="aurora a3"></div>
          <div className="grid-bg"></div>
          <div className="wrap" style={{ position: "relative" }}>
            <header className="nav">
              <Link className="brand" to="/">
                <svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true">
                  <rect x="0" y="0" width="9" height="9" rx="2" style={{ fill: "var(--forge)" }} />
                  <rect x="11" y="0" width="9" height="9" rx="2" style={{ fill: "var(--forge)" }} />
                  <rect x="0" y="11" width="9" height="9" rx="2" style={{ fill: "var(--ink)" }} />
                  <rect
                    x="11"
                    y="11"
                    width="9"
                    height="9"
                    rx="2"
                    style={{ fill: "var(--forge)" }}
                  />
                </svg>
                AgentForge
              </Link>
              <nav className="navlinks" aria-label="Main">
                <a href="#how">How it works</a>
                <a href="#builders">For builders</a>
                <a href="#pricing">Pricing</a>
              </nav>
              <div style={{ display: "flex", gap: "8px", alignItems: "center" }}>
                {!signedIn && (
                  <Link
                    className="btn btn-ghost"
                    to="/sign-in"
                    style={{ borderColor: "transparent" }}
                  >
                    Sign in
                  </Link>
                )}
                <Link className="btn btn-primary" to={primary.to}>
                  {primary.label}
                </Link>
              </div>
            </header>
            <div className="hero2" id="top">
              <a className="announce" href="#how">
                <span className="ann-new">New</span>Payments stay on hold until you approve
                <svg
                  width="14"
                  height="14"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="2"
                  strokeLinecap="round"
                  aria-hidden="true"
                >
                  <path d="m9 18 6-6-6-6" />
                </svg>
              </a>
              <h1 className="h-hero" aria-label="Hire someone to build your AI agent.">
                <span className="w" style={{ animationDelay: ".05s" }}>
                  Hire
                </span>{" "}
                <span className="w" style={{ animationDelay: ".12s" }}>
                  someone
                </span>{" "}
                <span className="w" style={{ animationDelay: ".19s" }}>
                  to
                </span>{" "}
                <span className="w" style={{ animationDelay: ".26s" }}>
                  build
                </span>{" "}
                <span className="w" style={{ animationDelay: ".33s" }}>
                  your
                </span>
                <br />
                <span className="w grad" style={{ animationDelay: ".45s" }}>
                  AI agent.
                </span>
              </h1>
              <div className="rotator w" style={{ animationDelay: ".6s" }}>
                Built for{" "}
                <span className="rot" aria-hidden="true">
                  <span className="rot-in">
                    <span>bakeries</span>
                    <span>dental clinics</span>
                    <span>tour companies</span>
                    <span>tea shops</span>
                    <span>bakeries</span>
                  </span>
                </span>
              </div>
              <div className="ctas w" style={{ animationDelay: ".72s" }}>
                <Link className="btn btn-glow" to={primary.to}>
                  {primary.label}
                  <svg
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    strokeWidth="2"
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    aria-hidden="true"
                  >
                    <path d="M5 12h14" />
                    <path d="m12 5 7 7-7 7" />
                  </svg>
                </Link>
                <a className="btn btn-glass" href="#demo">
                  <svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
                    <path d="M8 5.5v13a1 1 0 0 0 1.5.86l10.5-6.5a1 1 0 0 0 0-1.72L9.5 4.64A1 1 0 0 0 8 5.5z" />
                  </svg>
                  Watch the demo
                </a>
              </div>
            </div>

            <div className="demo-slot w" id="demo" style={{ animationDelay: ".85s" }}>
              <DemoFrame />
            </div>
          </div>

          <div className="marquee" aria-label="Built for small businesses">
            <div className="mq-track">
              <span className="mq">
                <i style={{ background: "#c2410c" }}>B</i>Bakeries
              </span>
              <span className="mq">
                <i style={{ background: "#2563eb" }}>D</i>Dental clinics
              </span>
              <span className="mq">
                <i style={{ background: "#0f766e" }}>T</i>Tour companies
              </span>
              <span className="mq">
                <i style={{ background: "#65a30d" }}>T</i>Tea shops
              </span>
              <span className="mq">
                <i style={{ background: "#db2777" }}>B</i>Boutiques
              </span>
              <span className="mq">
                <i style={{ background: "#7c3aed" }}>L</i>Language schools
              </span>
              <span className="mq">
                <i style={{ background: "#0891b2" }}>S</i>Spas
              </span>
              <span className="mq">
                <i style={{ background: "#57534e" }}>R</i>Repair shops
              </span>
              <span className="mq">
                <i style={{ background: "#b45309" }}>C</i>Cafés
              </span>
              <span className="mq">
                <i style={{ background: "#16a34a" }}>P</i>Pharmacies
              </span>
              <span className="mq">
                <i style={{ background: "#c2410c" }}>B</i>Bakeries
              </span>
              <span className="mq">
                <i style={{ background: "#2563eb" }}>D</i>Dental clinics
              </span>
              <span className="mq">
                <i style={{ background: "#0f766e" }}>T</i>Tour companies
              </span>
              <span className="mq">
                <i style={{ background: "#65a30d" }}>T</i>Tea shops
              </span>
              <span className="mq">
                <i style={{ background: "#db2777" }}>B</i>Boutiques
              </span>
              <span className="mq">
                <i style={{ background: "#7c3aed" }}>L</i>Language schools
              </span>
              <span className="mq">
                <i style={{ background: "#0891b2" }}>S</i>Spas
              </span>
              <span className="mq">
                <i style={{ background: "#57534e" }}>R</i>Repair shops
              </span>
              <span className="mq">
                <i style={{ background: "#b45309" }}>C</i>Cafés
              </span>
              <span className="mq">
                <i style={{ background: "#16a34a" }}>P</i>Pharmacies
              </span>
            </div>
          </div>
        </div>

        <section className="band flow" id="how">
          <div className="wrap">
            <div className="flow-h rv">
              <p className="eyebrow">How it works</p>
              <h2 className="h-flow">
                From an idea to a live agent <span className="gr2">in four steps.</span>
              </h2>
            </div>
            <div className="spine-wrap">
              <div className="spine" aria-hidden="true">
                <i></i>
              </div>
              <div className="fstep l">
                <div className="ftext rv">
                  <span className="fnum">01</span>
                  <h3>Describe it in plain words.</h3>
                  <p>AI asks a few follow-up questions, then writes the brief.</p>
                </div>
                <div className="fnode">
                  <span className="fdot"></span>
                </div>
                <div className="fvis rv">
                  <div className="fv fv-chat">
                    <div className="fb fb-u fl1">
                      Answer questions about hours, cakes and delivery.
                    </div>
                    <div className="fb fb-a fl2">
                      Which districts do you deliver to?
                      <div className="fopts">
                        <span className="fopt">All of the city</span>
                        <span className="fopt on">
                          <svg
                            width="14"
                            height="14"
                            viewBox="0 0 24 24"
                            fill="none"
                            stroke="currentColor"
                            strokeWidth="3"
                            strokeLinecap="round"
                            strokeLinejoin="round"
                            aria-hidden="true"
                          >
                            <path d="M5 12.5l4.5 4.5L19 7.5" />
                          </svg>
                          District 1, 3 and 7
                        </span>
                      </div>
                    </div>
                    <span className="fbadge ok fl3">
                      <svg
                        width="14"
                        height="14"
                        viewBox="0 0 24 24"
                        fill="none"
                        stroke="currentColor"
                        strokeWidth="3"
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        aria-hidden="true"
                      >
                        <path d="M5 12.5l4.5 4.5L19 7.5" />
                      </svg>
                      Brief ready
                    </span>
                  </div>
                  <div className="ffox">
                    <StackFox mood="s-thinking" fh={150} />
                  </div>
                </div>
              </div>
              <div className="fstep r">
                <div className="ftext rv">
                  <span className="fnum">02</span>
                  <h3>Builders send offers.</h3>
                  <p>Compare price, time and reviews side by side. Pick one.</p>
                </div>
                <div className="fnode">
                  <span className="fdot"></span>
                </div>
                <div className="fvis rv">
                  <div className="fv fv-cards">
                    <div className="fcard back fl2">
                      <div className="fc-h">
                        <span className="fav" style={{ background: "#0c0a09" }}>
                          TH
                        </span>
                        Thu H.
                      </div>
                      <div className="fc-p">$1,500</div>
                      <div className="fc-r">
                        <span>4 days</span>
                        <span>★ 4.7</span>
                      </div>
                    </div>
                    <div className="fcard front fl1">
                      <div className="fc-h">
                        <span className="fav" style={{ background: "#c2410c" }}>
                          MQ
                        </span>
                        Minh Q.<span className="fsel">Selected</span>
                      </div>
                      <div className="fc-p">$1,350</div>
                      <div className="fc-r">
                        <span>6 days</span>
                        <span>★ 4.9</span>
                      </div>
                    </div>
                  </div>
                  <div className="ffox">
                    <StackFox mood="s-idle" fh={150} />
                  </div>
                </div>
              </div>
              <div className="fstep l">
                <div className="ftext rv">
                  <span className="fnum">03</span>
                  <h3>Try it on your own documents.</h3>
                  <p>Ask what customers ask. Every answer shows its source.</p>
                </div>
                <div className="fnode">
                  <span className="fdot"></span>
                </div>
                <div className="fvis rv">
                  <div className="fv fv-chat">
                    <div className="fb fb-u fl1">What time do you open on Sunday?</div>
                    <div className="fb fb-a fl2">
                      We open 7:00 to 21:00 every day, Sunday included.
                    </div>
                    <span className="fbadge src fl3">
                      <svg
                        width="14"
                        height="14"
                        viewBox="0 0 24 24"
                        fill="none"
                        stroke="currentColor"
                        strokeWidth="2.2"
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        aria-hidden="true"
                      >
                        <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" />
                        <path d="M14 2v6h6" />
                      </svg>
                      menu-autumn-2026.pdf · page 1
                    </span>
                  </div>
                  <div className="ffox">
                    <StackFox mood="s-waiting" fh={140} />
                  </div>
                </div>
              </div>
              <div className="fstep r">
                <div className="ftext rv">
                  <span className="fnum">04</span>
                  <h3>Approve, and the money moves.</h3>
                  <p>Your money waits safely until you say it works. Then the agent goes live.</p>
                </div>
                <div className="fnode">
                  <span className="fdot"></span>
                </div>
                <div className="fvis rv">
                  <div className="fv fv-pay">
                    <div className="fpay-n fl1">
                      +$1,350<span>.00</span>
                    </div>
                    <div className="fpay-bar fl2">
                      <i></i>
                      <b></b>
                    </div>
                    <div className="fpay-l fl2">
                      <span>
                        <em style={{ background: "#0f766e" }}></em>Builder 90%
                      </span>
                      <span>
                        <em style={{ background: "#d6d3d1" }}></em>Fee 10%
                      </span>
                    </div>
                    <span className="fbadge live fl3">
                      <i className="pulse"></i>Agent is live
                    </span>
                  </div>
                  <div className="ffox">
                    <StackFox mood="s-happy" fh={150} />
                  </div>
                </div>
              </div>
            </div>
            <div className="fstrip rv" id="pricing">
              <div className="fs">
                <b>90%</b>
                <span>goes to the builder</span>
              </div>
              <span className="fs-arrow" aria-hidden="true">
                <svg
                  width="18"
                  height="18"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="2"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  aria-hidden="true"
                >
                  <path d="M5 12h14" />
                  <path d="m12 5 7 7-7 7" />
                </svg>
              </span>
              <div className="fs">
                <b>10%</b>
                <span>service fee</span>
              </div>
              <span className="fs-arrow" aria-hidden="true">
                <svg
                  width="18"
                  height="18"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="2"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  aria-hidden="true"
                >
                  <path d="M5 12h14" />
                  <path d="m12 5 7 7-7 7" />
                </svg>
              </span>
              <div className="fs">
                <b>2</b>
                <span>rounds of changes</span>
              </div>
              <span className="fs-arrow" aria-hidden="true">
                <svg
                  width="18"
                  height="18"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="2"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  aria-hidden="true"
                >
                  <path d="M5 12h14" />
                  <path d="m12 5 7 7-7 7" />
                </svg>
              </span>
              <div className="fs">
                <b>1 line</b>
                <span>to go live</span>
              </div>
            </div>
            <div className="fcta rv" id="builders">
              <Link className="btn btn-glow" to={primary.to}>
                {primary.label}
                <svg
                  width="18"
                  height="18"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="2"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  aria-hidden="true"
                >
                  <path d="M5 12h14" />
                  <path d="m12 5 7 7-7 7" />
                </svg>
              </Link>
              <Link className="fcta-2" to={builderTo}>
                I build agents · Find work
                <svg
                  width="18"
                  height="18"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="2"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  aria-hidden="true"
                >
                  <path d="M5 12h14" />
                  <path d="m12 5 7 7-7 7" />
                </svg>
              </Link>
            </div>
          </div>
        </section>

        <section className="band" style={{ paddingTop: "0" }}>
          <div
            className="wrap"
            style={{
              display: "grid",
              gridTemplateColumns: "repeat(auto-fit, minmax(320px, 1fr))",
              gap: "48px",
              alignItems: "center",
            }}
          >
            <div>
              <p className="eyebrow">Delivery</p>
              <h2 className="h-lg" style={{ fontSize: "32px", lineHeight: "38px" }}>
                Live on your website with one line.{" "}
                <span>Each answer is charged to your wallet.</span>
              </h2>
              <div className="code" style={{ marginTop: "28px" }}>
                <span className="k">&lt;script</span> src=
                <span className="s">"https://agentforge.app/widget.js"</span>
                {"\n        "}data-agent=<span className="s">"agt_7Kq2xP"</span> async
                <span className="k">&gt;&lt;/script&gt;</span>
              </div>
            </div>
            <div className="widget" aria-label="Widget preview on a client website">
              <div
                style={{
                  position: "absolute",
                  left: "24px",
                  top: "24px",
                  width: "214px",
                  border: "1px solid var(--line)",
                  borderRadius: "12px",
                  background: "var(--raised)",
                  boxShadow: "0 10px 30px -10px rgba(26,23,20,.2)",
                  padding: "14px 16px",
                  zIndex: "2",
                }}
              >
                <div
                  style={{
                    display: "flex",
                    justifyContent: "space-between",
                    fontSize: "12px",
                    color: "var(--muted)",
                  }}
                >
                  <span>Answers this week</span>
                  <span style={{ color: "var(--teal-ink)", fontWeight: "600" }}>+18%</span>
                </div>
                <div
                  style={{
                    fontSize: "26px",
                    lineHeight: "32px",
                    fontWeight: "600",
                    letterSpacing: "-.04em",
                  }}
                >
                  312
                </div>
                <svg
                  viewBox="0 0 300 64"
                  preserveAspectRatio="none"
                  style={{ display: "block", width: "100%", height: "40px", marginTop: "4px" }}
                  aria-hidden="true"
                >
                  <defs>
                    <linearGradient id="sp" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0" stopColor="#c2410c" stopOpacity=".22" />
                      <stop offset="1" stopColor="#c2410c" stopOpacity="0" />
                    </linearGradient>
                  </defs>
                  <path
                    fill="url(#sp)"
                    d="M0.0,32.0 C4.2,31.3 14.8,28.4 23.1,28.1 C31.4,27.8 37.8,31.4 46.2,30.4 C54.5,29.5 60.9,24.6 69.2,22.7 C77.5,20.7 84.0,19.3 92.3,19.6 C100.6,19.8 107.1,22.8 115.4,24.2 C123.7,25.6 130.2,28.6 138.5,27.3 C146.8,26.1 153.2,19.5 161.5,17.2 C169.8,15.0 176.3,14.6 184.6,14.9 C192.9,15.2 199.4,19.1 207.7,18.8 C216.0,18.5 222.5,14.9 230.8,13.3 C239.1,11.8 245.5,10.1 253.8,10.2 C262.2,10.4 268.6,13.9 276.9,14.1 C285.2,14.3 295.8,11.9 300.0,11.5 L300,64 L0,64 Z"
                  />
                  <path
                    fill="none"
                    stroke="#c2410c"
                    strokeWidth="2"
                    vectorEffect="non-scaling-stroke"
                    d="M0.0,32.0 C4.2,31.3 14.8,28.4 23.1,28.1 C31.4,27.8 37.8,31.4 46.2,30.4 C54.5,29.5 60.9,24.6 69.2,22.7 C77.5,20.7 84.0,19.3 92.3,19.6 C100.6,19.8 107.1,22.8 115.4,24.2 C123.7,25.6 130.2,28.6 138.5,27.3 C146.8,26.1 153.2,19.5 161.5,17.2 C169.8,15.0 176.3,14.6 184.6,14.9 C192.9,15.2 199.4,19.1 207.7,18.8 C216.0,18.5 222.5,14.9 230.8,13.3 C239.1,11.8 245.5,10.1 253.8,10.2 C262.2,10.4 268.6,13.9 276.9,14.1 C285.2,14.3 295.8,11.9 300.0,11.5"
                  />
                </svg>
              </div>
              <div style={{ padding: "150px 28px 28px" }}>
                <div className="page-line" style={{ width: "40%", height: "14px" }}></div>
                <div className="page-line" style={{ width: "90%" }}></div>
                <div className="page-line" style={{ width: "82%" }}></div>
                <div className="page-line" style={{ width: "70%" }}></div>
              </div>
              <div className="w-chat">
                <div style={{ fontSize: "13px", fontWeight: "600" }}>Lan’s Bakery</div>
                <div className="bubble b-user" style={{ fontSize: "13px" }}>
                  Is the matcha cake in stock?
                </div>
                <div className="bubble b-agent" style={{ fontSize: "13px" }}>
                  Yes, until 18:00 today.
                </div>
              </div>
              <div className="w-btn" aria-hidden="true">
                <svg
                  width="22"
                  height="22"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="2"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                >
                  <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" />
                </svg>
              </div>
            </div>
          </div>
        </section>

        <div className="final dark">
          <div
            className="aurora a1"
            style={{ top: "auto", bottom: "-300px", left: "-120px" }}
          ></div>
          <div className="aurora a2" style={{ top: "-260px", right: "-160px", left: "auto" }}></div>
          <div className="grid-bg"></div>
          <div className="wrap final-in">
            <div>
              <h2 className="h-final">
                Your customers are asking.
                <br />
                <span className="grad">Let your agent answer.</span>
              </h2>
              <div className="ctas">
                <Link className="btn btn-glow" to={primary.to}>
                  {primary.label}
                  <svg
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    strokeWidth="2"
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    aria-hidden="true"
                  >
                    <path d="M5 12h14" />
                    <path d="m12 5 7 7-7 7" />
                  </svg>
                </Link>
                <Link className="btn btn-glass" to={builderTo}>
                  I’m a builder
                </Link>
              </div>
            </div>
            <div className="final-tilo">
              <span className="fox-hero">
                <img
                  src="/mascot/fox-hero.png"
                  alt="AgentForge fox holding a hammer and a blueprint"
                  style={{ height: "290px", width: "auto" }}
                />
              </span>
            </div>
          </div>
          <div className="wrap">
            <footer className="foot">
              <span>© 2026 AgentForge</span>
              <span style={{ display: "flex", gap: "24px" }}>
                <a href="#" style={{ color: "var(--muted)", textDecoration: "none" }}>
                  Privacy
                </a>
                <a href="#" style={{ color: "var(--muted)", textDecoration: "none" }}>
                  Terms
                </a>
                <a href="#" style={{ color: "var(--muted)", textDecoration: "none" }}>
                  Contact
                </a>
              </span>
            </footer>
          </div>
        </div>
      </div>
    </main>
  );
}
