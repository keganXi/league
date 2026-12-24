import React, { useEffect, useState } from "react";
import { ScoutingPlayer, ScoutingSearchResult, searchScoutingPlayers, careerRecruitmentAction, manageCareerLoan } from "../../api/manager";
import { serverUrl } from "../../utils/utils";
import PlayerStyleBadges from "../PlayerStyleBadges";

const money = (value: number) => new Intl.NumberFormat("en-GB", {
  style: "currency", currency: "GBP", maximumFractionDigits: 0,
}).format(value || 0);

const ManagerScouting: React.FC<{ careerId: number }> = ({ careerId }) => {
  const [results, setResults] = useState<ScoutingSearchResult | null>(null);
  const [league, setLeague] = useState("All leagues");
  const [position, setPosition] = useState("");
  const [clubId, setClubId] = useState("");
  const [search, setSearch] = useState("");
  const [minAge, setMinAge] = useState("16");
  const [maxAge, setMaxAge] = useState("100");
  const [minOverall, setMinOverall] = useState("0");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [page, setPage] = useState(1);
  const pageSize = 10;
  const [appliedFilters, setAppliedFilters] = useState({
    league: "All leagues", position: "", clubId: "", search: "",
    minAge: "16", maxAge: "100", minOverall: "0",
  });

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError("");
    searchScoutingPlayers(careerId, {
      league: appliedFilters.league,
      position: appliedFilters.position || undefined,
      club_id: appliedFilters.clubId ? Number(appliedFilters.clubId) : undefined,
      search: appliedFilters.search || undefined,
      min_age: appliedFilters.minAge.trim() ? Number(appliedFilters.minAge) : 16,
      max_age: appliedFilters.maxAge.trim() ? Number(appliedFilters.maxAge) : 100,
      min_overall: appliedFilters.minOverall.trim() ? Number(appliedFilters.minOverall) : 0,
    }).then((data) => {
      if (!active) return;
      setResults(data);
    }).catch((err: Error) => {
      if (active) setError(err.message);
    }).finally(() => {
      if (active) setLoading(false);
    });
    return () => { active = false; };
  }, [careerId, appliedFilters]);

  const applyFilters = () => {
    setPage(1);
    setAppliedFilters({
      league, position, clubId, search: search.trim(),
      minAge, maxAge, minOverall,
    });
  };

  const reset = () => {
    setPage(1);
    setLeague("All leagues");
    setPosition("");
    setClubId("");
    setSearch("");
    setMinAge("16");
    setMaxAge("100");
    setMinOverall("0");
  };

  const playerCount = results?.players.length || 0;
  const pageCount = Math.max(1, Math.ceil(playerCount / pageSize));
  const visiblePlayers = (results?.players || []).slice((page - 1) * pageSize, page * pageSize);

  useEffect(() => {
    setPage((current) => Math.min(current, pageCount));
  }, [pageCount]);

  return (
    <div className="mt-8 space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-[10px] font-semibold uppercase tracking-[0.2em] text-emerald-200/65">Recruitment centre</p>
          <h2 className="mt-1 text-2xl font-semibold tracking-tight">Player scouting</h2>
          <p className="mt-1 max-w-2xl text-sm text-white/40">Search players across the leagues in your database and narrow the pool to the profiles you need.</p>
        </div>
        <span className="rounded-full border border-emerald-300/15 bg-emerald-300/[0.06] px-3 py-1.5 text-xs text-emerald-100/80">{results?.total ?? 0} players found</span>
      </div>

      <section className="rounded-2xl border border-white/[0.08] bg-[#101917] p-5">
        <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
          <label className="flex flex-col gap-2 text-[10px] font-semibold uppercase tracking-wider text-white/45 xl:col-span-2">
            Search player or club
            <input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="e.g. striker name or club…" className="rounded-lg border border-white/10 bg-black/20 px-3 py-2.5 text-sm normal-case tracking-normal text-white outline-none placeholder:text-white/25 focus:border-emerald-300/40" />
          </label>
          <label className="flex flex-col gap-2 text-[10px] font-semibold uppercase tracking-wider text-white/45">
            League
            <select value={league} onChange={(event) => { setLeague(event.target.value); setClubId(""); setPosition(""); }} className="rounded-lg border border-white/10 bg-[#0b1210] px-3 py-2.5 text-sm normal-case tracking-normal text-white outline-none focus:border-emerald-300/40">
              <option value="All leagues">All leagues</option>
              {(results?.available_leagues || []).map((item) => <option key={item} value={item}>{item}</option>)}
            </select>
          </label>
          <label className="flex flex-col gap-2 text-[10px] font-semibold uppercase tracking-wider text-white/45">
            Club
            <select value={clubId} onChange={(event) => { setClubId(event.target.value); setPosition(""); }} className="rounded-lg border border-white/10 bg-[#0b1210] px-3 py-2.5 text-sm normal-case tracking-normal text-white outline-none focus:border-emerald-300/40">
              <option value="">All clubs</option>
              {(results?.available_clubs || []).map((club) => <option key={club.id} value={club.id}>{club.name}</option>)}
            </select>
          </label>
          <label className="flex flex-col gap-2 text-[10px] font-semibold uppercase tracking-wider text-white/45">
            Position
            <select value={position} onChange={(event) => setPosition(event.target.value)} className="rounded-lg border border-white/10 bg-[#0b1210] px-3 py-2.5 text-sm normal-case tracking-normal text-white outline-none focus:border-emerald-300/40">
              <option value="">All positions</option>
              {(results?.available_positions || []).map((item) => <option key={item} value={item}>{item}</option>)}
            </select>
          </label>
          <label className="flex flex-col gap-2 text-[10px] font-semibold uppercase tracking-wider text-white/45">
            Minimum age
            <input type="number" min="16" max="100" value={minAge} onChange={(event) => setMinAge(event.target.value)} className="rounded-lg border border-white/10 bg-black/20 px-3 py-2.5 text-sm text-white outline-none focus:border-emerald-300/40" />
          </label>
          <label className="flex flex-col gap-2 text-[10px] font-semibold uppercase tracking-wider text-white/45">
            Maximum age
            <input type="number" min="16" max="100" value={maxAge} onChange={(event) => setMaxAge(event.target.value)} className="rounded-lg border border-white/10 bg-black/20 px-3 py-2.5 text-sm text-white outline-none focus:border-emerald-300/40" />
          </label>
          <label className="flex flex-col gap-2 text-[10px] font-semibold uppercase tracking-wider text-white/45">
            Minimum overall
            <input type="number" min="0" max="10" step="0.1" value={minOverall} onChange={(event) => setMinOverall(event.target.value)} className="rounded-lg border border-white/10 bg-black/20 px-3 py-2.5 text-sm text-white outline-none focus:border-emerald-300/40" />
          </label>
          <div className="flex items-end gap-2 sm:col-span-2 xl:col-span-4">
            <button type="button" onClick={reset} className="rounded-lg border border-white/10 px-4 py-2.5 text-xs font-medium text-white/60 transition hover:border-white/20 hover:text-white">Reset filters</button>
            <button type="button" onClick={applyFilters} disabled={loading} className="w-fit shrink-0 rounded-lg bg-emerald-300 px-4 py-2.5 text-xs font-semibold text-[#07110d] transition hover:bg-emerald-200 disabled:cursor-not-allowed disabled:opacity-50">{loading ? "Searching…" : "Search players"}</button>
          </div>
        </div>
      </section>

      <section className="overflow-hidden rounded-2xl border border-white/[0.08] bg-[#101917]">
        <div className="flex items-center justify-between border-b border-white/[0.07] px-5 py-4">
          <div>
            <p className="text-[10px] font-semibold uppercase tracking-[0.2em] text-emerald-200/65">Player database</p>
            <h3 className="mt-1 text-sm font-semibold">{results?.league || "All leagues"}{appliedFilters.clubId ? ` · ${results?.available_clubs.find((club) => String(club.id) === appliedFilters.clubId)?.name || "Selected club"}` : ""}</h3>
          </div>
          <span className="text-[11px] text-white/35">{loading ? "Searching…" : "Sorted by overall"}</span>
        </div>
        {error && !results ? <p className="px-5 py-8 text-sm text-rose-300">{error}</p> : results ? (
          <>
          <div className="max-h-[640px] min-h-[320px] overflow-auto">
            <table className="w-full min-w-[760px] text-left">
              <thead className="sticky top-0 z-10 bg-[#101917] text-[10px] uppercase tracking-wider text-white/40">
                <tr>
                  <th className="px-5 py-3 font-semibold">Player</th>
                  <th className="px-3 py-3 font-semibold">Club</th>
                  <th className="px-3 py-3 text-center font-semibold">Age</th>
                  <th className="px-3 py-3 text-center font-semibold">Pos</th>
                  <th className="px-3 py-3 text-center font-semibold">OVR</th>
                  <th className="px-3 py-3 text-right font-semibold">Market value</th>
                  <th className="px-5 py-3 text-right font-semibold">Status</th>
                </tr>
              </thead>
              <tbody>
                {visiblePlayers.map((player) => <ScoutingPlayerRow key={player.player_id} player={player} careerId={careerId} />)}
              </tbody>
            </table>
            {playerCount === 0 && <div className="space-y-2 px-5 py-8 text-center">
              <p className="text-sm text-white/60">No players match these filters.</p>
            </div>}
          </div>
          {playerCount > 0 && <div className="flex flex-wrap items-center justify-between gap-3 border-t border-white/[0.07] px-5 py-3">
            <p className="text-[10px] text-white/40">Showing {(page - 1) * pageSize + 1}–{Math.min(page * pageSize, playerCount)} of {playerCount} players · Page {page} of {pageCount}</p>
            <div className="flex items-center gap-2">
              <button type="button" disabled={page === 1} onClick={() => setPage((current) => Math.max(1, current - 1))} className="rounded-lg border border-white/10 px-3 py-1.5 text-[10px] text-white/65 transition hover:bg-white/[0.05] disabled:cursor-not-allowed disabled:opacity-30">Previous</button>
              <button type="button" disabled={page === pageCount} onClick={() => setPage((current) => Math.min(pageCount, current + 1))} className="rounded-lg border border-white/10 px-3 py-1.5 text-[10px] text-white/65 transition hover:bg-white/[0.05] disabled:cursor-not-allowed disabled:opacity-30">Next</button>
            </div>
          </div>}
          </>
        ) : <div className="flex min-h-[320px] items-center justify-center text-sm text-white/40">Searching players…</div>}
        {error && results && <div className="border-t border-rose-300/10 px-5 py-2 text-[11px] text-rose-300">{error}</div>}
        {loading && results && <div className="border-t border-white/[0.05] px-5 py-2 text-[11px] text-emerald-200/60">Updating results…</div>}
      </section>

    </div>
  );
};

