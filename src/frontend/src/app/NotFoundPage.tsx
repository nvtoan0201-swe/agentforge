import { Link } from "react-router";

import { Button, EmptyState, Page } from "@/shared/ui";

export function NotFoundPage() {
  return (
    <Page width="narrow">
      <EmptyState
        title="Page not found"
        description="The page does not exist or you do not have access to it."
        action={
          <Button asChild variant="secondary">
            <Link to="/">Go to the home page</Link>
          </Button>
        }
      />
    </Page>
  );
}
