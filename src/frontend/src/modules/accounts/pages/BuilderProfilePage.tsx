import { Briefcase, ExternalLink, MessageSquareQuote, Sparkles, Star, UserX } from "lucide-react";
import { Link, useParams, useSearchParams } from "react-router";

import { isApiError, NETWORK_ERROR_MESSAGE } from "@/shared/api/errors";
import { useAuth } from "@/shared/auth/AuthProvider";
import { homePathFor } from "@/shared/auth/RequireRole";
import { formatDate } from "@/shared/lib/dates";
import {
  Avatar,
  Button,
  EmptyState,
  ErrorState,
  FactPill,
  Page,
  Pagination,
  Rating,
  Spinner,
  StatusBadge,
  Tip,
} from "@/shared/ui";

import "./builder-public.css";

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
    <main className="pc pg-builderpublic">
      <div className="contents">
        <div className="hero2">
          <Avatar name={profile.user.displayName} id={profile.user.id} size={72} />
          <div style={{ display: "flex", flexDirection: "column", gap: 10, flex: 1, minWidth: 0 }}>
            <h1 className="h1" style={{ margin: 0 }}>
              {profile.user.displayName}
            </h1>
            {profile.headline && (
              <p style={{ margin: 0, color: "var(--muted)" }}>{profile.headline}</p>
            )}
            <div className="facts-row">
              <FactPill icon={Star}>
                {profile.ratingCount > 0 ? (
                  <>
                    <Rating value={profile.ratingAvg} count={profile.ratingCount} />
                  </>
                ) : (
                  "No reviews yet"
                )}
              </FactPill>
              <FactPill icon={Sparkles}>
                {profile.skills.length} {profile.skills.length === 1 ? "skill" : "skills"}
              </FactPill>
              <FactPill icon={Briefcase}>
                {profile.portfolio.length} {profile.portfolio.length === 1 ? "item" : "items"}
              </FactPill>
              <FactPill>Updated {formatDate(profile.updatedAt)}</FactPill>
              {showStatusBadge && <StatusBadge status={profile.approvalStatus} />}
            </div>
          </div>
          <div className="tipwrap">
            <Tip mood="happy" fh={56}>
              {profile.ratingCount > 0 ? (
                <>
                  Rated <b>{profile.ratingAvg.toFixed(1)}</b> by clients.
                </>
              ) : (
                <>A new builder on AgentForge.</>
              )}
            </Tip>
          </div>
          {isOwnProfile && (
            <Link to="/builder/profile" className="btn btn-sec">
              Edit profile
            </Link>
          )}
        </div>

        <div className="g2" style={{ alignItems: "start" }}>
          <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
            <section className="card pad" aria-label="Client reviews">
              <h2 className="st-t">Client reviews</h2>
              {reviewsQuery.isPending ? (
                <Spinner label="Loading reviews..." />
              ) : reviewsQuery.isError ? (
                <ErrorState
                  title="We could not load reviews"
                  description={
                    isApiError(reviewsQuery.error)
                      ? reviewsQuery.error.message
                      : NETWORK_ERROR_MESSAGE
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
                <>
                  {reviews.map((review) => (
                    <article key={review.id} className="li" style={{ padding: "14px 0" }}>
                      <Avatar
                        name={review.reviewer.displayName}
                        id={review.reviewer.id}
                        size={36}
                      />
                      <div className="t">
                        <b style={{ display: "flex", alignItems: "center", gap: 8 }}>
                          {review.reviewer.displayName}
                          <Rating value={review.rating} />
                        </b>
                        <span>
                          {review.comment ? review.comment : "Rated without a written comment."}
                        </span>
                      </div>
                      <span style={{ color: "var(--muted)", fontSize: 13 }}>
                        {formatDate(review.createdAt)}
                      </span>
                    </article>
                  ))}
                  {reviewsMeta && (
                    <Pagination
                      page={page}
                      pageSize={reviewsMeta.pageSize}
                      total={reviewsMeta.totalItems}
                      onChange={setPage}
                    />
                  )}
                </>
              )}
            </section>

            <section className="card pad" aria-label="Portfolio">
              <h2 className="st-t">Portfolio</h2>
              {profile.portfolio.length === 0 ? (
                <EmptyState
                  title="No portfolio items yet"
                  description="This builder has not listed sample projects yet."
                />
              ) : (
                profile.portfolio.map((item, idx) => (
                  <article
                    key={`${item.title}-${idx}`}
                    className="li"
                    style={{ padding: "14px 0" }}
                  >
                    <div className="t">
                      <b>{item.title}</b>
                      <span style={{ whiteSpace: "pre-line" }}>{item.description}</span>
                    </div>
                    {isSafeHttpsUrl(item.url) && (
                      <a
                        href={item.url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="btn btn-sec"
                      >
                        Visit project
                        <ExternalLink aria-hidden width={14} height={14} />
                      </a>
                    )}
                  </article>
                ))
              )}
            </section>
          </div>

          <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
            <section className="card pad" aria-label="Skills">
              <h2 className="st-t">Skills</h2>
              <ul
                aria-label="Builder skills"
                style={{ display: "flex", flexWrap: "wrap", gap: 8, margin: 0, padding: 0 }}
              >
                {profile.skills.map((skill) => (
                  <li key={skill} className="chip" style={{ listStyle: "none" }}>
                    {skill}
                  </li>
                ))}
              </ul>
            </section>
            <section className="card pad" aria-label="About">
              <h2 className="st-t">About</h2>
              {profile.bio ? (
                <p style={{ margin: 0, whiteSpace: "pre-line" }}>{profile.bio}</p>
              ) : (
                <p style={{ margin: 0, color: "var(--muted)" }}>
                  This builder has not added a bio yet.
                </p>
              )}
            </section>
          </div>
        </div>
      </div>
    </main>
  );
}
