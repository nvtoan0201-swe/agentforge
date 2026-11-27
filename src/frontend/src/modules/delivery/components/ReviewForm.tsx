import { useState } from "react";
import { FoxStack, RatingInput, Spinner } from "@/shared/ui";
import { useProjectReviews, useWriteReview } from "../api";
import { reviewSchema } from "../schemas";

export function ReviewForm({
  projectId,
  userId,
  name,
}: {
  projectId: string;
  userId: string;
  name: string;
}) {
  const reviews = useProjectReviews(projectId);
  const write = useWriteReview(projectId);
  const [editing, setEditing] = useState(false);
  const [rating, setRating] = useState(0);
  const [comment, setComment] = useState("");
  const own = reviews.data?.find((review) => review.reviewer.id === userId);
  return (
    <section aria-label="Project reviews">
      <div className="revx rise">
        <FoxStack mood="happy" fh={64} />
        <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
          <b style={{ fontSize: 17 }}>How was working with {name}?</b>
          {own ? (
            <span>Your rating: {own.rating}/5</span>
          ) : (
            <span className="stars2" aria-hidden style={{ fontSize: 26, letterSpacing: 4 }}>
              ★★★★★
            </span>
          )}
        </div>
        {reviews.isPending && <Spinner />}
        {reviews.isSuccess && !own && !editing && (
          <button
            className="btn btn-primary"
            style={{ marginLeft: "auto" }}
            onClick={() => setEditing(true)}
          >
            Write a review
          </button>
        )}
      </div>
      {reviews.error && <p role="alert">{reviews.error.message}</p>}
      {editing && !own && (
        <form
          className="card pad"
          aria-label="Write a review"
          onSubmit={(event) => {
            event.preventDefault();
            const result = reviewSchema.safeParse({ rating, comment: comment.trim() || null });
            if (result.success) write.mutate(result.data);
          }}
        >
          <RatingInput label="Rating" value={rating} onChange={setRating} />
          <label className="fldx">
            Comment (optional)
            <textarea
              maxLength={1000}
              value={comment}
              onChange={(e) => setComment(e.target.value)}
            />
          </label>
          {write.error && <p role="alert">{write.error.message}</p>}
          <button className="btn btn-primary" disabled={rating === 0 || write.isPending}>
            Submit review
          </button>
        </form>
      )}
      {reviews.data?.map((review) => (
        <div key={review.id} className="li">
          <div className="t">
            <b>
              {review.reviewer.displayName} · {review.rating}/5
            </b>
            {review.comment && <span>{review.comment}</span>}
          </div>
        </div>
      ))}
    </section>
  );
}
