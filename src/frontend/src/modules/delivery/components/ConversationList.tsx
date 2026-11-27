import { useState } from "react";
import { formatDateTime } from "@/shared/lib/dates";
import { Badge, Pagination, Spinner } from "@/shared/ui";
import { useConversationMessages, useConversations } from "../api";

export function ConversationList({ projectId }: { projectId: string }) {
  const [page, setPage] = useState(1);
  const [handoff, setHandoff] = useState(false);
  const [selected, setSelected] = useState("");
  const messages = useConversationMessages(projectId, selected);
  const query = useConversations(projectId, page, handoff || undefined);
  return (
    <section className="card" style={{ overflow: "hidden" }}>
      <div className="pad" style={{ paddingBottom: 6 }}>
        <h2 className="st-t">Latest conversations</h2>
        <label>
          <input
            type="checkbox"
            checked={handoff}
            onChange={(e) => {
              setHandoff(e.target.checked);
              setPage(1);
              setSelected("");
            }}
          />{" "}
          Handed off only
        </label>
      </div>
      {query.isPending && <Spinner />}
      {query.isError && <p role="alert">{query.error.message}</p>}
      {query.data?.data.length === 0 && <p className="pad">No conversations yet.</p>}
      {query.data?.data.map((row) => (
        <div className="li" key={row.id}>
          <span
            className="avc"
            style={{ width: 30, height: 30, background: "#a8a29e", fontSize: 11 }}
          >
            V
          </span>
          <div className="t">
            <button
              className="btn btn-sec"
              aria-label={`View conversation from ${formatDateTime(row.lastMessageAt)}`}
              aria-expanded={selected === row.id}
              onClick={() => setSelected(selected === row.id ? "" : row.id)}
            >
              <time dateTime={row.lastMessageAt}>{formatDateTime(row.lastMessageAt)}</time>
            </button>
          </div>
          <Badge kind={row.handoffRequested ? "wait" : "ok"}>
            {row.handoffRequested ? "Handed off" : "Answered"}
          </Badge>
        </div>
      ))}
      {selected && (
        <section className="pad" aria-label="Conversation messages">
          <h3>Conversation messages</h3>
          {messages.isPending && <Spinner />}
          {messages.error && <p role="alert">{messages.error.message}</p>}
          {messages.data?.length === 0 && <p>No messages yet.</p>}
          {messages.data?.map((msg) => (
            <p key={msg.id}>
              <strong>{msg.role === "USER" ? "Visitor" : "Agent"}</strong> {msg.content}
            </p>
          ))}
        </section>
      )}
      {query.data && (
        <Pagination
          page={page}
          pageSize={query.data.meta.pageSize}
          total={query.data.meta.totalItems}
          onChange={(next) => {
            setSelected("");
            setPage(next);
          }}
        />
      )}
    </section>
  );
}
