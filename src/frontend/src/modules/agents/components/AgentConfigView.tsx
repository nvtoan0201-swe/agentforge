import { DetailSection } from "@/shared/ui";

import type { AgentConfig, ProjectDocument } from "../api";

/** A submitted configuration, read-only (the client's view of a version). */
export function AgentConfigView({
  config,
  documents,
}: {
  config: AgentConfig;
  documents: ProjectDocument[];
}) {
  const fileName = (id: string) =>
    documents.find((document) => document.id === id)?.fileName ?? "Removed document";

  return (
    <div className="flex flex-col gap-6">
      <DetailSection title="General">
        <Text label="Name" value={config.name} />
        <Text label="Description" value={config.description || "None"} />
      </DetailSection>
      <DetailSection title="Instructions">
        <p className="whitespace-pre-wrap text-body text-ink">{config.instructions || "None"}</p>
      </DetailSection>
      <DetailSection title="Documents">
        <Items items={config.documentIds.map(fileName)} />
      </DetailSection>
      <DetailSection title="Sample answers">
        <Items
          items={config.sampleAnswers.map((pair) => `Q: ${pair.question} — A: ${pair.answer}`)}
        />
      </DetailSection>
      <DetailSection title="Handoff rules">
        <Items items={config.handoffRules.map((rule) => `${rule.condition} → “${rule.message}”`)} />
      </DetailSection>
      <DetailSection title="API actions">
        <Items items={config.apiActions.map((action) => `${action.name}: ${action.description}`)} />
      </DetailSection>
      <DetailSection title="Skills">
        {config.skills.length === 0 ? (
          <p className="text-body text-ink-muted">None</p>
        ) : (
          <ul className="flex flex-col gap-4">
            {config.skills.map((skill) => (
              <li key={skill.key} className="flex flex-col gap-1">
                <h3 className="text-label text-ink">{skill.name}</h3>
                <p className="text-body text-ink-muted">Used for: {skill.whenToUse}</p>
                {skill.instructions && (
                  <p className="whitespace-pre-wrap text-body text-ink-muted">
                    {skill.instructions}
                  </p>
                )}
                <Items
                  items={[
                    ...skill.documentIds.map((id) => `Document: ${fileName(id)}`),
                    ...skill.apiActions.map((action) => `Action: ${action.name}`),
                  ]}
                />
              </li>
            ))}
          </ul>
        )}
      </DetailSection>
    </div>
  );
}

function Text({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex flex-col gap-1">
      <h3 className="text-label text-ink">{label}</h3>
      <p className="whitespace-pre-wrap text-body text-ink-muted">{value}</p>
    </div>
  );
}

function Items({ items }: { items: string[] }) {
  if (items.length === 0) return <p className="text-body text-ink-muted">None</p>;
  return (
    <ul className="list-disc pl-5 text-body text-ink-muted">
      {items.map((item, index) => (
        <li key={`${item}-${index}`}>{item}</li>
      ))}
    </ul>
  );
}
