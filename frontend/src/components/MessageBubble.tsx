import type { ChatMessage } from "../types";

export function MessageBubble({ message }: { message: ChatMessage }) {
  const isUser = message.role === "user";

  return (
    <div
      className={`message-row ${isUser ? "message-row--user" : "message-row--assistant"}`}
    >
      <div className="message-row__label">{isUser ? "YOU" : "Nexus"}</div>
      <div
        className={`bubble ${isUser ? "bubble--user" : "bubble--assistant"}`}
      >
        {message.content}
      </div>
    </div>
  );
}
