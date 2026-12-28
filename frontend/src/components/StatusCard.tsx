import type { ReactNode } from "react";

interface StatusCardProps {
  title: string;
  badge?: string;
  badgeTone?: "ok" | "neutral" | "warn";
  children: ReactNode;
}

export function StatusCard({
  title,
  badge,
  badgeTone = "neutral",
  children,
}: StatusCardProps) {
  return (
    <section className="card">
      <header className="card-header">
        <h2 className="card-title">{title}</h2>
        {badge ? (
          <span className={`badge badge-${badgeTone}`}>{badge}</span>
        ) : null}
      </header>
      <div className="card-body">{children}</div>
    </section>
  );
}
