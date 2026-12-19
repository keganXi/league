import React from "react";
import { PlayerStyleBadge } from "../store/player";

const BADGE_STYLES: Record<PlayerStyleBadge["name"], string> = {
  Carrier: "border-emerald-400/40 bg-emerald-400/10 text-emerald-300",
  Dribbler: "border-sky-400/40 bg-sky-400/10 text-sky-300",
  Playmaker: "border-violet-400/40 bg-violet-400/10 text-violet-300",
  "Ball Winner": "border-amber-400/40 bg-amber-400/10 text-amber-300",
  Destroyer: "border-rose-400/40 bg-rose-400/10 text-rose-300",
  "Ball Playing CB": "border-cyan-400/40 bg-cyan-400/10 text-cyan-300",
};

const BADGE_LABELS: Record<PlayerStyleBadge["name"], string> = {
  Carrier: "Carrier",
  Dribbler: "Dribbler",
  Playmaker: "Playmaker",
  "Ball Winner": "Ball Winner",
  Destroyer: "Destroyer",
  "Ball Playing CB": "Ball Playing CB",
};

const BadgeIcon: React.FC<{ name: PlayerStyleBadge["name"] }> = ({ name }) => {
  if (name === "Carrier") {
    return (
      <svg viewBox="0 0 20 20" aria-hidden="true" className="h-3.5 w-3.5" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round">
        <path d="M3 14.5 8 9.5l3 3L17 6.5" />
        <path d="M11.5 6.5H17v5.5" />
        <path d="M3 17h14" opacity=".55" />
      </svg>
    );
  }

  if (name === "Dribbler") {
    return (
      <svg viewBox="0 0 20 20" aria-hidden="true" className="h-3.5 w-3.5" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
        <circle cx="10" cy="10" r="7.2" />
        <path d="m7.5 7.2 2.5-1.4 2.5 1.4-.5 2.9H8zM7.5 7.2 5 6.3M12.5 7.2 15 6.3M8 10.1l-1.2 3.2 2 1.9M12 10.1l1.2 3.2-2 1.9" />
      </svg>
    );
  }

  if (name === "Ball Playing CB") {
    return (
      <svg viewBox="0 0 20 20" aria-hidden="true" className="h-3.5 w-3.5" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round">
        <path d="M3 10h5M8 10l-2.5-2.5M8 10l-2.5 2.5" />
        <path d="M9 5.5h7.5v9H9z" />
        <path d="M12 8.5h2.5M12 11.5h2.5" />
      </svg>
    );
  }

  if (name === "Destroyer") {
    return (
      <svg viewBox="0 0 20 20" aria-hidden="true" className="h-3.5 w-3.5" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round">
        <path d="M4 3.5 16 16.5M16 3.5 4 16.5" />
        <path d="m3 6 3-3M14 17l3-3M17 6l-3-3M6 17l-3-3" />
      </svg>
    );
  }

  if (name === "Playmaker") {
    return (
      <svg viewBox="0 0 20 20" aria-hidden="true" className="h-3.5 w-3.5" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round">
        <circle cx="4" cy="10" r="1.8" />
        <circle cx="15.8" cy="4" r="1.8" />
        <circle cx="15.8" cy="16" r="1.8" />
        <path d="m5.8 9.2 8.2-4M5.8 10.8l8.2 4" />
      </svg>
    );
  }

  return (
    <svg viewBox="0 0 20 20" aria-hidden="true" className="h-3.5 w-3.5" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round">
      <path d="M10 2.5 16.5 5v4.7c0 3.7-2.6 6.2-6.5 7.8-3.9-1.6-6.5-4.1-6.5-7.8V5L10 2.5Z" />
      <path d="m6.8 9.8 2.1 2.1 4.4-4.5" />
    </svg>
  );
};

const CombinedBadgeIcon: React.FC = () => (
  <svg viewBox="0 0 20 20" aria-hidden="true" className="h-3.5 w-3.5" fill="currentColor">
    <circle cx="6" cy="6" r="2.1" />
    <circle cx="14" cy="6" r="2.1" />
    <circle cx="6" cy="14" r="2.1" />
    <circle cx="14" cy="14" r="2.1" />
  </svg>
);

const PlayerStyleBadges: React.FC<{ badges?: PlayerStyleBadge[] }> = ({ badges = [] }) => {
  if (!badges.length) return null;

  if (badges.length > 1) {
    const tooltip = badges
      .map((badge) => `${badge.name} · ${badge.rating.toFixed(1)} average (${badge.attributes.join(" + ")})`)
      .join("\n");

    return (
      <span
        role="img"
        aria-label={`Player styles: ${badges.map((badge) => badge.name).join(", ")}`}
        title={tooltip}
        className="inline-flex h-5 w-5 items-center justify-center rounded-full border border-slate-400/40 bg-slate-400/10 text-slate-200"
      >
        <CombinedBadgeIcon />
      </span>
    );
  }

  const badge = badges[0];
  return (
    <span
      role="img"
      aria-label={BADGE_LABELS[badge.name]}
      title={`${badge.name} · ${badge.rating.toFixed(1)} average (${badge.attributes.join(" + ")})`}
      className={`inline-flex h-5 w-5 items-center justify-center rounded-full border ${BADGE_STYLES[badge.name]}`}
    >
      <BadgeIcon name={badge.name} />
    </span>
  );
};

export default PlayerStyleBadges;
