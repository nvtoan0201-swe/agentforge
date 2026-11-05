import { ExternalLink, MessageSquareQuote, UserX } from "lucide-react";
import { Link, useParams, useSearchParams } from "react-router";

import { isApiError, NETWORK_ERROR_MESSAGE } from "@/shared/api/errors";
import { useAuth } from "@/shared/auth/AuthProvider";
import { homePathFor } from "@/shared/auth/RequireRole";
import { formatDate } from "@/shared/lib/dates";
import {
  Button,
  Card,
  Detail,
  DetailSection,
  EmptyState,
  ErrorState,
  Page,
  PageHeader,
  Pagination,
  Rating,
  Spinner,
} from "@/shared/ui";

import { useBuilderProfile, useBuilderReviews } from "../api";

const REVIEWS_PAGE_SIZE = 10;

function isSafeHttpsUrl(url: string | null | undefined): url is string {
  return Boolean(url && /^https:\/\//i.test(url));
}

export function BuilderProfilePage() {
  const { userId = "" } = useParams<{ userId: string }>();
  const [searchParams, setSearchParams] = useSearchParams();
  const { user: viewer } = useAuth();

  const rawPage = Number(searchParams.get("page") ?? "1");
  const page = Number.isFinite(rawPage) && rawPage >= 1 ? Math.floor(rawPage) : 1;

  const profileQuery = useBuilderProfile(userId);
  const reviewsQuery = useBuilderReviews(
    profileQuery.isSuccess ? userId : "",
    page,
    REVIEWS_PAGE_SIZE,
  );

  function setPage(nextPage: number) {
    const next = new URLSearchParams(searchParams);
    if (nextPage <= 1) {
      next.delete("page");
    } else {
      next.set("page", String(nextPage));
    }
    setSearchParams(next);
  }

  if (profileQuery.isPending) {
    return (
      <Page>
        <Spinner label="Loading builder profile..." />
      </Page>
    );
  }

  if (profileQuery.isError) {
    if (isApiError(profileQuery.error) && profileQuery.error.code === "NOT_FOUND") {
      return (
        <Page width="narrow">
          <EmptyState
            icon={<UserX />}
            title="Builder profile not found"
            description="This builder profile does not exist or is not available to view."
            action={
              <Button asChild variant="secondary">
                <Link to={viewer ? homePathFor(viewer.role) : "/"}>Back to workspace</Link>
              </Button>
            }
          />
        </Page>
      );
    }
    return (
      <Page width="narrow">
        <ErrorState
          title="We could not load this builder profile"
          description={
            isApiError(profileQuery.error) ? profileQuery.error.message : NETWORK_ERROR_MESSAGE
          }
          traceId={
            isApiError(profileQuery.error) ? (profileQuery.error.traceId ?? undefined) : undefined
          }
          onRetry={() => void profileQuery.refetch()}
        />
      </Page>
    );
  }

  const profile = profileQuery.data;
  const isOwnProfile = viewer?.id === profile.user.id;
  const showStatusBadge = isOwnProfile || viewer?.role === "ADMIN";
  const reviews = reviewsQuery.data?.data ?? [];
  const reviewsMeta = reviewsQuery.data?.meta;

  return (
    <Page>
      <PageHeader
        title={profile.user.displayName}
        description={profile.headline}
        status={showStatusBadge ? profile.approvalStatus : undefined}
        actions={
          isOwnProfile ? (
            <Button asChild variant="secondary">
              <Link to="/builder/profile">Edit profile</Link>
            </Button>
          ) : undefined
        }
      />

      <Detail
        facts={[
          {
            label: "Rating",
            value:
              profile.ratingCount > 0 ? (
                <Rating value={profile.ratingAvg} count={profile.ratingCount} />
              ) : (
                <span className="text-ink-muted">No reviews yet</span>
              ),
          },
          {
            label: "Skills",
            value: `${profile.skills.length} ${profile.skills.length === 1 ? "skill" : "skills"}`,
          },
          {
            label: "Portfolio",
            value: `${profile.portfolio.length} ${profile.portfolio.length === 1 ? "item" : "items"}`,
          },
          {
            label: "Updated",
            value: formatDate(profile.updatedAt),
          },
        ]}
      >
        <DetailSection title="About">
          {profile.bio ? (
            <p className="whitespace-pre-line text-body text-ink">{profile.bio}</p>
          ) : (
            <p className="text-body-sm text-ink-muted">This builder has not added a bio yet.</p>
          )}
        </DetailSection>

        <DetailSection title="Skills">
          <ul aria-label="Builder skills" className="flex flex-wrap gap-2">
            {profile.skills.map((skill) => (
              <li
                key={skill}
                className="rounded-sm border border-line bg-surface-sunken px-2.5 py-1 text-body-sm font-medium text-ink"
              >
                {skill}
              </li>
            ))}
          </ul>
        </DetailSection>

        <DetailSection title="Portfolio">
          {profile.portfolio.length === 0 ? (
            <EmptyState
              title="No portfolio items yet"
              description="This builder has not listed sample projects yet."
            />
          ) : (
            <div className="grid gap-4 sm:grid-cols-2">
              {profile.portfolio.map((item, idx) => (
                <Card
                  key={`${item.title}-${idx}`}
                  as="article"
                  title={item.title}
                  footer={
                    isSafeHttpsUrl(item.url) ? (
                      <Button asChild variant="ghost" size="sm">
                        <a href={item.url} target="_blank" rel="noopener noreferrer">
                          Visit project
                          <ExternalLink aria-hidden />
                        </a>
                      </Button>
                    ) : undefined
                  }
                >
                  <p className="whitespace-pre-line text-body-sm text-ink-muted">
                    {item.description}
                  </p>
                </Card>
              ))}
            </div>
          )}
        </DetailSection>

        <DetailSection title="Client reviews">
          {reviewsQuery.isPending ? (
            <Spinner label="Loading reviews..." />
          ) : reviewsQuery.isError ? (
            <ErrorState
              title="We could not load reviews"
              description={
                isApiError(reviewsQuery.error) ? reviewsQuery.error.message : NETWORK_ERROR_MESSAGE
              }
              onRetry={() => void reviewsQuery.refetch()}
            />
          ) : reviews.length === 0 ? (
            <EmptyState
              icon={<MessageSquareQuote />}
              title="No reviews yet"
              description="Reviews from completed client projects will appear here."
            />
          ) : (
            <div className="flex flex-col gap-4">
              {reviews.map((review) => (
                <Card
                  key={review.id}
                  as="article"
                  title={review.reviewer.displayName}
                  meta={formatDate(review.createdAt)}
                  action={<Rating value={review.rating} />}
                >
                  {review.comment ? (
                    <p className="whitespace-pre-line text-body-sm text-ink">{review.comment}</p>
                  ) : (
                    <p className="text-body-sm text-ink-muted">Rated without a written comment.</p>
                  )}
                </Card>
              ))}
              {reviewsMeta && (
                <Pagination
                  page={page}
                  pageSize={reviewsMeta.pageSize}
                  total={reviewsMeta.totalItems}
                  onChange={setPage}
                />
              )}
            </div>
          )}
        </DetailSection>
      </Detail>
    </Page>
  );
}
