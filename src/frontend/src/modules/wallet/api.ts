// TanStack Query hooks for the `wallet` endpoints (frontend-architecture.md, Sections 4 and 5).
// Other modules whose mutations move money (proposals, testchat, delivery) invalidate ["wallet"].
import { keepPreviousData, useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { api, unwrap, unwrapPage } from "@/shared/api/client";
import type { components } from "@/shared/api/schema";

export type Wallet = components["schemas"]["Wallet"];
export type Transaction = components["schemas"]["Transaction"];

export const TRANSACTIONS_PAGE_SIZE = 20;

export const walletKeys = {
  all: ["wallet"] as const,
  summary: ["wallet", "summary"] as const,
  transactions: (page: number) => ["wallet", "transactions", page] as const,
};

export function useWallet() {
  return useQuery({
    queryKey: walletKeys.summary,
    queryFn: () => unwrap(api.GET("/api/v1/wallet")),
  });
}

export function useTransactions(page: number) {
  return useQuery({
    queryKey: walletKeys.transactions(page),
    queryFn: () =>
      unwrapPage(
        api.GET("/api/v1/wallet/transactions", {
          params: { query: { page, pageSize: TRANSACTIONS_PAGE_SIZE } },
        }),
      ),
    placeholderData: keepPreviousData,
  });
}

export function useTopUpWallet() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (amountCents: number) =>
      unwrap(api.POST("/api/v1/wallet/top-up", { body: { amountCents } })),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: walletKeys.all }),
  });
}
