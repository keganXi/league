import React, { useEffect, useState } from "react";
import { CareerShortlist, fetchCareerShortlist } from "../../api/manager";
import { serverUrl } from "../../utils/utils";

const money = (value: number) => new Intl.NumberFormat("en-GB", {
  style: "currency", currency: "GBP", maximumFractionDigits: 0,
}).format(value || 0);

const priorityTone: Record<string, string> = {
  CRITICAL: "border-rose-300/20 bg-rose-300/[0.07] text-rose-200",
  HIGH: "border-amber-300/20 bg-amber-300/[0.07] text-amber-200",
  MEDIUM: "border-sky-300/20 bg-sky-300/[0.07] text-sky-200",
  LOW: "border-white/10 bg-white/[0.04] text-white/45",
};

const ManagerShortlist: React.FC<{ clubId: number }> = ({ clubId }) => {
  const [shortlists, setShortlists] = useState<CareerShortlist[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError("");
    fetchCareerShortlist(clubId)
      .then((data) => { if (active) setShortlists(data); })
      .catch((reason: Error) => { if (active) setError(reason.message); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [clubId]);

  const recommendations = shortlists.flatMap((item) => item.recommendations || []);

  return (
    <div className="mt-8 space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-[10px] font-semibold uppercase tracking-[0.2em] text-emerald-200/65">Recruitment centre</p>
          <h2 className="mt-1 text-2xl font-semibold tracking-tight">Club shortlist</h2>
          <p className="mt-1 max-w-2xl text-sm text-white/40">Manager-generated targets based on squad gaps, positional fit, player quality and development potential.</p>
        </div>
        <span className="rounded-full border border-emerald-300/15 bg-emerald-300/[0.06] px-3 py-1.5 text-xs text-emerald-100/80">{recommendations.length} recommendations</span>
      </div>

      {loading ? (
        <div className="rounded-2xl border border-white/[0.08] bg-[#101917] px-5 py-14 text-center text-sm text-white/40">Loading your shortlist…</div>
      ) : error ? (
        <div role="alert" className="rounded-2xl border border-rose-300/15 bg-rose-300/[0.04] px-5 py-8 text-sm text-rose-200/80">{error}</div>
      ) : recommendations.length ? (
        <section className="overflow-hidden rounded-2xl border border-white/[0.08] bg-[#101917]">
          <div className="divide-y divide-white/[0.06]">
            {recommendations.map((item) => {
              const player = item.player;
              const portrait = player.image ? player.image.startsWith("http") ? player.image : `${serverUrl}${player.image}` : "";
              return (
                <article key={item.id} className="flex flex-wrap items-center gap-4 p-4 transition hover:bg-white/[0.02] sm:p-5">
                  <div className="h-14 w-14 shrink-0 overflow-hidden rounded-xl border border-white/[0.08] bg-black/20">
                    {portrait ? <img src={portrait} alt="" className="h-full w-full object-cover object-top" /> : <div className="flex h-full items-center justify-center text-xs text-white/35">{player.full_name.slice(0, 1)}</div>}
                  </div>
                  <div className="min-w-[180px] flex-1">
                    <div className="flex flex-wrap items-center gap-2">
                      <h3 className="text-sm font-semibold text-white">{player.full_name}</h3>
                      <span className={`rounded-full border px-2 py-1 text-[9px] font-semibold uppercase tracking-wider ${priorityTone[item.priority] || priorityTone.LOW}`}>{item.priority}</span>
                    </div>
                    <p className="mt-1 text-xs text-white/40">{player.club_name || "Current club"} · {player.position} · Target: {item.target_position}</p>
                    <p className="mt-2 max-w-2xl text-[11px] leading-5 text-white/45">{item.reason}</p>
                  </div>
                  <div className="grid grid-cols-3 gap-2 text-center">
                    <Metric label="Fit" value={item.fit_score.toFixed(1)} />
                    <Metric label="Current" value={item.current_overall.toFixed(1)} />
                    <Metric label="Ceiling" value={item.projected_ceiling.toFixed(1)} />
                  </div>
                  <div className="min-w-[125px] text-right">
                    <p className="text-[9px] font-semibold uppercase tracking-wider text-white/35">Market value</p>
                    <p className="mt-1 text-sm font-semibold tabular-nums text-white/85">{money(item.market_value)}</p>
                    <p className="mt-1 text-[10px] text-white/35">Est. upfront {money(item.estimated_upfront)}</p>
                    <p className="mt-1 text-[9px] uppercase tracking-wider text-emerald-200/55">{item.window === "JANUARY" ? "January window" : "Summer window"}</p>
                  </div>
                </article>
              );
            })}
          </div>
        </section>
      ) : (
        <div className="rounded-2xl border border-dashed border-white/[0.1] bg-white/[0.015] px-6 py-16 text-center">
          <h3 className="text-sm font-semibold text-white/75">Your shortlist is being prepared</h3>
          <p className="mx-auto mt-2 max-w-md text-xs leading-5 text-white/40">Manager recommendations will appear here when the scouting process generates targets for your club.</p>
        </div>
      )}
    </div>
  );
};

const Metric: React.FC<{ label: string; value: string }> = ({ label, value }) => (
  <div className="min-w-[58px] rounded-xl border border-white/[0.07] bg-black/20 px-3 py-2">
    <p className="text-sm font-semibold tabular-nums text-white">{value}</p>
    <p className="mt-1 text-[8px] font-semibold uppercase tracking-wider text-white/35">{label}</p>
  </div>
);

export default ManagerShortlist;
