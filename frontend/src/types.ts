export type ChatMessage = {
  id?: string;
  role: "user" | "assistant" | "system";
  content: string;
};

export type Conversation = {
  id: string;
  title: string;
  created_at: string;
  updated_at?: string;
};

export type ConversationDetail = Conversation & {
  messages: ChatMessage[];
};

export type ChatApiResponse = {
  conversation_id: string;
  conversation_title: string;
  role: string;
  content: string;
};
