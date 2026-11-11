import { Ban, Search, User } from "lucide-react";
import { useEffect, useState, type FormEvent } from "react";
import { Link, useSearchParams } from "react-router";

import { errorStateFor, toastMessageFor } from "@/shared/api/errors";
import { useAuth } from "@/shared/auth/AuthProvider";
import { formatShortDate } from "@/shared/lib/dates";
import { statusLabel } from "@/shared/lib/status";
import {
  Avatar,
  ConfirmDialog,
  EmptyState,
  ErrorState,
  FactPill,
  Page,
  ScreenHeader,
  Skeleton,
  StatusPill,
  Tip,
  toast,
} from "@/shared/ui";

import {
  useAdminUserCount,
  useAdminUsers,
  useBlockUser,
  useUnblockUser,
  type AdminUserRecord,
  type UserRole,
  type UserStatus,
} from "../api";
import "./admin-users.css";

const PAGE_SIZE = 20;

const ROLE_LABELS: Record<UserRole, string> = {
  CLIENT: "Client",
  BUILDER: "Builder",
  ADMIN: "Admin",
};

function pageParam(value: string | null): number {
  const parsed = Number(value);
  return Number.isInteger(parsed) && parsed > 0 ? parsed : 1;
}

function roleParam(value: string | null): UserRole | undefined {
  return value === "CLIENT" || value === "BUILDER" || value === "ADMIN" ? value : undefined;
}

function statusParam(value: string | null): UserStatus | undefined {
  return value === "ACTIVE" || value === "BLOCKED" ? value : undefined;
}

interface ActionTarget {
  user: AdminUserRecord;
  action: "block" | "unblock";
}

