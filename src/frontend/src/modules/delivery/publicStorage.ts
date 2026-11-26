export interface StoredConversation {
  conversationId: string;
  conversationToken: string;
}

const STORAGE_KEY_PREFIX = "agentforge:public-chat:";

/** Builds the localStorage key for one hosted agent, containing its publicKey. */
export function publicConversationStorageKey(publicKey: string): string {
  return `${STORAGE_KEY_PREFIX}${publicKey}`;
}

/** Reads the saved visitor conversation for `publicKey`, returning null when missing or blocked. */
export function readStoredConversation(publicKey: string): StoredConversation | null {
  if (!publicKey) return null;
  try {
    const raw = window.localStorage.getItem(publicConversationStorageKey(publicKey));
    if (!raw) return null;
    const parsed = JSON.parse(raw) as Partial<StoredConversation> | null;
    if (
      !parsed ||
      typeof parsed.conversationId !== "string" ||
      parsed.conversationId.length === 0 ||
      typeof parsed.conversationToken !== "string" ||
      parsed.conversationToken.length === 0
    ) {
      return null;
    }
    return {
      conversationId: parsed.conversationId,
      conversationToken: parsed.conversationToken,
    };
  } catch {
    return null;
  }
}

/** Saves the visitor conversation id and token for `publicKey` when storage is accessible. */
export function saveStoredConversation(publicKey: string, value: StoredConversation): void {
  if (!publicKey) return;
  try {
    window.localStorage.setItem(publicConversationStorageKey(publicKey), JSON.stringify(value));
  } catch {
    // Ignore storage quota/privacy-mode errors so private windows still work.
  }
}

/** Removes any saved visitor conversation for `publicKey`. */
export function clearStoredConversation(publicKey: string): void {
  if (!publicKey) return;
  try {
    window.localStorage.removeItem(publicConversationStorageKey(publicKey));
  } catch {
    // Ignore storage access errors in private/restricted browser contexts.
  }
}
