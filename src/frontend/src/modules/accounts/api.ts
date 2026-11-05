import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { api, unwrap, unwrapPage, type PageMeta } from "@/shared/api/client";
import { isApiError } from "@/shared/api/errors";
import type { components } from "@/shared/api/schema";

export type AuthResult = components["schemas"]["AuthResult"];
export type MeRecord = components["schemas"]["Me"];
export type RegisterInput = components["schemas"]["RegisterInput"];
export type LoginInput = components["schemas"]["LoginInput"];
export type ForgotPasswordInput = components["schemas"]["ForgotPasswordInput"];
export type ResetPasswordInput = components["schemas"]["ResetPasswordInput"];
export type UpdateMeInput = components["schemas"]["UpdateMeInput"];
export type BuilderProfileRecord = components["schemas"]["BuilderProfile"];
export type BuilderProfileInput = components["schemas"]["BuilderProfileInput"];
export type ReviewRecord = components["schemas"]["Review"];

export const accountsKeys = {
  me: ["accounts", "me"] as const,
  builder: (userId: string) => ["accounts", "builder", userId] as const,
  myBuilder: (userId: string) => ["accounts", "my-builder", userId] as const,
  builderReviews: (userId: string, page: number, pageSize: number) =>
    ["accounts", "builder-reviews", userId, page, pageSize] as const,
};

export function useRegister() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (body: RegisterInput) =>
      unwrap<AuthResult>(api.POST("/api/v1/auth/register", { body })),
    onSuccess: (result) => {
      queryClient.setQueryData(accountsKeys.me, result.user);
    },
  });
}

export function useLogin() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (body: LoginInput) => unwrap<AuthResult>(api.POST("/api/v1/auth/login", { body })),
    onSuccess: (result) => {
      queryClient.setQueryData(accountsKeys.me, result.user);
    },
  });
}

export function useForgotPassword() {
  return useMutation({
    mutationFn: async (body: ForgotPasswordInput) => {
      await api.POST("/api/v1/auth/forgot-password", { body });
    },
  });
}

export function useResetPassword() {
  return useMutation({
    mutationFn: async (body: ResetPasswordInput) => {
      await api.POST("/api/v1/auth/reset-password", { body });
    },
  });
}

export function useMe(enabled = true) {
  return useQuery({
    queryKey: accountsKeys.me,
    queryFn: () => unwrap<MeRecord>(api.GET("/api/v1/users/me")),
    enabled,
  });
}

export function useUpdateMe() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (body: UpdateMeInput) => unwrap<MeRecord>(api.PATCH("/api/v1/users/me", { body })),
    onSuccess: (user) => {
      queryClient.setQueryData(accountsKeys.me, user);
    },
  });
}

export function useBuilderProfile(userId: string) {
  return useQuery({
    queryKey: accountsKeys.builder(userId),
    queryFn: () =>
      unwrap<BuilderProfileRecord>(
        api.GET("/api/v1/builders/{userId}", {
          params: { path: { userId } },
        }),
      ),
    enabled: Boolean(userId),
  });
}

/**
 * Loads the signed-in builder's own profile for editing. Returns `null` when the builder has not
 * created a profile yet (`404 NOT_FOUND`), while surfacing real network/server errors.
 */
export function useMyBuilderProfile(userId: string) {
  return useQuery({
    queryKey: accountsKeys.myBuilder(userId),
    queryFn: async (): Promise<BuilderProfileRecord | null> => {
      try {
        return await unwrap<BuilderProfileRecord>(
          api.GET("/api/v1/builders/{userId}", {
            params: { path: { userId } },
          }),
        );
      } catch (error) {
        if (isApiError(error) && error.code === "NOT_FOUND") {
          return null;
        }
        throw error;
      }
    },
    enabled: Boolean(userId),
  });
}

export function useSaveBuilderProfile(userId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (body: BuilderProfileInput) =>
      unwrap<BuilderProfileRecord>(api.PUT("/api/v1/builders/me/profile", { body })),
    onSuccess: (profile) => {
      queryClient.setQueryData(accountsKeys.myBuilder(userId), profile);
      queryClient.setQueryData(accountsKeys.builder(userId), profile);
      void queryClient.invalidateQueries({ queryKey: accountsKeys.me });
    },
  });
}

export function useBuilderReviews(userId: string, page: number, pageSize = 10) {
  return useQuery({
    queryKey: accountsKeys.builderReviews(userId, page, pageSize),
    queryFn: async (): Promise<{ data: ReviewRecord[]; meta: PageMeta }> => {
      try {
        return await unwrapPage<ReviewRecord>(
          api.GET("/api/v1/users/{userId}/reviews", {
            params: { path: { userId }, query: { page, pageSize } },
          }),
        );
      } catch (error) {
        if (isApiError(error) && error.code === "NOT_FOUND") {
          return {
            data: [],
            meta: { page, pageSize, totalItems: 0, totalPages: 0 },
          };
        }
        throw error;
      }
    },
    enabled: Boolean(userId),
  });
}