export function AdminUsersPage() {
  const { user: currentUser } = useAuth();
  const [searchParams, setSearchParams] = useSearchParams();

  const q = (searchParams.get("q") ?? "").slice(0, 100);
  const role = roleParam(searchParams.get("role"));
  const status = statusParam(searchParams.get("status"));
  const page = pageParam(searchParams.get("page"));

  const [qInput, setQInput] = useState(q);
  useEffect(() => {
    setQInput(q);
  }, [q]);

  const query = useAdminUsers({
    page,
    pageSize: PAGE_SIZE,
    ...(role ? { role } : {}),
    ...(status ? { status } : {}),
    ...(q ? { q } : {}),
  });
  const blockMutation = useBlockUser();
  const unblockMutation = useUnblockUser();
  const [actionTarget, setActionTarget] = useState<ActionTarget | null>(null);

  function setParams(changes: Record<string, string | undefined>, keepPage = false) {
    const next = new URLSearchParams(searchParams);
    for (const [name, value] of Object.entries(changes)) {
      if (value) next.set(name, value);
      else next.delete(name);
    }
    if (!keepPage) next.delete("page");
    setSearchParams(next);
  }

  function handleSearchSubmit(e: FormEvent) {
    e.preventDefault();
    const trimmed = qInput.trim().slice(0, 100);
    setParams({ q: trimmed || undefined });
  }

  function clearFilters() {
    setQInput("");
    setParams({ q: undefined, role: undefined, status: undefined });
  }

  const items = query.data?.data ?? [];
  const meta = query.data?.meta;
  const total = meta?.totalItems ?? 0;
  const blockedTotal = useAdminUserCount("BLOCKED");
  const blockedCount = status === "BLOCKED" ? total : (blockedTotal ?? 0);
  const countsLoaded = !query.isPending && (status === "BLOCKED" || blockedTotal !== undefined);
  const hasFilters = Boolean(q || role || status);

  function confirmAction() {
    if (!actionTarget) return;
    const { user, action } = actionTarget;
    const mutation = action === "block" ? blockMutation : unblockMutation;
    mutation.mutate(user.id, {
      onSuccess: () => {
        setActionTarget(null);
        toast.success(
          action === "block" ? `Blocked ${user.displayName}.` : `Unblocked ${user.displayName}.`,
        );
      },
      onError: (err) => {
        setActionTarget(null);
        const msg = toastMessageFor(err);
        if (msg) toast.error(msg);
      },
    });
  }

  const pendingAction = blockMutation.isPending || unblockMutation.isPending;

  return (
    <Page width="wide" className="pg-adminusers">
      <ScreenHeader
        title="Users"
        facts={
          <>
            <FactPill icon={User}>
              {total.toLocaleString("en-US")} {total === 1 ? "user" : "users"}
            </FactPill>
            {blockedCount > 0 && <FactPill icon={Ban}>{blockedCount} blocked</FactPill>}
            {q && (
              <button
                type="button"
                className="fact"
                onClick={() => {
                  setQInput("");
                  setParams({ q: undefined });
                }}
                aria-label={`Clear search ${q}`}
              >
                “{q}” ×
              </button>
            )}
          </>
        }
        tip={
          blockedCount > 0 ? (
            <Tip mood="waiting" fh={52}>
              <b>
                {blockedCount} {blockedCount === 1 ? "account" : "accounts"}
              </b>{" "}
              blocked.
            </Tip>
          ) : countsLoaded ? (
            <Tip mood="idle" fh={52}>
              All quiet today. <b>No new flags.</b>
            </Tip>
          ) : undefined
        }
      />

      <form
        role="search"
        aria-label="Search and filter users"
        className="au-filters"
        onSubmit={handleSearchSubmit}
      >
        <div className="search au-search">
          <Search aria-hidden width={16} height={16} />
          <input
            aria-label="Search users"
            placeholder="Search by name or email"
            value={qInput}
            maxLength={100}
            onChange={(e) => setQInput(e.target.value)}
          />
          <span className="kbd">Enter</span>
        </div>

        <select
          aria-label="Filter by role"
          className="au-select"
          value={role ?? ""}
          onChange={(e) => setParams({ role: roleParam(e.target.value) })}
        >
          <option value="">All roles</option>
          <option value="CLIENT">Clients</option>
          <option value="BUILDER">Builders</option>
          <option value="ADMIN">Admins</option>
        </select>

        <select
          aria-label="Filter by status"
          className="au-select"
          value={status ?? ""}
          onChange={(e) => setParams({ status: statusParam(e.target.value) })}
        >
          <option value="">All statuses</option>
          <option value="ACTIVE">Active</option>
          <option value="BLOCKED">Blocked</option>
        </select>

        <button type="submit" className="btn btn-sec">
          Search
        </button>

        {hasFilters && (
          <button type="button" className="btn btn-sec" onClick={clearFilters}>
            Clear filters
          </button>
        )}
      </form>

      {query.isError ? (
        <ErrorState
          {...errorStateFor("We could not load users", query.error)}
          onRetry={() => void query.refetch()}
        />
      ) : query.isPending ? (
        <div className="card pad">
          <Skeleton className="h-48" />
        </div>
      ) : items.length === 0 ? (
        <EmptyState
          title={hasFilters ? "No users match" : "No users yet"}
          description={
            hasFilters
              ? "Try another name, email, role, or status."
              : "Registered accounts will appear here."
          }
          action={
            hasFilters ? (
              <button type="button" className="btn btn-sec" onClick={clearFilters}>
                Clear filters
              </button>
            ) : undefined
          }
        />
      ) : (
        <section className="card" style={{ overflow: "hidden" }}>
          <div className="tablebox">
            <table aria-label="Users">
              <thead>
                <tr>
                  <th scope="col">User</th>
                  <th scope="col">Joined</th>
                  <th scope="col">Role</th>
                  <th scope="col">Status</th>
                  <th scope="col">
                    <span className="sr-only">Actions</span>
                  </th>
                </tr>
              </thead>
              <tbody>
                {items.map((u, i) => {
                  const isSelf = u.id === currentUser?.id;
                  return (
                    <tr key={u.id} style={{ animationDelay: `${i * 0.04}s` }}>
                      <td>
                        <div className="au-who">
                          <Avatar name={u.displayName} id={u.id} size={32} />
                          <div className="au-meta">
                            {u.role === "BUILDER" && u.builderApprovalStatus ? (
                              <Link to={`/builders/${u.id}`} className="au-name">
                                {u.displayName}
                              </Link>
                            ) : (
                              <b className="au-name">{u.displayName}</b>
                            )}
                            <span className="au-sub">{u.email}</span>
                          </div>
                        </div>
                      </td>
                      <td className="num">{formatShortDate(u.createdAt)}</td>
                      <td>
                        {ROLE_LABELS[u.role]}
                        {u.role === "BUILDER" && u.builderApprovalStatus
                          ? ` · ${statusLabel(u.builderApprovalStatus)}`
                          : ""}
                      </td>
                      <td>
                        <StatusPill status={u.status} />
                      </td>
                      <td>
                        <div className="au-actions">
                          {isSelf ? (
                            <span className="au-you">You</span>
                          ) : u.status === "ACTIVE" ? (
                            <button
                              type="button"
                              className="btn btn-sec"
                              onClick={() => setActionTarget({ user: u, action: "block" })}
                            >
                              <Ban aria-hidden width={15} height={15} />
                              Block
                            </button>
                          ) : (
                            <button
                              type="button"
                              className="btn btn-sec"
                              onClick={() => setActionTarget({ user: u, action: "unblock" })}
                            >
                              Unblock
                            </button>
                          )}
                        </div>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
          {meta && meta.totalPages > 1 && (
            <div className="pager">
              <span>
                Page {meta.page} of {meta.totalPages}
              </span>
              <span style={{ display: "flex", gap: 6 }}>
                <button
                  type="button"
                  className="btn btn-sec"
                  disabled={meta.page <= 1}
                  onClick={() =>
                    setParams({ page: meta.page - 1 > 1 ? String(meta.page - 1) : undefined }, true)
                  }
                >
                  Previous
                </button>
                <button
                  type="button"
                  className="btn btn-sec"
                  disabled={meta.page >= meta.totalPages}
                  onClick={() => setParams({ page: String(meta.page + 1) }, true)}
                >
                  Next
                </button>
              </span>
            </div>
          )}
        </section>
      )}

      <ConfirmDialog
        open={actionTarget !== null}
        onOpenChange={(open) => {
          if (!open) setActionTarget(null);
        }}
        title={
          actionTarget
            ? actionTarget.action === "block"
              ? `Block ${actionTarget.user.displayName}?`
              : `Unblock ${actionTarget.user.displayName}?`
            : ""
        }
        description={
          actionTarget
            ? actionTarget.action === "block"
              ? `${actionTarget.user.displayName} (${actionTarget.user.email}) will be signed out immediately and unable to sign in until unblocked.`
              : `${actionTarget.user.displayName} (${actionTarget.user.email}) will be able to sign in and use the marketplace again.`
            : undefined
        }
        confirmLabel={actionTarget?.action === "block" ? "Block user" : "Unblock user"}
        cancelLabel="Cancel"
        tone={actionTarget?.action === "block" ? "danger" : "primary"}
        pending={pendingAction}
        onConfirm={confirmAction}
      />
    </Page>
  );
}
