import React, { useEffect, useMemo, useState } from "react";
import { CareerShortlist, fetchCareerShortlist, CareerRecruitmentData, fetchCareerRecruitment, careerRecruitmentAction } from "../../api/manager";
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

const ManagerShortlist: React.FC<{ careerId: number; clubId: number }> = ({ careerId, clubId }) => {
  const [shortlists, setShortlists] = useState<CareerShortlist[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [page, setPage] = useState(1);
  const [recruitment, setRecruitment] = useState<CareerRecruitmentData | null>(null);
  const [activityMessage, setActivityMessage] = useState("");
  const [revisedBids, setRevisedBids] = useState<Record<number, string>>({});
  const pageSize = 5;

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


  useEffect(() => { fetchCareerRecruitment(careerId).then(setRecruitment).catch((error: Error) => setActivityMessage(error.message)); }, [careerId]);

  const act = async (action: "unshortlist" | "counter" | "accept" | "reject", details: { player_id?: number; offer_id?: number; offer_amount?: number }) => {
    try { const result = await careerRecruitmentAction(careerId, action, details); setRecruitment(result.data); setActivityMessage(result.message); }
    catch (error) { setActivityMessage(error instanceof Error ? error.message : "Unable to complete action."); }
  };

  // A player can be recommended for multiple positional needs or windows.
  // Render one row per player while preserving all relevant target roles.
  const recommendations = useMemo(() => {
    const priorityRank: Record<string, number> = { CRITICAL: 4, HIGH: 3, MEDIUM: 2, LOW: 1 };
    type UniqueRecommendation = CareerShortlist["recommendations"][number] & { target_positions: string[]; windows: string[] };
    const unique = new Map<number, UniqueRecommendation>();
    shortlists.flatMap((item) => item.recommendations || []).forEach((recommendation) => {
      const playerId = recommendation.player.id;
      const existing = unique.get(playerId);
      if (!existing) {
        unique.set(playerId, { ...recommendation, target_positions: [recommendation.target_position], windows: [recommendation.window] });
        return;
      }
      if (!existing.target_positions.includes(recommendation.target_position)) existing.target_positions.push(recommendation.target_position);
      if (!existing.windows.includes(recommendation.window)) existing.windows.push(recommendation.window);
      const oldRank = priorityRank[existing.priority] || 0;
      const newRank = priorityRank[recommendation.priority] || 0;
      if (newRank > oldRank || (newRank === oldRank && recommendation.fit_score > existing.fit_score)) {
        unique.set(playerId, { ...recommendation, target_positions: existing.target_positions, windows: existing.windows });
      }
    });
    return Array.from(unique.values()).sort((a, b) =>
      (priorityRank[b.priority] || 0) - (priorityRank[a.priority] || 0) || b.fit_score - a.fit_score
    );
  }, [shortlists]);
  const pageCount = Math.max(1, Math.ceil(recommendations.length / pageSize));
  const visibleRecommendations = recommendations.slice((page - 1) * pageSize, page * pageSize);

  useEffect(() => { setPage(1); }, [careerId, recommendations.length]);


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

      <section className="rounded-2xl border border-white/[0.08] bg-[#101917] p-5">
        <div className="flex flex-wrap items-center justify-between gap-3"><div><p className="text-[10px] font-semibold uppercase tracking-[0.18em] text-emerald-200/60">Recruitment activity</p><h3 className="mt-1 text-base font-semibold">Your targets &amp; transfer bids</h3></div><p className="text-xs text-white/40">Available budget {money(recruitment?.available_transfer_budget || 0)}</p></div>
        {activityMessage && <p className="mt-3 text-xs text-emerald-200/70">{activityMessage}</p>}
        {(recruitment?.shortlist || []).map((target) => <div key={target.player_id} className="mt-3 flex flex-wrap items-center justify-between gap-3 border-b border-white/[0.06] pb-3"><div><p className="text-sm font-medium text-white/85">{target.name}</p><p className="text-[10px] text-white/40">{target.club} · {target.position} · {target.age} yrs · OVR {target.overall.toFixed(1)}</p></div><div className="flex items-center gap-3"><span className="text-xs text-white/60">{money(target.market_value)}</span><button type="button" onClick={() => act("unshortlist", { player_id: target.player_id })} className="rounded-md border border-white/10 px-2.5 py-1.5 text-[10px] text-white/55">Remove</button></div></div>)}
        {(recruitment?.offers || []).map((offer) => <div key={offer.id} className="mt-3 flex flex-wrap items-center justify-between gap-3 border-b border-white/[0.06] pb-3"><div><p className="text-sm font-medium text-white/85">{offer.player}</p><p className="text-[10px] text-white/40">{offer.seller_club} · Your bid {money(offer.offer_amount)}{offer.seller_counter ? " · Club counter " + money(offer.seller_counter) : ""}</p><p className="mt-1 text-[10px] text-white/50">Pay now {money(offer.upfront_amount)} · Remaining {money(offer.instalment_amount)} due summer {offer.instalment_due_season}</p><p className="text-[9px] uppercase tracking-wider text-emerald-200/60">{offer.status === "buyer_countered" ? "Club countered" : offer.status === "agreed" ? "Fee agreed" : offer.status}</p>{offer.status === "agreed" && (offer.completion_block_reason ? <p role="status" className="mt-2 max-w-xl text-[11px] leading-5 text-amber-200">Cannot complete signing: {offer.completion_block_reason}</p> : <p className="mt-2 text-[11px] text-emerald-200/75">Ready to complete signing.</p>)}</div><div className="flex gap-2">{offer.status === "buyer_countered" && <><input aria-label="Revised transfer bid" type="number" min={offer.offer_amount + 1} value={revisedBids[offer.id] || String(offer.seller_counter || offer.offer_amount)} onChange={(event) => setRevisedBids((current) => ({ ...current, [offer.id]: event.target.value }))} className="w-28 rounded-md border border-white/10 bg-black/25 px-2 py-1.5 text-right text-[10px] text-white" /><button type="button" onClick={() => act("counter", { offer_id: offer.id, offer_amount: Number(revisedBids[offer.id] || offer.seller_counter || offer.offer_amount) })} className="rounded-md border border-emerald-200/20 px-3 py-1.5 text-[10px] text-emerald-100">Revise bid</button></>}{offer.status === "agreed" && <button type="button" onClick={() => act("accept", { offer_id: offer.id })} className="rounded-md bg-emerald-300 px-3 py-1.5 text-[10px] font-semibold text-[#07110d]">Complete signing</button>}{["agreed", "buyer_countered"].includes(offer.status) && <button type="button" onClick={() => act("reject", { offer_id: offer.id })} className="rounded-md border border-rose-300/15 px-3 py-1.5 text-[10px] text-rose-200">Walk away</button>}</div></div>)}
        {recruitment && recruitment.shortlist.length === 0 && recruitment.offers.length === 0 && <p className="mt-3 text-xs text-white/35">No saved targets or active bids. Add players from Scouting.</p>}
      </section>
      {loading ? (
        <div className="rounded-2xl border border-white/[0.08] bg-[#101917] px-5 py-14 text-center text-sm text-white/40">Loading your shortlist…</div>
      ) : error ? (
        <div role="alert" className="rounded-2xl border border-rose-300/15 bg-rose-300/[0.04] px-5 py-8 text-sm text-rose-200/80">{error}</div>
      ) : recommendations.length ? (
        <section className="overflow-hidden rounded-2xl border border-white/[0.08] bg-[#101917]">
          <div className="divide-y divide-white/[0.06]">
            {visibleRecommendations.map((item) => {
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
                    <p className="mt-1 text-xs text-white/40">{player.club_name || "Current club"} · {player.position} · Target: {item.target_positions.join(", ")}</p>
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
                    <p className="mt-1 text-[9px] uppercase tracking-wider text-emerald-200/55">{item.windows.map((window) => window === "JANUARY" ? "January" : "Summer").join(" + ")} window</p>
                  </div>
                </article>
              );
            })}
          </div>
          {pageCount > 1 && (
            <div className="flex flex-wrap items-center justify-between gap-3 border-t border-white/[0.07] px-4 py-3 sm:px-5">
              <p className="text-xs text-white/40">Showing {(page - 1) * pageSize + 1}–{Math.min(page * pageSize, recommendations.length)} of {recommendations.length} players</p>
              <div className="flex items-center gap-2">
                <button type="button" disabled={page === 1} onClick={() => setPage((current) => Math.max(1, current - 1))} className="rounded-lg border border-white/[0.1] px-3 py-2 text-xs text-white/65 transition hover:bg-white/[0.05] disabled:cursor-not-allowed disabled:opacity-30">Previous</button>
                <span className="min-w-[76px] text-center text-xs tabular-nums text-white/45">Page {page} of {pageCount}</span>
                <button type="button" disabled={page === pageCount} onClick={() => setPage((current) => Math.min(pageCount, current + 1))} className="rounded-lg border border-white/[0.1] px-3 py-2 text-xs text-white/65 transition hover:bg-white/[0.05] disabled:cursor-not-allowed disabled:opacity-30">Next</button>
              </div>
            </div>
          )}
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
