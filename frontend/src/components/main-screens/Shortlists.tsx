import React, { useEffect, useMemo, useState } from "react";

import { fetchShortlists } from "../../api/player";
import { ClubShortlist, ScoutingWindow } from "../../store/shortlist";
import { LeagueChoicesList, mediaUrl } from "../../utils/utils";

const priorityRank = {
  CRITICAL: 0,
  HIGH: 1,
  MEDIUM: 2,
  LOW: 3,
};

const priorityStyle = {
  CRITICAL: "bg-red-900/70 text-red-200",
  HIGH: "bg-orange-900/70 text-orange-200",
  MEDIUM: "bg-yellow-900/70 text-yellow-200",
  LOW: "bg-zinc-700 text-zinc-300",
};

const money = (value: number) => `£${Math.round(value || 0).toLocaleString("en-GB")}`;

const Shortlists: React.FC = () => {
  const [league, setLeague] = useState<string>("Premier League");
  const [window, setWindow] = useState<ScoutingWindow>("JANUARY");
  const [shortlists, setShortlists] = useState<ClubShortlist[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string>("");

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError("");
    fetchShortlists(league, window)
      .then((data: ClubShortlist[]) => {
        if (active) setShortlists(data);
      })
      .catch(() => {
        if (active) setError("Unable to load scouting shortlists. Please try again.");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [league, window]);

  const clubsWithTargets = useMemo(
    () => shortlists
      .map((shortlist) => ({
        ...shortlist,
        recommendations: [...(shortlist.recommendations || [])].sort(
          (a, b) =>
            priorityRank[a.priority] - priorityRank[b.priority] ||
            b.fit_score - a.fit_score,
        ),
      })),
    [shortlists],
  );

  return (
    <div className="w-full h-[490px] overflow-y-auto text-white px-3 py-4 space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-semibold">Manager Shortlists</h2>
          <p className="text-xs text-zinc-400 mt-1">
            Targets are generated from squad needs, tactical fit and club resources.
          </p>
        </div>
        <div className="flex gap-2">
          <select
            value={league}
            onChange={(event) => setLeague(event.currentTarget.value)}
            className="bg-zinc-800 border border-zinc-700 rounded-md px-3 py-2 text-sm"
          >
            {LeagueChoicesList.filter((item) => item !== "Free Agents").map((item) => (
              <option value={item} key={item}>{item}</option>
            ))}
          </select>
          <select
            value={window}
            onChange={(event) => setWindow(event.currentTarget.value as ScoutingWindow)}
            className="bg-zinc-800 border border-zinc-700 rounded-md px-3 py-2 text-sm"
          >
            <option value="JANUARY">January window</option>
            <option value="SUMMER">Summer window</option>
          </select>
        </div>
      </div>

      {loading && <p className="text-sm text-zinc-400">Loading scouting reports…</p>}
      {!loading && error && <p className="text-sm text-red-300">{error}</p>}
      {!loading && !error && clubsWithTargets.length === 0 && (
        <div className="rounded-lg border border-zinc-700 bg-zinc-900/70 p-6">
          <p className="font-semibold">No scouting shortlists yet</p>
          <p className="text-sm text-zinc-400 mt-2">
            The {window === "JANUARY" ? "January" : "summer"} scouting round is generated
            after gameweek {window === "JANUARY" ? "18" : "19"} is completed.
          </p>
        </div>
      )}

      {clubsWithTargets.map((shortlist) => (
        <section key={shortlist.id} className="rounded-lg border border-zinc-700 bg-zinc-900/70 overflow-hidden">
          <details className="group">
          <summary className="flex cursor-pointer list-none items-center justify-between px-4 py-3 bg-zinc-800/80">
            <h3 className="font-semibold">{shortlist.club_name}</h3>
            <span className="text-xs text-zinc-400">
              {shortlist.recommendations.length} targets
            </span>
          </summary>
          <div className="divide-y divide-zinc-800">
            {shortlist.recommendations.length === 0 && (
              <p className="p-4 text-sm text-zinc-500">No suitable targets identified for this window.</p>
            )}
            {shortlist.recommendations.map((item) => (
              <article key={item.id} className="p-4 flex gap-4">
                <img
                  src={"http://localhost:8000".concat(item.player.image || "")}
                  alt={item.player.full_name}
                  className="w-12 h-14 object-cover rounded-md bg-zinc-800"
                />
                <div className="min-w-0 flex-1">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="font-semibold">{item.player.full_name}</span>
                    <span className="text-xs text-zinc-400">{item.target_position}</span>
                    <span className="text-xs text-zinc-500">{item.player.club_name || "Free agent"}</span>
                    <span className="text-xs text-zinc-500">{item.player.transfer_status}</span>
                    <span className={`text-[10px] uppercase tracking-wide px-2 py-1 rounded ${priorityStyle[item.priority]}`}>
                      {item.priority}
                    </span>
                    {item.season_start - item.player.age <= 22 && item.projected_ceiling - item.current_overall >= 0.7 && (
                      <span className="text-[10px] uppercase tracking-wide px-2 py-1 rounded bg-sky-900/70 text-sky-200">Development prospect</span>
                    )}
                  </div>
                  <div className="flex flex-wrap gap-x-4 gap-y-1 text-xs text-zinc-300 mt-2">
                    <span>Scout score <b>{item.fit_score.toFixed(1)}</b></span>
                    <span>Position OVR <b>{item.current_overall.toFixed(1)}</b></span>
                    <span>Projected ceiling <b>{item.projected_ceiling.toFixed(1)}</b></span>
                    <span>Market value <b>{money(item.market_value)}</b></span>
                    <span className={item.value_change_amount > 0 ? "text-emerald-300" : item.value_change_amount < 0 ? "text-red-300" : "text-zinc-300"}>
                      Value change <b>{item.value_change_amount > 0 ? "+" : item.value_change_amount < 0 ? "-" : ""}{money(Math.abs(item.value_change_amount))} ({item.value_change_percent > 0 ? "+" : ""}{item.value_change_percent.toFixed(1)}%)</b>
                    </span>
                    <span>Estimated fee <b>{money(item.estimated_fee)}</b></span>
                    <span>Up front <b>{money(item.estimated_upfront)}</b></span>
                  </div>
                  <p className="text-xs leading-relaxed text-zinc-400 mt-2">{item.reason}</p>
                </div>
              </article>
            ))}
          </div>
          </details>
        </section>
      ))}
    </div>
  );
};

export default Shortlists;
