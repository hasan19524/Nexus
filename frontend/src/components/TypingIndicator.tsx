export function TypingIndicator() {
  return (
    <div className="message-row message-row--assistant">
      <div className="message-row__label">Nexus</div>
      <div
        className="bubble bubble--assistant bubble--typing"
        aria-live="polite"
      >
        <span className="typing-dot" />
        <span className="typing-dot" />
        <span className="typing-dot" />
        <span className="sr-only">Generating response…</span>
      </div>
    </div>
  );
}
