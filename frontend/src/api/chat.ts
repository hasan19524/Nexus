import type {
  ChatApiResponse,
  Conversation,
  ConversationDetail,
} from "../types";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

export async function sendMessage(
  message: string,
  conversationId?: string,
): Promise<ChatApiResponse> {
  const res = await fetch(`${API_BASE_URL}/api/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message, conversation_id: conversationId ?? null }),
  });

  if (!res.ok) {
    const body = await res.json().catch(() => null);
    const detail = body?.detail ?? `Request failed with status ${res.status}`;
    throw new Error(detail);
  }

  return res.json();
}

export async function getConversations(): Promise<Conversation[]> {
  const res = await fetch(`${API_BASE_URL}/api/conversations`);
  if (!res.ok) throw new Error("Failed to fetch conversations");
  return res.json();
}

export async function getConversationDetails(
  id: string,
): Promise<ConversationDetail> {
  const res = await fetch(`${API_BASE_URL}/api/conversations/${id}`);
  if (!res.ok) throw new Error("Failed to fetch conversation details");
  return res.json();
}
