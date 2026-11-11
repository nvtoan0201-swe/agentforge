import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { api, unwrap, unwrapPage } from "@/shared/api/client";
import type { components } from "@/shared/api/schema";

export type ApprovalStatus = components["schemas"]["ApprovalStatus"];
export type BuilderProfileRecord = components["schemas"]["BuilderProfile"];
export type UserRole = components["schemas"]["UserRole"];
export type UserStatus = components["schemas"]["UserStatus"];
export type AdminUserRecord = components["schemas"]["Me"];
export type TransactionType = components["schemas"]["TransactionType"];
export type AdminTransactionRecord = components["schemas"]["Transaction"];

export interface AdminBuilderFilters {
  page: number;
  pageSize: number;
  approvalStatus?: ApprovalStatus;
}

export interface AdminUserFilters {
  page: number;
  pageSize: number;
  role?: UserRole;
  status?: UserStatus;
  q?: string;
}

export interface AdminTransactionFilters {
  page: number;
  pageSize: number;
  type?: TransactionType;
  userId?: string;
  projectId?: string;
}

export const adminKeys = {
  all: ["admin"] as const,
  buildersAll: ["admin", "builders"] as const,
  builders: (filters: AdminBuilderFilters) => ["admin", "builders", filters] as const,
  usersAll: ["admin", "users"] as const,
  users: (filters: AdminUserFilters) => ["admin", "users", filters] as const,
  transactionsAll: ["admin", "transactions"] as const,
  transactions: (filters: AdminTransactionFilters) => ["admin", "transactions", filters] as const,
};

export function useAdminBuilders(filters: AdminBuilderFilters) {
  return useQuery({
    queryKey: adminKeys.builders(filters),
    queryFn: () =>
      unwrapPage<BuilderProfileRecord>(
        api.GET("/api/v1/admin/builders", { params: { query: filters } }),
      ),
  });
}

/** Total builders in one approval status across all pages (one-row page, reads `meta.totalItems`). */
export function useAdminBuilderCount(approvalStatus: ApprovalStatus) {
  const query = useAdminBuilders({ page: 1, pageSize: 1, approvalStatus });
  return query.data?.meta.totalItems;
}

export function useApproveBuilder() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (userId: string) =>
      unwrap<BuilderProfileRecord>(
        api.POST("/api/v1/admin/builders/{userId}/approve", {
          params: { path: { userId } },
        }),
      ),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: adminKeys.buildersAll });
      void queryClient.invalidateQueries({ queryKey: adminKeys.usersAll });
      void queryClient.invalidateQueries({ queryKey: ["accounts"] });
    },
  });
}

export function useRejectBuilder() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (userId: string) =>
      unwrap<BuilderProfileRecord>(
        api.POST("/api/v1/admin/builders/{userId}/reject", {
          params: { path: { userId } },
        }),
      ),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: adminKeys.buildersAll });
      void queryClient.invalidateQueries({ queryKey: adminKeys.usersAll });
      void queryClient.invalidateQueries({ queryKey: ["accounts"] });
    },
  });
}

export function useAdminUsers(filters: AdminUserFilters) {
  return useQuery({
    queryKey: adminKeys.users(filters),
    queryFn: () =>
      unwrapPage<AdminUserRecord>(api.GET("/api/v1/admin/users", { params: { query: filters } })),
  });
}

/** Total users in one status across all pages (one-row page, reads `meta.totalItems`). */
export function useAdminUserCount(status: UserStatus) {
  const query = useAdminUsers({ page: 1, pageSize: 1, status });
  return query.data?.meta.totalItems;
}

export function useBlockUser() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (userId: string) =>
      unwrap<AdminUserRecord>(
        api.POST("/api/v1/admin/users/{userId}/block", {
          params: { path: { userId } },
        }),
      ),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: adminKeys.usersAll });
    },
  });
}

export function useUnblockUser() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (userId: string) =>
      unwrap<AdminUserRecord>(
        api.POST("/api/v1/admin/users/{userId}/unblock", {
          params: { path: { userId } },
        }),
      ),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: adminKeys.usersAll });
    },
  });
}

export function useAdminTransactions(filters: AdminTransactionFilters) {
  return useQuery({
    queryKey: adminKeys.transactions(filters),
    queryFn: () =>
      unwrapPage<AdminTransactionRecord>(
        api.GET("/api/v1/admin/transactions", { params: { query: filters } }),
      ),
  });
}
