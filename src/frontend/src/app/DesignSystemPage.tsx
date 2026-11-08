import { CalendarDays, Clock, Inbox, Moon, Puzzle, Sun, Wallet } from "lucide-react";
import { useState, type ReactNode } from "react";
import { STATUS_TONE, type Status } from "@/shared/lib/status";
import {
  Button,
  ButtonSpinner,
  Card,
  Chat,
  Chip,
  FactChip,
  FactRow,
  FoxTip,
  Mascot,
  ConfirmDialog,
  DateInput,
  Detail,
  DetailSection,
  EmptyState,
  ErrorState,
  FileDrop,
  Form,
  FormError,
  FormRow,
  FormSection,
  List,
  MoneyInput,
  MoneyText,
  Page,
  PageHeader,
  Pagination,
  Rating,
  RatingInput,
  Select,
  Skeleton,
  Spinner,
  StatusBadge,
  Table,
  Tabs,
  TabsContent,
  TabsList,
  TabsTrigger,
  TagInput,
  TextArea,
  TextField,
  toast,
  Wizard,
  type ChatMessage,
  type FileDropItem,
  type MascotMood,
} from "@/shared/ui";

function Section({ title, children }: { title: string; children: ReactNode }) {
  return (
    <section className="flex flex-col gap-3">
      <h2 className="text-title text-ink">{title}</h2>
      {children}
    </section>
  );
}

const transactions = [
  { id: 1, date: "29 Oct 2026", desc: "Top-up", status: "RELEASED" as Status, amount: 200000 },
  {
    id: 2,
    date: "28 Oct 2026",
    desc: "Escrow for Lan’s Bakery support bot",
    status: "HELD" as Status,
    amount: -150000,
  },
  {
    id: 3,
    date: "20 Oct 2026",
    desc: "Hosted answers, week 42 (124 answers)",
    status: "RELEASED" as Status,
    amount: -1240,
  },
  {
    id: 4,
    date: "12 Oct 2026",
    desc: "Refund for cancelled project",
    status: "REFUNDED" as Status,
    amount: 80000,
  },
];

type ListDemoState = "data" | "loading" | "empty" | "error";

const demoRequests = [
  {
    id: "req_1",
    title: "Customer support bot for Lan’s Bakery",
    meta: "Budget $1,500.00 · Due Nov 14, 2026 · 4 proposals",
    status: "PUBLISHED" as Status,
  },
  {
    id: "req_2",
    title: "Booking helper for a dental clinic",
    meta: "Budget $900.00 · Due Dec 2, 2026 · 1 proposal",
    status: "PUBLISHED" as Status,
  },
  {
    id: "req_3",
    title: "Order tracker for a phone accessories shop",
    meta: "Budget $600.00 · Due Nov 20, 2026 · No proposals yet",
    status: "DRAFT" as Status,
  },
];

const wizardSteps = [
  { id: "need", label: "Describe your need", description: "Plain words are fine." },
  {
    id: "questions",
    label: "Answer questions",
    description: "AI asks what it needs to write the brief.",
  },
  {
    id: "brief",
    label: "Review the brief",
    description: "Drafted by AI — review before publishing.",
  },
  { id: "budget", label: "Budget and deadline" },
];

const firstMessages: ChatMessage[] = [
  { id: "n1", role: "notice", text: "Testing version 3 · submitted Oct 29, 2026" },
  { id: "m1", role: "user", text: "Do you deliver to District 7?" },
  {
    id: "m2",
    role: "agent",
    text: "Yes. We deliver to District 7 every day from 9:00 to 18:00. Orders over $30.00 ship free.",
    sources: ["delivery-faq.docx"],
  },
];

/** Living reference for every shared/ui component, in both themes. Not a product screen. */
const MOODS: MascotMood[] = [
  "idle",
  "thinking",
  "building",
  "waiting",
  "happy",
  "oops",
  "sleeping",
  "pointing",
];

