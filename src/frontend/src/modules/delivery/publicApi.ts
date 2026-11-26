import { useMutation, useQuery } from "@tanstack/react-query";

import { unwrap } from "@/shared/api/client";
import { publicApi } from "@/shared/api/publicClient";
import type { components } from "@/shared/api/schema";

export type PublicAgent = components["schemas"]["PublicAgent"];
export type ConversationStart = components["schemas"]["ConversationStart"];
export type ConversationStarted = components["schemas"]["ConversationStarted"];
export type VisitorMessage = components["schemas"]["VisitorMessage"];
export type Citation = components["schemas"]["Citation"];

export const publicChatKeys = {
  agent: (publicKey: string) => ["public-agent", publicKey] as const,
  messages: (publicKey: string, conversationId: string) =>
    ["public-agent", publicKey, "conversations", conversationId, "messages"] as const,
};

/** Loads the public name, welcome message, and availability of a hosted agent. */
export function usePublicAgent(publicKey: string) {
  return useQuery({
    queryKey: publicChatKeys.agent(publicKey),
    queryFn: () =>
      unwrap(
        publicApi.GET("/api/v1/public/agents/{publicKey}", {
          params: { path: { publicKey } },
        }),
      ),
    enabled: Boolean(publicKey),
    retry: false,
  });
}

/** Starts an anonymous visitor conversation and returns its id and secret token. */
export function useStartConversation(publicKey: string) {
  return useMutation({
    mutationFn: (body: ConversationStart) =>
      unwrap(
        publicApi.POST("/api/v1/public/agents/{publicKey}/conversations", {
          params: { path: { publicKey } },
          body,
        }),
      ),
  });
}

/** Restores visitor messages for an active conversation using X-Conversation-Token. */
export function useVisitorMessages(
  publicKey: string,
  conversationId: string | null,
  conversationToken: string | null,
  enabled = true,
) {
  return useQuery({
    queryKey: publicChatKeys.messages(publicKey, conversationId ?? ""),
    queryFn: () =>
      unwrap(
        publicApi.GET("/api/v1/public/agents/{publicKey}/conversations/{conversationId}/messages", {
          params: {
            path: { publicKey, conversationId: conversationId ?? "" },
            header: { "X-Conversation-Token": conversationToken ?? "" },
          },
        }),
      ),
    enabled: Boolean(enabled && publicKey && conversationId && conversationToken),
    retry: false,
  });
}

export interface SendVisitorMessageInput {
  conversationId: string;
  conversationToken: string;
  content: string;
}

/** Sends a visitor question to the hosted agent and returns the assistant reply. */
export function useSendVisitorMessage(publicKey: string) {
  return useMutation({
    mutationFn: ({ conversationId, conversationToken, content }: SendVisitorMessageInput) =>
      unwrap(
        publicApi.POST(
          "/api/v1/public/agents/{publicKey}/conversations/{conversationId}/messages",
          {
            params: {
              path: { publicKey, conversationId },
              header: { "X-Conversation-Token": conversationToken },
            },
            body: { content },
          },
        ),
      ),
  });
}
