import { Construction } from "lucide-react";
import { useParams } from "react-router";

import { EmptyState } from "./empty-state";
import { Page, PageHeader } from "./page";

interface PlaceholderPageProps {
  title: string;
  /** Spec Kit feature that replaces this page, for example "002". */
  feature: string;
}

/** Temporary page registered by the skeleton for every planned route. */
export function PlaceholderPage({ title, feature }: PlaceholderPageProps) {
  const params = useParams();
  const paramText = Object.entries(params)
    .map(([name, value]) => `${name}: ${value ?? ""}`)
    .join(", ");

  return (
    <Page>
      <PageHeader title={title} />
      <EmptyState
        icon={<Construction />}
        title="This page is a placeholder"
        description={`It is built in feature ${feature}.${paramText ? ` ${paramText}` : ""}`}
      />
    </Page>
  );
}
