interface HeaderProps {
  connectionState: "checking" | "online" | "offline";
  modelName: string;
  isGenerating: boolean;
}

const STATUS_COPY: Record<HeaderProps["connectionState"], string> = {
  checking: "Checking link…",
  online: "Link established",
  offline: "Link down",
};

export function Header({
  connectionState,
  modelName,
  isGenerating,
}: HeaderProps) {
  return (
    <header className="header">
      <div className="header__brand">
        <div
          className={`status-dot status-dot--${connectionState}`}
          aria-hidden="true"
        />
        <div className="header__title">
          <span className="header__wordmark">Nexus</span>
          <span className="header__version">v0.2</span>
        </div>
      </div>

      <div className="header__meta">
        <span className={`header__status header__status--${connectionState}`}>
          {STATUS_COPY[connectionState]}
        </span>
        <span className="header__divider" aria-hidden="true">
          /
        </span>
        <span className="header__model">{modelName}</span>
      </div>

      <div
        className={`header__scanline ${isGenerating ? "header__scanline--active" : ""}`}
      />
    </header>
  );
}