export function DesignSystemPage() {
  const [dark, setDark] = useState(false);
  const [confirm, setConfirm] = useState(false);
  const [tags, setTags] = useState(["RAG", "Customer support"]);
  const [budget, setBudget] = useState<number | null>(150000);
  const [page, setPage] = useState(3);
  const [stars, setStars] = useState(4);
  const [files, setFiles] = useState<FileDropItem[]>([
    { name: "menu-autumn-2026.pdf", size: 1843200, status: "READY", note: "12 pages" },
    { name: "delivery-faq.docx", size: 48200, status: "PROCESSING" },
  ]);

  const [listState, setListState] = useState<ListDemoState>("data");
  const [step, setStep] = useState(0);
  const [messages, setMessages] = useState<ChatMessage[]>(firstMessages);
  const [answering, setAnswering] = useState(false);

  function sendChat(text: string) {
    setMessages((m) => [...m, { id: `u${m.length}`, role: "user", text }]);
    setAnswering(true);
    window.setTimeout(() => {
      setMessages((m) => [
        ...m,
        {
          id: `a${m.length}`,
          role: "agent",
          text: "Our shop opens 7:00–21:00 every day, including Sunday.",
          sources: ["menu-autumn-2026.pdf"],
        },
      ]);
      setAnswering(false);
    }, 1200);
  }

  function toggleTheme() {
    const next = !dark;
    setDark(next);
    document.documentElement.dataset.theme = next ? "dark" : "light";
  }

  return (
    <Page>
      <PageHeader
        breadcrumb={["Internal", "Design system"]}
        title="AgentForge design system"
        description="Every shared/ui component with its tokens. Check new screens against this page in both themes."
        actions={
          <Button variant="secondary" onClick={toggleTheme} aria-pressed={dark}>
            {dark ? <Sun aria-hidden /> : <Moon aria-hidden />}
            {dark ? "Light theme" : "Dark theme"}
          </Button>
        }
      />

      <Section title="Actions">
        <div className="flex flex-wrap gap-2">
          <Button
            onClick={() => toast.success("Request published", "Builders can now send proposals.")}
          >
            Publish request
          </Button>
          <Button variant="money" onClick={() => setConfirm(true)}>
            Approve and release
          </Button>
          <Button variant="secondary">Request changes</Button>
          <Button variant="ghost">Copy link</Button>
          <Button
            variant="danger"
            onClick={() =>
              toast.error("That file could not be read", "Upload a PDF, DOCX or TXT under 10 MB.")
            }
          >
            Cancel request
          </Button>
          <Button disabled>
            <ButtonSpinner /> Sending…
          </Button>
        </div>
        <ConfirmDialog
          open={confirm}
          onOpenChange={setConfirm}
          tone="money"
          title="Approve and release payment?"
          description={
            <p>
              $1,350.00 goes to the builder and $150.00 is the platform fee. Your agent goes live
              after approval.
            </p>
          }
          confirmLabel="Approve and release $1,500.00"
          cancelLabel="Keep testing"
          onConfirm={() => {
            setConfirm(false);
            toast.success("Payment released", "$1,350.00 sent to the builder.");
          }}
        />
      </Section>

      <Section title="Mascot">
        <div className="flex flex-wrap items-end gap-6">
          {MOODS.map((mood) => (
            <figure key={mood} className="flex flex-col items-center gap-2">
              <Mascot mood={mood} size={72} />
              <figcaption className="font-mono text-xs text-ink-muted">{mood}</figcaption>
            </figure>
          ))}
        </div>
        <FoxTip mood="pointing">
          <b>12 new jobs</b> match your skills. Lan’s Bakery pays best.
        </FoxTip>
      </Section>

      <Section title="Chips and facts">
        <div className="flex flex-wrap gap-2">
          <Chip selected count={12}>
            All
          </Chip>
          <Chip count={5}>Customer support</Chip>
          <Chip count={3}>Bookings</Chip>
        </div>
        <FactRow>
          <FactChip icon={<Wallet aria-hidden />}>$1,500.00</FactChip>
          <FactChip icon={<CalendarDays aria-hidden />}>Due 14 Nov</FactChip>
          <FactChip icon={<Clock aria-hidden />}>6 days</FactChip>
        </FactRow>
      </Section>

      <Section title="Status and money">
        <div className="flex flex-wrap gap-2">
          {(Object.keys(STATUS_TONE) as Status[]).map((s) => (
            <StatusBadge key={s} status={s} />
          ))}
        </div>
        <div className="flex flex-wrap gap-6">
          <MoneyText cents={482500} size="lg" />
          <MoneyText cents={150000} />
          <MoneyText cents={135000} signed />
          <MoneyText cents={-1240} signed />
        </div>
        <div className="flex flex-wrap items-start gap-8">
          <Rating value={4.8} count={23} />
          <Rating value={3.6} count={1} size="lg" />
          <RatingInput label="Rate this builder" value={stars} onChange={setStars} />
        </div>
      </Section>

      <Section title="Forms">
        <FormError errors={[{ field: "ds-budget", message: "Budget must be at least $50.00." }]} />
        <div className="grid gap-4 md:grid-cols-2">
          <TextField
            label="Agent name"
            placeholder="e.g. Bakery order helper"
            help="Visitors see this name in the chat header."
          />
          <TextField
            label="Email"
            type="email"
            defaultValue="lan@bakery"
            error="Enter a valid email address."
          />
          <TextArea
            label="Describe what your agent should do"
            maxLength={2000}
            defaultValue="Answer questions about opening hours, cake orders and delivery areas."
          />
          <Select
            label="Template"
            placeholder="Choose a starting point"
            options={[
              { value: "faq", label: "FAQ answerer" },
              { value: "orders", label: "Order assistant" },
              { value: "booking", label: "Booking helper" },
            ]}
          />
          <TagInput
            label="Skills"
            value={tags}
            onChange={setTags}
            max={8}
            help="Press Enter or comma to add."
          />
          <MoneyInput
            id="ds-budget"
            label="Budget"
            valueCents={budget}
            onChangeCents={setBudget}
            help="Between $50.00 and $5,000.00."
          />
          <DateInput label="Deadline" defaultValue="2026-11-14" help="Shown in your time zone." />
        </div>
        <FileDrop
          label="Knowledge documents"
          accept=".pdf,.docx,.txt"
          files={files}
          onFiles={(added) =>
            setFiles((f) => [
              ...f,
              ...added.map((a) => ({ name: a.name, size: a.size, status: "PROCESSING" as const })),
            ])
          }
          onRemove={(r) => setFiles((f) => f.filter((x) => x.name !== r.name))}
        />
      </Section>

      <Section title="Layout">
        <Card
          title="Customer support bot for Lan’s Bakery"
          meta="Budget $1,500.00 · Due 14 Nov 2026 · 4 proposals"
          action={<StatusBadge status="PUBLISHED" />}
          footer={
            <>
              <Button variant="secondary" size="sm">
                View brief
              </Button>
              <Button size="sm">Compare proposals</Button>
            </>
          }
        >
          <p>
            Answer questions about opening hours, cake orders and delivery areas, using our menu PDF
            and FAQ.
          </p>
        </Card>
        <Tabs defaultValue="chat">
          <TabsList aria-label="Project">
            <TabsTrigger value="agent">Agent</TabsTrigger>
            <TabsTrigger value="documents">Documents</TabsTrigger>
            <TabsTrigger value="chat">Test chat</TabsTrigger>
            <TabsTrigger value="delivery">Delivery</TabsTrigger>
          </TabsList>
          <TabsContent value="agent">Agent editor.</TabsContent>
          <TabsContent value="documents">Documents.</TabsContent>
          <TabsContent value="chat">Test chat.</TabsContent>
          <TabsContent value="delivery">Delivery.</TabsContent>
        </Tabs>
      </Section>

      <Section title="Data">
        <Table
          caption="Transactions"
          rows={transactions}
          rowKey={(r) => r.id}
          columns={[
            { key: "date", header: "Date", width: 120 },
            { key: "desc", header: "Description" },
            { key: "status", header: "Status", render: (r) => <StatusBadge status={r.status} /> },
            {
              key: "amount",
              header: "Amount",
              align: "end",
              render: (r) => <MoneyText cents={r.amount} signed />,
            },
          ]}
        />
        <Pagination page={page} pageSize={20} total={132} onChange={setPage} />
      </Section>

      <Section title="Feedback">
        <div className="flex flex-wrap items-center gap-6">
          <Spinner size="sm" />
          <Spinner />
          <Spinner label="Drafting your brief…" />
        </div>
        <div className="grid gap-4 md:grid-cols-2">
          <Card>
            <div className="flex items-center gap-3">
              <Skeleton className="size-10 rounded-full" />
              <div className="flex flex-1 flex-col gap-2">
                <Skeleton className="h-[18px] w-1/2" />
                <Skeleton className="h-3 w-1/3" />
              </div>
            </div>
            <Skeleton lines={3} />
          </Card>
          <EmptyState
            icon={<Puzzle />}
            title="Your skill library is empty"
            description="Save a skill from any agent you build and reuse it in your next project."
            action={
              <Button variant="secondary" size="sm">
                Open agent editor
              </Button>
            }
          />
        </div>
        <ErrorState
          title="We could not load your proposals"
          onRetry={() => undefined}
          traceId="tr_9f2c41ab"
        />
      </Section>
      <Section title="Patterns">
        <h3 className="text-heading text-ink">List</h3>
        <List
          label="Published requests"
          items={listState === "loading" ? undefined : listState === "empty" ? [] : demoRequests}
          error={listState === "error" ? { title: "We could not load requests" } : null}
          onRetry={() => setListState("data")}
          getKey={(r) => r.id}
          renderItem={(r) => (
            <Card title={r.title} meta={r.meta} action={<StatusBadge status={r.status} />} />
          )}
          empty={{
            icon: <Inbox />,
            title: "No requests match these filters",
            description: "Try a wider budget range or clear the filters.",
            action: (
              <Button variant="secondary" size="sm" onClick={() => setListState("data")}>
                Clear filters
              </Button>
            ),
          }}
          toolbar={
            <>
              <TextField
                label="Search"
                placeholder="Search requests"
                className="min-w-[220px] flex-1"
              />
              <div className="flex gap-1" role="group" aria-label="Demo state">
                {(["data", "loading", "empty", "error"] as const).map((v) => (
                  <Button
                    key={v}
                    size="sm"
                    variant={listState === v ? "secondary" : "ghost"}
                    aria-pressed={listState === v}
                    onClick={() => setListState(v)}
                  >
                    {v.charAt(0).toUpperCase() + v.slice(1)}
                  </Button>
                ))}
              </div>
            </>
          }
          pagination={{ page: 1, pageSize: 20, total: 48, onChange: () => undefined }}
        />

        <h3 className="text-heading text-ink">Detail</h3>
        <Detail
          facts={[
            { label: "Budget", value: <MoneyText cents={150000} /> },
            { label: "Deadline", value: "Nov 14, 2026" },
            { label: "Builder", value: "Minh Q." },
            { label: "Version", value: "3 of 3" },
          ]}
          aside={
            <DetailSection title="Escrow">
              <MoneyText cents={150000} size="lg" />
              <StatusBadge status="HELD" />
              <p className="text-body-sm text-ink-muted">
                Released to the builder when you approve the agent.
              </p>
              <Button variant="money">Approve and release</Button>
            </DetailSection>
          }
        >
          <DetailSection
            title="Project brief"
            action={
              <Button variant="ghost" size="sm">
                Edit
              </Button>
            }
          >
            <p>
              Answer customer questions about opening hours, cake orders and delivery areas, using
              the menu PDF and the delivery FAQ. Hand off to a person for custom cake orders.
            </p>
          </DetailSection>
          <DetailSection title="Documents">
            <p className="text-body-sm text-ink-muted">menu-autumn-2026.pdf · delivery-faq.docx</p>
          </DetailSection>
        </Detail>

        <h3 className="text-heading text-ink">Form</h3>
        <Form
          aria-label="Builder profile"
          onSubmit={(e) => {
            e.preventDefault();
            toast.success("Profile saved");
          }}
          actions={
            <>
              <Button variant="secondary">Cancel</Button>
              <Button type="submit">Save profile</Button>
            </>
          }
        >
          <FormSection title="About you" description="Clients read this before choosing a builder.">
            <TextField label="Display name" defaultValue="Minh Q." />
            <TextArea label="Bio" maxLength={600} rows={3} />
          </FormSection>
          <FormSection title="Rates" description="Shown on your proposals.">
            <FormRow>
              <MoneyInput
                label="Typical price"
                valueCents={80000}
                onChangeCents={() => undefined}
              />
              <DateInput label="Available from" defaultValue="2026-11-03" />
            </FormRow>
          </FormSection>
        </Form>

        <h3 className="text-heading text-ink">Wizard</h3>
        <Wizard
          steps={wizardSteps}
          current={step}
          onBack={() => setStep((s) => Math.max(0, s - 1))}
          onCancel={() => setStep(0)}
          onNext={() => {
            if (step === wizardSteps.length - 1) {
              toast.success("Request published", "Builders can now send proposals.");
              setStep(0);
            } else {
              setStep((s) => s + 1);
            }
          }}
          finishLabel="Publish request"
        >
          {step === 0 && (
            <TextArea
              label="What should your agent do?"
              rows={4}
              defaultValue="Answer questions about opening hours, cake orders and delivery."
            />
          )}
          {step === 1 && <TextField label="Which documents can the agent use?" />}
          {step === 2 && (
            <p className="rounded-md bg-forge-tint p-4 text-body text-ink">
              Goal: answer recurring customer questions for Lan’s Bakery using the menu and FAQ.
            </p>
          )}
          {step === 3 && (
            <FormRow>
              <MoneyInput label="Budget" valueCents={150000} onChangeCents={() => undefined} />
              <DateInput label="Deadline" defaultValue="2026-11-14" />
            </FormRow>
          )}
        </Wizard>

        <h3 className="text-heading text-ink">Chat</h3>
        <Chat
          className="h-[520px]"
          title="Lan’s Bakery support bot"
          subtitle="Test chat · answers use your uploaded documents"
          headerAction={<StatusBadge status="SUBMITTED" />}
          agentName="Lan’s Bakery support bot"
          messages={messages}
          pending={answering}
          onSend={sendChat}
          usage={{ used: messages.filter((m) => m.role === "user").length, limit: 50 }}
        />
      </Section>
    </Page>
  );
}
