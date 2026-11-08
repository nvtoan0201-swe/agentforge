import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { api, unwrap, unwrapPage } from "@/shared/api/client";
import type { components } from "@/shared/api/schema";

export type RequestRecord = components["schemas"]["Request"];
export type RequestStatus = components["schemas"]["RequestStatus"];
export type RequestSort =
  | "createdAt"
  | "-createdAt"
  | "publishedAt"
  | "-publishedAt"
  | "budgetCents"
  | "-budgetCents"
  | "deadline"
  | "-deadline";

export interface RequestFilters {
  page: number;
  pageSize: number;
  status?: RequestStatus;
  q?: string;
  minBudgetCents?: number;
  maxBudgetCents?: number;
  deadlineBefore?: string;
  sort?: RequestSort;
}

const listKey = (filters: RequestFilters) => ["requests", "list", filters] as const;
const detailKey = (requestId: string) => ["requests", "detail", requestId] as const;

export function useRequests(filters: RequestFilters) {
  return useQuery({
    queryKey: listKey(filters),
    queryFn: () =>
      unwrapPage<RequestRecord>(api.GET("/api/v1/requests", { params: { query: filters } })),
  });
}

export function useRequest(requestId: string) {
  return useQuery({
    queryKey: detailKey(requestId),
    queryFn: () =>
      unwrap<RequestRecord>(
        api.GET("/api/v1/requests/{requestId}", {
          params: { path: { requestId } },
        }),
      ),
    enabled: Boolean(requestId),
  });
}

export function useCreateRequest() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (description: string) =>
      unwrap<RequestRecord>(api.POST("/api/v1/requests", { body: { description } })),
    onSuccess: (request) => {
      queryClient.setQueryData(detailKey(request.id), request);
      void queryClient.invalidateQueries({ queryKey: ["requests", "list"] });
    },
  });
}

export function useAnswerQuestions(requestId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (answers: string[]) =>
      unwrap<RequestRecord>(
        api.POST("/api/v1/requests/{requestId}/answers", {
          params: { path: { requestId } },
          body: { answers },
        }),
      ),
    onSuccess: (request) => {
      queryClient.setQueryData(detailKey(requestId), request);
      void queryClient.invalidateQueries({ queryKey: ["requests", "list"] });
    },
  });
}

export function useUpdateRequest(requestId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (body: components["schemas"]["RequestUpdate"]) =>
      unwrap<RequestRecord>(
        api.PATCH("/api/v1/requests/{requestId}", {
          params: { path: { requestId } },
          body,
        }),
      ),
    onSuccess: (request) => {
      queryClient.setQueryData(detailKey(requestId), request);
      void queryClient.invalidateQueries({ queryKey: ["requests", "list"] });
    },
  });
}

export function usePublishRequest(requestId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: () =>
      unwrap<RequestRecord>(
        api.POST("/api/v1/requests/{requestId}/publish", {
          params: { path: { requestId } },
        }),
      ),
    onSuccess: (request) => {
      queryClient.setQueryData(detailKey(requestId), request);
      void queryClient.invalidateQueries({ queryKey: ["requests", "list"] });
    },
  });
}

export function useCancelRequest(requestId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: () =>
      unwrap<RequestRecord>(
        api.POST("/api/v1/requests/{requestId}/cancel", {
          params: { path: { requestId } },
        }),
      ),
    onSuccess: (request) => {
      queryClient.setQueryData(detailKey(requestId), request);
      void queryClient.invalidateQueries({ queryKey: ["requests", "list"] });
    },
  });
}

export type RequestProposal = components["schemas"]["Proposal"];

/** Proposals on one request, for the owner's detail page (cheapest first). */
export function useRequestProposals(requestId: string, enabled: boolean) {
  return useQuery({
    queryKey: ["proposals", "request", requestId, "detail-preview"],
    queryFn: () =>
      unwrapPage<RequestProposal>(
        api.GET("/api/v1/requests/{requestId}/proposals", {
          params: { path: { requestId }, query: { page: 1, pageSize: 5, sort: "priceCents" } },
        }),
      ),
    enabled: Boolean(requestId) && enabled,
  });
}
