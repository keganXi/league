import React, { useEffect, useState } from "react";
import { ScoutingPlayer, ScoutingSearchResult, searchScoutingPlayers } from "../../api/manager";
import { serverUrl } from "../../utils/utils";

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
      console.log("[Scouting] API response:", data);
      console.log("[Scouting] Raw SQL:", data.debug?.final_query?.sql);
      console.log("[Scouting] Base player model data:", data.debug?.base_players || []);
      console.log("[Scouting] Final player model data:", data.debug?.players || []);
      setResults(data);
    }).catch((err: Error) => {
      if (active) setError(err.message);
    }).finally(() => {
      if (active) setLoading(false);
    });
    return () => { active = false; };
  }, [careerId, appliedFilters]);

  const applyFilters = () => {
    setAppliedFilters({
      league, position, clubId, search: search.trim(),
      minAge, maxAge, minOverall,
    });
  };

  const reset = () => {
    setLeague("All leagues");
    setPosition("");
    setClubId("");
    setSearch("");
    setMinAge("16");
    setMaxAge("100");
    setMinOverall("0");
  };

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
                {(results?.players || []).map((player) => <ScoutingPlayerRow key={player.player_id} player={player} />)}
              </tbody>
            </table>
            {(results?.players.length || 0) === 0 && <div className="space-y-2 px-5 py-8 text-center">
              <p className="text-sm text-white/60">No players match these filters.</p>
              {results?.counts && <p className="text-xs text-white/35">Database: {results.counts.in_league} · After club: {results.counts.after_club} · After search: {results.counts.after_search} · After position: {results.counts.after_position} · After age: {results.counts.after_age} · After overall: {results.counts.after_overall}</p>}
            </div>}
          </div>
        ) : <div className="flex min-h-[320px] items-center justify-center text-sm text-white/40">Searching players…</div>}
        {error && results && <div className="border-t border-rose-300/10 px-5 py-2 text-[11px] text-rose-300">{error}</div>}
        {loading && results && <div className="border-t border-white/[0.05] px-5 py-2 text-[11px] text-emerald-200/60">Updating results…</div>}
      </section>

      <section className="overflow-hidden rounded-2xl border border-amber-300/15 bg-[#101713]">
        <div className="border-b border-white/[0.07] px-5 py-4">
          <p className="text-[10px] font-semibold uppercase tracking-[0.2em] text-amber-200/70">Developer diagnostics</p>
          <h3 className="mt-1 text-sm font-semibold text-white/85">Raw scouting query data</h3>
          <p className="mt-1 text-xs text-white/40">The SQL and model records returned by Django for this search.</p>
        </div>
        {results?.debug ? (
          <div className="space-y-3 p-4">
            <div className="grid gap-3 sm:grid-cols-2">
              <div className="rounded-lg bg-black/25 p-3">
                <p className="text-[10px] uppercase tracking-wider text-white/40">Base queryset</p>
                <p className="mt-1 text-lg font-semibold text-white">{results.debug.base_query.count} players</p>
                <details className="mt-2">
                  <summary className="cursor-pointer text-xs text-emerald-200">Show SQL</summary>
                  <pre className="mt-2 max-h-48 overflow-auto whitespace-pre-wrap break-all rounded bg-black/40 p-3 text-[10px] text-white/65">{results.debug.base_query.sql}</pre>
                </details>
              </div>
              <div className="rounded-lg bg-black/25 p-3">
                <p className="text-[10px] uppercase tracking-wider text-white/40">Final queryset</p>
                <p className="mt-1 text-lg font-semibold text-white">{results.debug.final_query.count} players</p>
                <details className="mt-2">
                  <summary className="cursor-pointer text-xs text-emerald-200">Show SQL</summary>
                  <pre className="mt-2 max-h-48 overflow-auto whitespace-pre-wrap break-all rounded bg-black/40 p-3 text-[10px] text-white/65">{results.debug.final_query.sql}</pre>
                </details>
              </div>
            </div>
            <details>
              <summary className="cursor-pointer text-xs font-medium text-amber-100">Show base player model data ({results.debug.base_players.length})</summary>
              <pre className="mt-3 max-h-[420px] overflow-auto whitespace-pre-wrap break-all rounded-lg bg-black/40 p-4 text-[10px] leading-relaxed text-white/70">{JSON.stringify(results.debug.base_players, null, 2)}</pre>
            </details>
            <details>
              <summary className="cursor-pointer text-xs font-medium text-amber-100">Show final player model data ({results.debug.players.length})</summary>
              <pre className="mt-3 max-h-[560px] overflow-auto whitespace-pre-wrap break-all rounded-lg bg-black/40 p-4 text-[10px] leading-relaxed text-white/70">{JSON.stringify(results.debug.players, null, 2)}</pre>
            </details>
          </div>
        ) : (
          <p className="p-5 text-xs text-white/40">No debug payload was returned by the API.</p>
        )}
      </section>
    </div>
  );
};

const ScoutingPlayerRow: React.FC<{ player: ScoutingPlayer }> = ({ player }) => (
  <tr className="border-t border-white/[0.05] transition hover:bg-white/[0.025]">
    <td className="px-5 py-3">
      <div className="flex items-center gap-3">
        <div className="h-10 w-10 shrink-0 overflow-hidden rounded-full bg-white/[0.06]">
          {player.image ? <img src={player.image.startsWith("http") ? player.image : `${serverUrl}${player.image}`} alt="" className="h-full w-full object-cover" /> : null}
        </div>
        <div className="min-w-0">
          <p className="truncate text-sm font-medium text-white/85">{player.name}</p>
          <p className="mt-0.5 truncate text-[10px] text-white/35">{player.traits.length ? player.traits.join(" · ") : "No listed traits"}</p>
        </div>
      </div>
    </td>
    <td className="px-3 py-3 text-xs text-white/65">{player.club}</td>
    <td className="px-3 py-3 text-center text-xs tabular-nums text-white/65">{player.age}</td>
    <td className="px-3 py-3 text-center text-xs font-medium text-white/65">{player.position}</td>
    <td className="px-3 py-3 text-center"><span className="rounded-md bg-emerald-300/10 px-2 py-1 text-xs font-semibold tabular-nums text-emerald-200">{player.overall.toFixed(1)}</span></td>
    <td className="px-3 py-3 text-right text-xs tabular-nums text-white/65">{money(player.value)}</td>
    <td className="px-5 py-3 text-right text-[10px] text-white/45">{player.transfer_status}</td>
  </tr>
);

export default ManagerScouting;
