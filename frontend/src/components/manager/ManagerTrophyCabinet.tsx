import React, { useEffect, useMemo, useState } from "react";
import { fetchManagers } from "../../api/manager";

interface TrophyRecord {
  id: number;
  league: string;
  trophy_name: string;
  club_name?: string;
  manager_name?: string | null;
  season_start: number;
  season_end: number;
}

interface PreSeasonCupHonourRecord {
  id: number;
  cup_name: string;
  club_name: string;
  placement: "winner" | "runner_up";
  season_start: number;
  season_end: number;
  medal_awarded: boolean;
}

interface MonthlyAwardRecord {
  id: number;
  club_name: string | null;
  league: string;
  start: number;
  end: number;
  month: string;
  gameweek: number;
  wins: number;
  draws: number;
  losses: number;
  points: number;
}

interface ManagerHonours {
  id: number;
  league_trophies?: TrophyRecord[];
  monthly_awards?: MonthlyAwardRecord[];
  pre_season_cup_honours?: PreSeasonCupHonourRecord[];
}

interface Props {
  managerId: number;
  managerName: string;
}

const ManagerTrophyCabinet: React.FC<Props> = ({ managerId, managerName }) => {
  const [manager, setManager] = useState<ManagerHonours | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    setLoading(true);
    fetchManagers(undefined, managerId)
      .then((result: ManagerHonours[]) => {
        if (active) {
          const requestedManager = Array.isArray(result)
            ? result.find((item) => Number(item.id) === managerId) || null
            : null;
          setManager(requestedManager);
        }
      })
      .catch((err: Error) => { if (active) setError(err.message || "Unable to load your honours."); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [managerId]);

  const trophies = manager?.league_trophies || [];
  const awards = manager?.monthly_awards || [];
  const cupHonours = manager?.pre_season_cup_honours || [];
  const totalHonours = trophies.length + awards.length + cupHonours.length;
  const timeline = useMemo(() => [
    ...trophies.map((item) => ({
      id: `trophy-${item.id}`,
      type: "title" as const,
      title: item.trophy_name || item.league,
      detail: item.club_name || "Club",
      season: `${item.season_start}/${String(item.season_end).slice(-2)}`,
      sort: item.season_start,
    })),
    ...cupHonours.map((item) => ({
      id: "cup-" + item.id,
      type: "cup" as const,
      title: item.cup_name,
      detail: item.club_name + " · " + (item.placement === "winner" ? "Winner" : "Runner-up"),
      season: item.season_start + "/" + String(item.season_end).slice(-2),
      sort: item.season_start,
    })),
    ...awards.map((item) => {
      // Award start/end are season years (e.g. 2026/27), not the
      // calendar year in which the named month took place.
      const monthIndex = new Date(`${item.month} 1, 2000`).getMonth();
      const awardYear = monthIndex >= 6 ? item.start : item.end;
      return {
        id: `award-${item.id}`,
        type: "monthly" as const,
        title: "Manager of the Month",
        detail: item.club_name || item.league,
        season: `${item.month} ${awardYear}`,
        sort: awardYear * 12 + monthIndex,
      };
    }),
  ].sort((a, b) => b.sort - a.sort), [trophies, awards, cupHonours]);

  return (
    <section className="mt-8 space-y-6">
      <div className="relative overflow-hidden rounded-2xl border border-amber-200/15 bg-gradient-to-br from-[#211d13] via-[#151711] to-[#101714] p-6 sm:p-8">
        <div className="pointer-events-none absolute -right-12 -top-16 h-64 w-64 rounded-full bg-amber-300/[0.07] blur-3xl" />
        <div className="relative flex flex-wrap items-end justify-between gap-5">
          <div>
            <p className="text-[10px] font-semibold uppercase tracking-[0.24em] text-amber-200/55">Personal honours</p>
            <h2 className="mt-2 text-2xl font-semibold tracking-tight text-white sm:text-3xl">Trophy cabinet</h2>
            <p className="mt-2 text-sm text-white/50">Every title and monthly honour earned by {managerName}.</p>
          </div>
          <div className="flex gap-3">
            <div className="min-w-24 rounded-xl border border-white/[0.08] bg-black/20 px-4 py-3">
              <p className="text-2xl font-semibold tabular-nums text-amber-100">{trophies.length}</p>
              <p className="mt-1 text-[9px] uppercase tracking-[0.15em] text-white/40">League titles</p>
            </div>
            <div className="min-w-24 rounded-xl border border-white/[0.08] bg-black/20 px-4 py-3">
              <p className="text-2xl font-semibold tabular-nums text-white">{awards.length}</p>
              <p className="mt-1 text-[9px] uppercase tracking-[0.15em] text-white/40">Monthly awards</p>
            </div>
          </div>
        </div>
        <div className="relative mt-8 flex min-h-36 items-center justify-center rounded-xl border border-amber-100/10 bg-black/20 px-4 py-6">
          <div className="flex flex-wrap items-center justify-center gap-5 sm:gap-8">
            {trophies.length > 0 ? trophies.slice(0, 8).map((trophy) => (
              <div key={trophy.id} className="flex w-20 flex-col items-center text-center" title={trophy.trophy_name}>
                <div className="flex h-16 w-16 items-center justify-center rounded-2xl border border-amber-200/20 bg-amber-200/[0.07] text-3xl shadow-[0_8px_30px_rgba(0,0,0,0.2)]">🏆</div>
                <p className="mt-2 line-clamp-2 text-[10px] font-medium text-amber-100/80">{trophy.trophy_name}</p>
                <p className="mt-0.5 text-[9px] text-white/35">{trophy.season_start}/{String(trophy.season_end).slice(-2)}</p>
              </div>
            )) : (
              <div className="text-center">
                <div className="text-4xl opacity-40">🏆</div>
                <p className="mt-3 text-sm font-medium text-white/65">Your first trophy is waiting.</p>
                <p className="mt-1 text-xs text-white/35">Win a league title and it will be displayed here.</p>
              </div>
            )}
          </div>
        </div>
      </div>

      {cupHonours.length > 0 && (
        <div className="rounded-xl border border-amber-200/10 bg-amber-200/[0.035] p-4">
          <h3 className="text-sm font-semibold text-amber-100/85">Pre-season cup honours</h3>
          <div className="mt-3 flex flex-wrap gap-2">
            {cupHonours.map((item) => (
              <span key={item.id} className="rounded-lg border border-amber-200/15 bg-black/20 px-3 py-2 text-xs text-amber-100/75">
                {item.placement === "winner" ? "🏆" : "🥈"} {item.cup_name} · {item.placement === "winner" ? "Winner" : "Runner-up"}
              </span>
            ))}
          </div>
        </div>
      )}

      <div className="flex items-center justify-between">
        <div>
          <h3 className="text-sm font-semibold text-white">Honours history</h3>
          <p className="mt-1 text-xs text-white/40">{totalHonours} achievement{totalHonours === 1 ? "" : "s"} recorded</p>
        </div>
        <span className="rounded-full border border-white/[0.08] px-3 py-1 text-[10px] text-white/45">Newest first</span>
      </div>

      {loading ? (
        <div className="rounded-xl border border-white/[0.07] bg-white/[0.02] p-8 text-center text-sm text-white/45">Loading your honours…</div>
      ) : error ? (
        <div className="rounded-xl border border-rose-300/15 bg-rose-300/[0.04] p-5 text-sm text-rose-100/75">{error}</div>
      ) : timeline.length ? (
        <div className="overflow-hidden rounded-xl border border-white/[0.08] divide-y divide-white/[0.06]">
          {timeline.map((item) => (
            <div key={item.id} className="flex items-center gap-4 bg-white/[0.02] px-4 py-4 sm:px-5">
              <div className={`flex h-11 w-11 shrink-0 items-center justify-center rounded-xl border text-xl ${item.type === "title" || item.type === "cup" ? "border-amber-200/20 bg-amber-200/[0.07]" : "border-sky-200/15 bg-sky-200/[0.06]"}`}>
                {item.type === "title" || item.type === "cup" ? "🏆" : "★"}
              </div>
              <div className="min-w-0 flex-1">
                <p className="truncate text-sm font-medium text-white/90">{item.title}</p>
                <p className="mt-1 truncate text-xs text-white/40">{item.detail}</p>
              </div>
              <div className="shrink-0 text-right">
                <p className="text-xs font-medium text-white/65">{item.season}</p>
                <p className="mt-1 text-[9px] uppercase tracking-wider text-white/30">{item.type === "title" ? "League champion" : item.type === "cup" ? "Pre-season cup" : "Monthly honour"}</p>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="rounded-xl border border-dashed border-white/[0.1] px-5 py-10 text-center">
          <p className="text-sm font-medium text-white/70">No honours recorded yet</p>
          <p className="mt-2 text-xs text-white/35">Your achievements will appear here as your career progresses.</p>
        </div>
      )}
    </section>
  );
};

export default ManagerTrophyCabinet;