const ScoutingPlayerRow: React.FC<{ player: ScoutingPlayer; careerId: number }> = ({ player, careerId }) => {
  const [bidOpen, setBidOpen] = useState(false);
  const [loanOpen, setLoanOpen] = useState(false);
  const [bid, setBid] = useState(String(player.market_value));
  const [loanDuration, setLoanDuration] = useState("12");
  const [loanPlayingTime, setLoanPlayingTime] = useState("squad");
  const [loanWagePercent, setLoanWagePercent] = useState("50");
  const [loanRecall, setLoanRecall] = useState("window");
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");
  const runLoanApproach = async () => {
    setBusy(true); setMessage("");
    try {
      const result = await manageCareerLoan(careerId, "approach", {
        player_id: player.player_id,
        duration_gameweeks: Number(loanDuration),
        playing_time: loanPlayingTime,
        wage_contribution_percent: Number(loanWagePercent),
        recall_terms: loanRecall,
      });
      setMessage(result.message);
      setLoanOpen(false);
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Unable to approach this player for a loan.");
    } finally { setBusy(false); }
  };
  const run = async (action: "shortlist" | "offer") => {
    setBusy(true); setMessage("");
    try {
      const result = await careerRecruitmentAction(careerId, action, action === "offer" ? { player_id: player.player_id, offer_amount: Number(bid) } : { player_id: player.player_id });
      setMessage(result.message); if (action === "offer") setBidOpen(false);
    } catch (error) { setMessage(error instanceof Error ? error.message : "Action failed."); }
    finally { setBusy(false); }
  };
  return (
  <tr className="border-t border-white/[0.05] transition hover:bg-white/[0.025]">
    <td className="px-5 py-3">
      <div className="flex items-center gap-3">
        <div className="h-10 w-10 shrink-0 overflow-hidden rounded-full bg-white/[0.06]">
          {player.image ? <img src={player.image.startsWith("http") ? player.image : `${serverUrl}${player.image}`} alt="" className="h-full w-full object-cover" /> : null}
        </div>
        <div className="min-w-0">
          <div className="flex min-w-0 items-center gap-2"><p className="truncate text-sm font-medium text-white/85">{player.name}</p><PlayerStyleBadges badges={player.style_badges} /></div>
          <p className="mt-0.5 truncate text-[10px] text-white/35">{player.traits.length ? player.traits.join(" · ") : "No listed traits"}</p>
        </div>
      </div>
    </td>
    <td className="px-3 py-3 text-xs text-white/65">{player.club}</td>
    <td className="px-3 py-3 text-center text-xs tabular-nums text-white/65">{player.age}</td>
    <td className="px-3 py-3 text-center text-xs font-medium text-white/65">{player.position}</td>
    <td className="px-3 py-3 text-center"><span className="rounded-md bg-emerald-300/10 px-2 py-1 text-xs font-semibold tabular-nums text-emerald-200">{player.overall.toFixed(1)}</span></td>
    <td className="px-3 py-3 text-right text-xs tabular-nums text-white/65">{money(player.market_value)}</td>
    <td className="px-5 py-3 text-right">
      <div className="flex items-center justify-end gap-2">
        <button type="button" disabled={busy} onClick={() => run("shortlist")} className="rounded-md border border-white/10 px-2.5 py-1.5 text-[10px] font-medium text-white/65 hover:border-emerald-200/30 hover:text-emerald-100 disabled:opacity-40">Shortlist</button>
        {player.can_approach_loan && <button type="button" disabled={busy || !player.club_id} onClick={() => { setLoanOpen((open) => !open); setBidOpen(false); }} className="rounded-md border border-sky-200/25 bg-sky-200/10 px-2.5 py-1.5 text-[10px] font-semibold text-sky-100 hover:bg-sky-200/15 disabled:opacity-40">Approach loan</button>}
        <button type="button" disabled={busy || !player.club_id} onClick={() => { setBidOpen((open) => !open); setLoanOpen(false); }} className="rounded-md bg-emerald-300 px-2.5 py-1.5 text-[10px] font-semibold text-[#07110d] hover:bg-emerald-200 disabled:opacity-40">Make offer</button>
      </div>
      {loanOpen && <div className="mt-2 grid min-w-[260px] grid-cols-2 gap-2">
        <label className="text-left text-[9px] text-white/45">Duration<select value={loanDuration} onChange={(event) => setLoanDuration(event.target.value)} className="mt-1 w-full rounded-md border border-white/10 bg-[#080d0c] px-2 py-1.5 text-[10px] text-white"><option value="4">4 gameweeks</option><option value="8">8 gameweeks</option><option value="12">12 gameweeks</option><option value="38">Rest of season</option></select></label>
        <label className="text-left text-[9px] text-white/45">Playing time<select value={loanPlayingTime} onChange={(event) => setLoanPlayingTime(event.target.value)} className="mt-1 w-full rounded-md border border-white/10 bg-[#080d0c] px-2 py-1.5 text-[10px] text-white"><option value="prospect">Prospect</option><option value="squad">Squad player</option><option value="regular">Regular starter</option><option value="important">Important</option></select></label>
        <label className="text-left text-[9px] text-white/45">Wage contribution (%)<input type="number" min="0" max="100" value={loanWagePercent} onChange={(event) => setLoanWagePercent(event.target.value)} className="mt-1 w-full rounded-md border border-white/10 bg-[#080d0c] px-2 py-1.5 text-[10px] text-white" /></label>
        <label className="text-left text-[9px] text-white/45">Recall terms<select value={loanRecall} onChange={(event) => setLoanRecall(event.target.value)} className="mt-1 w-full rounded-md border border-white/10 bg-[#080d0c] px-2 py-1.5 text-[10px] text-white"><option value="immediate">Any time</option><option value="window">Transfer windows only</option><option value="none">No recall</option></select></label>
        <div className="col-span-2 flex justify-end gap-1"><button type="button" disabled={busy || !/^\d+$/.test(loanWagePercent) || Number(loanWagePercent) > 100} onClick={runLoanApproach} className="rounded-md bg-sky-200 px-2.5 py-1.5 text-[10px] font-semibold text-[#07110d] disabled:opacity-40">{busy ? "Sending…" : "Send loan approach"}</button><button type="button" disabled={busy} onClick={() => setLoanOpen(false)} className="rounded-md border border-white/10 px-2.5 py-1.5 text-[10px] text-white/60">Cancel</button></div>
      </div>}
      {bidOpen && <div className="mt-2 flex justify-end gap-1">
        <input aria-label="Transfer offer" type="number" min="1" value={bid} onChange={(event) => setBid(event.target.value)} className="w-28 rounded-md border border-white/10 bg-black/30 px-2 py-1.5 text-right text-[10px] text-white" />
        <button type="button" disabled={busy || Number(bid) <= 0} onClick={() => run("offer")} className="rounded-md border border-emerald-200/20 px-2 py-1.5 text-[10px] text-emerald-100 disabled:opacity-40">Send</button>
      </div>}
      {message && <p className="mt-1 max-w-[240px] text-right text-[9px] leading-4 text-emerald-200/70">{message}</p>}
    </td>
  </tr>
  );
};

export default ManagerScouting;
