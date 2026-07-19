import type { Conversation } from "../types";

interface SidebarProps {
  conversations: Conversation[];
  activeId: string | null;
  onSelect: (id: string) => void;
  onNewChat: () => void;
}

export function Sidebar({
  conversations,
  activeId,
  onSelect,
  onNewChat,
}: SidebarProps) {
  return (
    <aside className="sidebar">
      <div className="sidebar__header">
        <button className="sidebar__new-chat" onClick={onNewChat}>
          + New Chat
        </button>
      </div>
      <nav className="sidebar__nav">
        {conversations.map((conv) => (
          <button
            key={conv.id}
            className={`conversation-item ${activeId === conv.id ? "conversation-item--active" : ""}`}
            onClick={() => onSelect(conv.id)}
          >
            {conv.title}
          </button>
        ))}
      </nav>
    </aside>
  );
}
