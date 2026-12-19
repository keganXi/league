import React from "react";
import { PlayerStyleBadge } from "../store/player";

const BADGE_STYLES: Record<PlayerStyleBadge["name"], string> = {
  Carrier: "border-emerald-400/30 bg-emerald-400/10 text-emerald-200",
  Dribbler: "border-sky-400/30 bg-sky-400/10 text-sky-200",
  Playmaker: "border-violet-400/30 bg-violet-400/10 text-violet-200",
};

const PlayerStyleBadges: React.FC<{ badges?: PlayerStyleBadge[] }> = ({ badges = [] }) => {
  if (!badges.length) return null;

  return (
    <span className="inline-flex flex-wrap items-center gap-1">
      {badges.map((badge) => (
        <span
          key={badge.name}
          title={`${badge.name} · ${badge.rating.toFixed(1)} average (${badge.attributes.join(" + ")})`}
          className={`inline-flex items-center rounded border px-1.5 py-0.5 text-[9px] font-semibold leading-none ${BADGE_STYLES[badge.name]}`}
        >
          {badge.name}
        </span>
      ))}
    </span>
  );
};

export default PlayerStyleBadges;
