import React, { useEffect, useMemo, useState } from "react";
import {
  CareerStart,
  CareerTransferHubData,
  fetchCareerTransferHub,
  backfillCareerLoanListings,
  manageCareerLoan,
} from "../../api/manager";
import { serverUrl } from "../../utils/utils";

interface Props {
  career: CareerStart;
  onBack: () => void;
}

type HubTab = "overview" | "clubs" | "transfers" | "market";
type TransferFilter = "all" | "Permanent" | "Loan";

const money = (value: number) =>
  new Intl.NumberFormat("en-GB", {
    style: "currency",
    currency: "GBP",
    maximumFractionDigits: 0,
  }).format(value || 0);

const imageUrl = (path: string) =>
  path ? (path.startsWith("http") ? path : `${serverUrl}${path}`) : "";

const ManagerTransferHub: React.FC<Props> = ({ career, onBack }) => {
  const [data, setData] = useState<CareerTransferHubData | null>(null);
  const [league, setLeague] = useState("");
  const [tab, setTab] = useState<HubTab>("overview");
  const [selectedClub, setSelectedClub] = useState<number | "">("");
  const [transferListPage, setTransferListPage] = useState(1);
  const [loanListPage, setLoanListPage] = useState(1);
  const [unlistedSearch, setUnlistedSearch] = useState("");
  const [loanApproachMessage, setLoanApproachMessage] = useState("");
  const [transferFilter, setTransferFilter] = useState<TransferFilter>("all");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [debugError, setDebugError] = useState("");
  const [backfillLoading, setBackfillLoading] = useState(false);
  const [backfillMessage, setBackfillMessage] = useState("");

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError("");
    setDebugError("");
    const requestDetails = { careerId: career.career_id, league: league || "default league" };
    console.groupCollapsed("[Transfer Hub] Loading transfer activity", requestDetails);
    console.log("Request", requestDetails);
    console.groupEnd();
    fetchCareerTransferHub(career.career_id, league || undefined)
      .then((result) => {
        console.groupCollapsed("[Transfer Hub] API response", requestDetails);
        console.log("Raw API response", result);
        console.log("Response counts", {
          clubs: result.clubs?.length ?? 0,
          completedTransfers: result.transfers?.length ?? 0,
          availableTransferListings: result.available_players?.length ?? 0,
          loanListingsAndActiveLoans: result.loans?.length ?? 0,
          summary: result.summary,
        });
        console.groupEnd();
        if (!active) return;
        setData(result);
        if (!league) setLeague(result.league);
      })
      .catch((reason: Error) => {
        console.error("[Transfer Hub] API request failed", requestDetails, reason);
        if (active) {
          const message = reason.message || "Unable to load transfer activity.";
          setError(message);
          setDebugError(message);
        }
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => { active = false; };
  }, [career.career_id, league]);

  const refreshAfterLoanApproach = async (message: string) => {
    setLoanApproachMessage(message);
    try {
      const refreshed = await fetchCareerTransferHub(career.career_id, league || data?.league);
      setData(refreshed);
    } catch (reason) {
      setDebugError(reason instanceof Error ? reason.message : "Unable to refresh loan targets.");
    }
  };

  const runLoanBackfill = async () => {
    if (!data) return;
    setBackfillLoading(true);
    setBackfillMessage("");
    setDebugError("");
    try {
      const result = await backfillCareerLoanListings(career.career_id, league || data.league);
      setBackfillMessage(result.message);
      console.info("[Transfer Hub] AI loan listing backfill", result);
      const refreshed = await fetchCareerTransferHub(career.career_id, league || data.league);
      setData(refreshed);
      console.info("[Transfer Hub] Refreshed API response after loan backfill", refreshed);
    } catch (reason) {
      const message = reason instanceof Error ? reason.message : "Unable to backfill AI loan listings.";
      setDebugError(message);
      console.error("[Transfer Hub] AI loan listing backfill failed", reason);
    } finally {
      setBackfillLoading(false);
    }
  };

  const clubs = data?.clubs ?? [];
  const transfers = data?.transfers ?? [];
  const selectedClubData = clubs.find((club) => club.club_id === selectedClub);
  const filteredUnlistedLoanTargets = useMemo(() => {
    const query = unlistedSearch.trim().toLocaleLowerCase();
    return (data?.unlisted_loan_targets ?? []).filter((player) =>
      !query || player.player.toLocaleLowerCase().includes(query) || player.club.toLocaleLowerCase().includes(query) || player.position.toLocaleLowerCase().includes(query),
    );
  }, [data?.unlisted_loan_targets, unlistedSearch]);
  const transferListPageSize = 10;
  const loanListPageSize = 10;
  const loanListPageCount = Math.max(
    1,
    Math.ceil((data?.loans.length ?? 0) / loanListPageSize),
  );
  const paginatedLoans = useMemo(
    () => (data?.loans ?? []).slice(
      (loanListPage - 1) * loanListPageSize,
      loanListPage * loanListPageSize,
    ),
    [data?.loans, loanListPage],
  );
  const transferListPageCount = Math.max(
    1,
    Math.ceil((data?.available_players.length ?? 0) / transferListPageSize),
  );
  const paginatedAvailablePlayers = useMemo(
    () => (data?.available_players ?? []).slice(
      (transferListPage - 1) * transferListPageSize,
      transferListPage * transferListPageSize,
    ),
    [data?.available_players, transferListPage],
  );
  useEffect(() => {
    setTransferListPage((page) => Math.min(page, transferListPageCount));
  }, [transferListPageCount]);
  useEffect(() => {
    setLoanListPage((page) => Math.min(page, loanListPageCount));
  }, [loanListPageCount]);
  const clubTransfers = useMemo(
    () => transfers.filter((transfer) =>
      selectedClub === "" ||
      transfer.from_club_id === selectedClub ||
      transfer.to_club_id === selectedClub
    ),
    [transfers, selectedClub],
  );
  const visibleTransfers = useMemo(
    () => clubTransfers.filter((transfer) =>
      transferFilter === "all" || transfer.type === transferFilter
    ),
    [clubTransfers, transferFilter],
  );

  const tabs: { id: HubTab; label: string }[] = [
    { id: "overview", label: "Overview" },
    { id: "clubs", label: "Club activity" },
    { id: "transfers", label: "All transfers" },
    { id: "market", label: "Transfer list" },
  ];

  return (
    <main className="min-h-screen bg-[#080d0c] px-5 py-7 text-white sm:px-8 lg:px-10">
      <div className="mx-auto max-w-[1450px]">
        <button type="button" onClick={onBack} className="mb-7 text-xs text-white/45 transition hover:text-white">← Back to club headquarters</button>
        <header className="flex flex-col justify-between gap-5 border-b border-white/[0.07] pb-6 sm:flex-row sm:items-end">
          <div>
            <p className="text-[10px] font-semibold uppercase tracking-[0.22em] text-emerald-200/75">Career workspace / League activity</p>
            <h1 className="mt-2 text-3xl font-semibold tracking-tight">Transfer Hub</h1>
            <p className="mt-2 text-sm text-white/40">Track completed signings, departures and transfer spending across the league.</p>
          </div>
          <label className="flex flex-col gap-2 text-[10px] font-semibold uppercase tracking-wider text-white/40">
            League
            <select value={league} onChange={(event) => { setSelectedClub(""); setTransferListPage(1); setLeague(event.target.value); }} className="min-w-[220px] rounded-xl border border-white/10 bg-[#101917] px-4 py-3 text-sm font-medium normal-case tracking-normal text-white outline-none focus:border-emerald-300/40">
              {(data?.available_leagues ?? []).map((item) => <option key={item} value={item}>{item}</option>)}
            </select>
          </label>
        </header>

        <details open className="hidden">
          <summary className="cursor-pointer list-none px-4 py-3 text-xs font-semibold text-amber-100/85">
            <span className="mr-2">▸</span> Debug · Transfer Hub API
            <span className="ml-2 font-normal text-white/35">Console logs + response inspection</span>
          </summary>
          <div className="border-t border-amber-300/10 px-4 py-4">
            <div className="grid gap-3 text-xs sm:grid-cols-2 xl:grid-cols-4">
              <div><p className="text-[10px] uppercase tracking-wider text-white/35">Career ID</p><p className="mt-1 font-mono text-white/80">{career.career_id}</p></div>
              <div><p className="text-[10px] uppercase tracking-wider text-white/35">Selected league</p><p className="mt-1 text-white/80">{league || data?.league || "Loading…"}</p></div>
              <div><p className="text-[10px] uppercase tracking-wider text-white/35">Request status</p><p className="mt-1 text-white/80">{loading ? "Loading" : debugError ? "Failed" : data ? "Loaded" : "No response"}</p></div>
              <div><p className="text-[10px] uppercase tracking-wider text-white/35">Returned records</p><p className="mt-1 text-white/80">{data ? `${clubs.length} clubs · ${transfers.length} transfers · ${data.available_players.length} transfer listings · ${data.loans.length} loan records` : "—"}</p></div>
            </div>
            {data && <div className="mt-4 grid gap-2 rounded-lg border border-white/[0.07] bg-black/20 p-3 text-[10px] sm:grid-cols-2 xl:grid-cols-3">
              <p className="text-white/65">AI-controlled clubs in league: <strong className="text-white">{data.loan_diagnostics.ai_clubs}</strong></p>
              <p className="text-white/65">Loan listings: <strong className="text-white">{data.loan_diagnostics.listed}</strong></p>
              <p className="text-white/65">Active AI loans: <strong className="text-white">{data.loan_diagnostics.active}</strong></p>
              <p className="text-white/65">Completed AI loans: <strong className="text-white">{data.loan_diagnostics.completed}</strong></p>
              <p className="text-white/65">Market runs recorded: <strong className="text-white">{data.loan_diagnostics.processed_gameweeks.length}</strong></p>
              <p className="text-white/65">Processed GWs: <strong className="text-white">{data.loan_diagnostics.processed_gameweeks.length ? data.loan_diagnostics.processed_gameweeks.map((gw) => `GW${gw}`).join(", ") : "None"}</strong></p>
            </div>}
            <div className="mt-3 flex flex-wrap items-center gap-3">
              <button type="button" onClick={runLoanBackfill} disabled={!data || backfillLoading} className="rounded-lg border border-amber-200/20 bg-amber-200/[0.08] px-3 py-2 text-[10px] font-semibold text-amber-100 hover:bg-amber-200/[0.13] disabled:cursor-not-allowed disabled:opacity-40">
                {backfillLoading ? "Checking eligible players…" : "Backfill AI loan listings"}
              </button>
              <span className="text-[10px] text-white/35">Rechecks the latest fully completed transfer-window round. Keeps at least two available players per positional group.</span>
            </div>
            {backfillMessage && <p className="mt-3 rounded-lg border border-emerald-300/15 bg-emerald-300/[0.04] p-3 text-xs text-emerald-100">{backfillMessage}</p>}
                        {debugError && <p className="mt-3 rounded-lg border border-rose-300/15 bg-rose-300/[0.05] p-3 text-xs text-rose-200">API error: {debugError}</p>}
            {data && <div className="mt-4">
              <div className="mb-2 flex flex-wrap items-center justify-between gap-2">
                <p className="text-[10px] font-semibold uppercase tracking-wider text-white/45">Raw API response</p>
                <button type="button" onClick={() => console.log("[Transfer Hub] Current API response", data)} className="rounded-lg border border-white/10 px-3 py-1.5 text-[10px] text-white/65 hover:bg-white/[0.05]">Log response again</button>
              </div>
              <pre className="max-h-[420px] overflow-auto rounded-lg border border-white/[0.07] bg-black/35 p-3 text-[10px] leading-relaxed text-emerald-100/75">{JSON.stringify(data, null, 2)}</pre>
            </div>}
          </div>
        </details>

        <nav className="mt-6 flex flex-wrap gap-2 border-b border-white/[0.07] pb-3">
          {tabs.map((item) => (
            <button key={item.id} type="button" onClick={() => setTab(item.id)} className={`rounded-lg px-4 py-2 text-xs font-medium transition ${tab === item.id ? "bg-emerald-300/10 text-emerald-100" : "text-white/45 hover:bg-white/[0.04] hover:text-white/75"}`}>
              {item.label}
            </button>
          ))}
        </nav>

        {loading ? <p className="mt-10 text-sm text-white/40">Loading league transfer activity…</p> :
          error ? <p role="alert" className="mt-8 rounded-xl border border-rose-300/15 bg-rose-300/[0.05] p-4 text-sm text-rose-200">{error}</p> :
          data && <>
            {tab === "overview" && <>
              <section className="mt-6 grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
                {[
                  { label: "League transfer spend", value: money(data.summary.total_spend), tone: "text-emerald-200" },
                  { label: "League transfer income", value: money(data.summary.total_income), tone: "text-sky-200" },
                  { label: "League net spend", value: money(data.summary.net_spend), tone: "text-amber-200" },
                  { label: "Completed transfers", value: String(data.summary.completed_transfers), tone: "text-white" },
                ].map((item) => <div key={item.label} className="rounded-2xl border border-white/[0.08] bg-[#101917] p-5">
                  <p className="text-[10px] font-semibold uppercase tracking-wider text-white/35">{item.label}</p>
                  <p className={`mt-3 text-2xl font-semibold tracking-tight ${item.tone}`}>{item.value}</p>
                </div>)}
              </section>
              <section className="mt-6 rounded-2xl border border-white/[0.08] bg-[#101917] p-5">
                <div className="flex flex-wrap items-end justify-between gap-3">
                  <div><p className="text-[10px] font-semibold uppercase tracking-[0.18em] text-emerald-200/65">League ranking</p><h2 className="mt-1 text-lg font-semibold">Biggest spenders</h2></div>
                  <button type="button" onClick={() => setTab("clubs")} className="text-xs text-emerald-200/80 hover:text-emerald-100">View club activity →</button>
                </div>
                {clubs.length ? <div className="mt-4 divide-y divide-white/[0.06]">
                  {clubs.slice(0, 8).map((club, index) => <button key={club.club_id} type="button" onClick={() => { setSelectedClub(club.club_id); setTab("clubs"); }} className="flex w-full items-center gap-3 py-3 text-left hover:bg-white/[0.025]">
                    <span className="w-5 text-xs tabular-nums text-white/30">{index + 1}</span>
                    <div className="flex h-9 w-9 shrink-0 items-center justify-center overflow-hidden rounded-lg bg-white/[0.05]">{imageUrl(club.image) ? <img src={imageUrl(club.image)} alt="" className="h-full w-full object-contain p-1" /> : <span className="text-xs text-white/40">{club.club.slice(0, 1)}</span>}</div>
                    <span className="min-w-0 flex-1 truncate text-sm font-medium">{club.club}</span>
                    <span className="text-xs tabular-nums text-emerald-200">{money(club.transfer_spend)}</span>
                  </button>)}
                </div> : <p className="mt-5 text-sm text-white/40">No clubs found for this league.</p>}
              </section>
            </>}

            {tab === "clubs" && <>
              <section className="mt-6 overflow-hidden rounded-2xl border border-white/[0.08] bg-[#101917]">
                <div className="border-b border-white/[0.07] p-5">
                  <p className="text-[10px] font-semibold uppercase tracking-[0.18em] text-emerald-200/65">Club-by-club breakdown</p>
                  <h2 className="mt-1 text-lg font-semibold">Transfer spending & income</h2>
                  <p className="mt-1 text-xs text-white/40">Select a club to inspect its completed arrivals and departures.</p>
                </div>
                <div className="overflow-x-auto">
                  <table className="w-full min-w-[760px] text-left text-xs">
                    <thead className="bg-black/20 text-[10px] uppercase tracking-wider text-white/35"><tr><th className="px-5 py-3">Club</th><th className="px-4 py-3 text-right">In</th><th className="px-4 py-3 text-right">Out</th><th className="px-4 py-3 text-right">Spend</th><th className="px-4 py-3 text-right">Income</th><th className="px-5 py-3 text-right">Net spend</th></tr></thead>
                    <tbody className="divide-y divide-white/[0.06]">
                      {clubs.map((club) => <tr key={club.club_id} onClick={() => setSelectedClub(club.club_id)} className={`cursor-pointer transition hover:bg-white/[0.035] ${selectedClub === club.club_id ? "bg-emerald-300/[0.06]" : ""}`}>
                        <td className="px-5 py-3"><div className="flex items-center gap-3"><div className="flex h-8 w-8 items-center justify-center overflow-hidden rounded-lg bg-white/[0.05]">{imageUrl(club.image) ? <img src={imageUrl(club.image)} alt="" className="h-full w-full object-contain p-1" /> : null}</div><span className="font-medium">{club.club}</span></div></td>
                        <td className="px-4 py-3 text-right tabular-nums">{club.incoming_count}</td><td className="px-4 py-3 text-right tabular-nums">{club.outgoing_count}</td>
                        <td className="px-4 py-3 text-right tabular-nums text-emerald-200">{money(club.transfer_spend)}</td><td className="px-4 py-3 text-right tabular-nums text-sky-200">{money(club.transfer_income)}</td><td className="px-5 py-3 text-right tabular-nums">{money(club.net_spend)}</td>
                      </tr>)}
                    </tbody>
                  </table>
                </div>
              </section>
              {selectedClubData && <section className="mt-5 rounded-2xl border border-emerald-300/15 bg-[#101917] p-5">
                <div className="flex flex-wrap items-center justify-between gap-3"><div><p className="text-[10px] font-semibold uppercase tracking-wider text-emerald-200/65">Selected club</p><h3 className="mt-1 text-lg font-semibold">{selectedClubData.club}</h3></div><button type="button" onClick={() => setSelectedClub("")} className="text-xs text-white/45 hover:text-white">Clear selection</button></div>
                <div className="mt-4 grid gap-3 sm:grid-cols-3"><div><p className="text-[10px] text-white/35">Incoming spend</p><p className="mt-1 text-lg font-semibold text-emerald-200">{money(selectedClubData.transfer_spend)}</p></div><div><p className="text-[10px] text-white/35">Outgoing income</p><p className="mt-1 text-lg font-semibold text-sky-200">{money(selectedClubData.transfer_income)}</p></div><div><p className="text-[10px] text-white/35">Net spend</p><p className="mt-1 text-lg font-semibold">{money(selectedClubData.net_spend)}</p></div></div>
                <button type="button" onClick={() => setTab("transfers")} className="mt-4 text-xs text-emerald-200/80 hover:text-emerald-100">View this club's transfers →</button>
              </section>}
            </>}

            {tab === "transfers" && <>
              <section className="mt-6 flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-white/[0.08] bg-[#101917] p-4">
                <div><p className="text-[10px] font-semibold uppercase tracking-wider text-emerald-200/65">Completed deals</p><p className="mt-1 text-sm font-semibold">{visibleTransfers.length} transfers shown</p></div>
                <div className="flex flex-wrap gap-2">
                  <select aria-label="Filter by club" value={selectedClub} onChange={(event) => setSelectedClub(event.target.value ? Number(event.target.value) : "")} className="rounded-lg border border-white/10 bg-[#080d0c] px-3 py-2 text-xs text-white"><option value="">All clubs</option>{clubs.map((club) => <option key={club.club_id} value={club.club_id}>{club.club}</option>)}</select>
                  <select aria-label="Filter by transfer type" value={transferFilter} onChange={(event) => setTransferFilter(event.target.value as TransferFilter)} className="rounded-lg border border-white/10 bg-[#080d0c] px-3 py-2 text-xs text-white"><option value="all">All deal types</option><option value="Permanent">Permanent</option><option value="Loan">Loans</option></select>
                </div>
              </section>
              <section className="mt-4 overflow-hidden rounded-2xl border border-white/[0.08] bg-[#101917]">
                {visibleTransfers.length ? <div className="divide-y divide-white/[0.06]">
                  {visibleTransfers.map((transfer) => <div key={transfer.id} className="flex flex-wrap items-center gap-3 p-4 sm:px-5">
                    <div className="flex h-11 w-11 shrink-0 items-center justify-center overflow-hidden rounded-lg bg-white/[0.05]">{imageUrl(transfer.player_image) ? <img src={imageUrl(transfer.player_image)} alt="" className="h-full w-full object-cover" /> : <span className="text-xs text-white/35">{transfer.player.slice(0, 1)}</span>}</div>
                    <div className="min-w-[150px] flex-1"><p className="text-sm font-semibold">{transfer.player}</p><p className="mt-1 text-[10px] text-white/40">{transfer.position} · {transfer.from_club} → {transfer.to_club}</p><p className="mt-1 text-[9px] uppercase tracking-wider text-white/30">{transfer.type} · {transfer.date ? new Date(transfer.date).toLocaleDateString("en-GB") : "Date unavailable"}</p></div>
                    <div className="text-right"><p className="text-sm font-semibold tabular-nums text-emerald-200">{transfer.type === "Loan" ? "Loan" : transfer.fee ? money(transfer.fee) : "Free transfer"}</p><p className="mt-1 text-[9px] uppercase tracking-wider text-white/30">Transfer fee</p></div>
                  </div>)}
                </div> : <p className="p-8 text-center text-sm text-white/40">No completed transfers match these filters.</p>}
              </section>
            </>}
            {tab === "market" && <>
              <div className="mt-6 grid grid-cols-1 items-start gap-5 xl:grid-cols-2">
                <section className="min-w-0 rounded-2xl border border-white/[0.08] bg-[#101917] p-5">
                  <div className="flex flex-wrap items-end justify-between gap-3">
                    <div><p className="text-[10px] font-semibold uppercase tracking-[0.18em] text-emerald-200/65">Club Listings</p><h2 className="mt-1 text-lg font-semibold">Players available for transfer</h2><p className="mt-1 text-xs text-white/40">Surplus players listed by other clubs. Listings remain visible between windows; completed moves are reflected in the transfer feed.</p></div>
                    <span className="text-xs tabular-nums text-white/40">{data.available_players.length} available</span>
                  </div>
                  {data.available_players.length ? <div className="mt-4 divide-y divide-white/[0.06]">
                    {paginatedAvailablePlayers.map((player) => <div key={player.id} className="flex flex-wrap items-center gap-3 py-3">
                      <div className="flex h-11 w-11 shrink-0 items-center justify-center overflow-hidden rounded-lg bg-white/[0.05]">{imageUrl(player.player_image) ? <img src={imageUrl(player.player_image)} alt="" className="h-full w-full object-cover" /> : <span className="text-xs text-white/35">{player.player.slice(0, 1)}</span>}</div>
                      <div className="min-w-[150px] flex-1"><p className="text-sm font-semibold">{player.player}</p><p className="mt-1 text-[10px] text-white/40">{player.position} · Age {player.age} · {player.club}</p><p className="mt-1 text-[9px] uppercase tracking-wider text-white/30">Listed in GW{player.listed_gameweek}</p></div>
                      <p className="text-sm font-semibold tabular-nums text-emerald-200">{money(player.asking_price)}</p>
                    </div>)}
                  </div> : <p className="mt-5 text-sm text-white/40">No clubs have listed players in this league yet. Listings are generated as gameweeks are completed during transfer windows.</p>}
                  {data.available_players.length > 0 && <div className="mt-4 flex flex-wrap items-center justify-between gap-3 border-t border-white/[0.07] pt-4">
                    <p className="text-[10px] tabular-nums text-white/40">
                      Showing {(transferListPage - 1) * transferListPageSize + 1}–{Math.min(transferListPage * transferListPageSize, data.available_players.length)} of {data.available_players.length}
                    </p>
                    <div className="flex items-center gap-2">
                      <button
                        type="button"
                        onClick={() => setTransferListPage((page) => Math.max(1, page - 1))}
                        disabled={transferListPage === 1}
                        className="rounded-lg border border-white/10 px-3 py-2 text-[10px] font-medium text-white/70 transition hover:bg-white/[0.05] disabled:cursor-not-allowed disabled:opacity-30"
                      >Previous</button>
                      <span className="min-w-[64px] text-center text-[10px] tabular-nums text-white/50">
                        {transferListPage} / {transferListPageCount}
                      </span>
                      <button
                        type="button"
                        onClick={() => setTransferListPage((page) => Math.min(transferListPageCount, page + 1))}
                        disabled={transferListPage >= transferListPageCount}
                        className="rounded-lg border border-white/10 px-3 py-2 text-[10px] font-medium text-white/70 transition hover:bg-white/[0.05] disabled:cursor-not-allowed disabled:opacity-30"
                      >Next</button>
                    </div>
                  </div>}
                </section>
                <section className="min-w-0 rounded-2xl border border-white/[0.08] bg-[#101917] p-5">
                  <div className="flex flex-wrap items-end justify-between gap-3">
                    <div><p className="text-[10px] font-semibold uppercase tracking-[0.18em] text-emerald-200/65">Club Loan Activity</p><h2 className="mt-1 text-lg font-semibold">Players available and out on loan</h2><p className="mt-1 text-xs text-white/40">Clubs list surplus players and register suitable loans when another club needs cover.</p></div>
                    <span className="text-xs tabular-nums text-white/40">{data.loans.length} loan listings</span>
                  </div>
                  {data.loans.length ? <div className="mt-4 divide-y divide-white/[0.06]">
                    {paginatedLoans.map((loan) => <div key={loan.id} className="flex flex-wrap items-center gap-3 py-3">
                      <div className="flex h-11 w-11 shrink-0 items-center justify-center overflow-hidden rounded-lg bg-white/[0.05]">{imageUrl(loan.player_image) ? <img src={imageUrl(loan.player_image)} alt="" className="h-full w-full object-cover" /> : <span className="text-xs text-white/35">{loan.player.slice(0, 1)}</span>}</div>
                      <div className="min-w-[170px] flex-1"><p className="text-sm font-semibold">{loan.player}</p><p className="mt-1 text-[10px] text-white/40">{loan.position} · Age {loan.age} · {loan.parent_club}{loan.borrower_club ? ` → ${loan.borrower_club}` : ""}</p><p className="mt-1 text-[9px] uppercase tracking-wider text-white/30">{loan.status === "active" ? `Loaned GW${loan.start_gameweek}–${loan.end_gameweek}` : loan.status === "completed" ? `Completed after GW${loan.end_gameweek}` : `Listed in GW${loan.listed_gameweek}`} · {loan.playing_time} minutes · {loan.status === "listed" ? "Fee assessed on registration" : `${money(loan.loan_fee)} one-off fee`}</p></div>
                      <span className={`rounded-full px-3 py-1 text-[9px] font-semibold uppercase tracking-wider ${loan.status === "active" ? "bg-sky-300/10 text-sky-200" : loan.status === "completed" ? "bg-white/[0.06] text-white/55" : "bg-emerald-300/10 text-emerald-200"}`}>{loan.status === "active" ? "Loan active" : loan.status === "completed" ? "Loan completed" : "Available"}</span>
                      {loan.status === "listed" && <AIPlayerLoanOffer careerId={career.career_id} listing={loan} />}
                    </div>)}
                  </div> : <p className="mt-5 text-sm text-white/40">No club loan activity yet. Loan listings are generated as gameweeks are completed during transfer windows.</p>}
                  {data.loans.length > 0 && <div className="mt-4 flex flex-wrap items-center justify-between gap-3 border-t border-white/[0.07] pt-4">
                    <p className="text-[10px] tabular-nums text-white/40">
                      Showing {(loanListPage - 1) * loanListPageSize + 1}–{Math.min(loanListPage * loanListPageSize, data.loans.length)} of {data.loans.length}
                    </p>
                    <div className="flex items-center gap-2">
                      <button
                        type="button"
                        onClick={() => setLoanListPage((page) => Math.max(1, page - 1))}
                        disabled={loanListPage === 1}
                        className="rounded-lg border border-white/10 px-3 py-2 text-[10px] font-medium text-white/70 transition hover:bg-white/[0.05] disabled:cursor-not-allowed disabled:opacity-30"
                      >Previous</button>
                      <span className="min-w-[64px] text-center text-[10px] tabular-nums text-white/50">
                        {loanListPage} / {loanListPageCount}
                      </span>
                      <button
                        type="button"
                        onClick={() => setLoanListPage((page) => Math.min(loanListPageCount, page + 1))}
                        disabled={loanListPage >= loanListPageCount}
                        className="rounded-lg border border-white/10 px-3 py-2 text-[10px] font-medium text-white/70 transition hover:bg-white/[0.05] disabled:cursor-not-allowed disabled:opacity-30"
                      >Next</button>
                    </div>
                  </div>}
                </section>
              </div>
              <section className="mt-5 rounded-2xl border border-white/[0.08] bg-[#101917] p-5">
                <div className="flex flex-wrap items-end justify-between gap-3">
                  <div>
                    <p className="text-[10px] font-semibold uppercase tracking-[0.18em] text-sky-200/65">Direct club approaches</p>
                    <h2 className="mt-1 text-lg font-semibold">Approach players not listed for loan</h2>
                    <p className="mt-1 text-xs text-white/40">Browse AI clubs' squads and send a proposal. Each club checks its formation depth and protects its two highest-rated players in each exact position.</p>
                  </div>
                  <span className="text-xs tabular-nums text-white/40">{filteredUnlistedLoanTargets.length} players</span>
                </div>
                {loanApproachMessage && <p role="status" className="mt-3 rounded-lg border border-emerald-300/15 bg-emerald-300/[0.04] px-3 py-2 text-xs text-emerald-100/80">{loanApproachMessage}</p>}
                <input
                  type="search"
                  value={unlistedSearch}
                  onChange={(event) => setUnlistedSearch(event.target.value)}
                  placeholder="Search player, position or club…"
                  aria-label="Search unlisted loan targets"
                  className="mt-4 w-full rounded-lg border border-white/10 bg-[#080d0c] px-3 py-2 text-xs text-white placeholder:text-white/25"
                />
                {filteredUnlistedLoanTargets.length ? (
                  <div className="mt-3 divide-y divide-white/[0.06]">
                    {filteredUnlistedLoanTargets.slice(0, 30).map((player) => (
                      <div key={player.player_id} className="flex flex-wrap items-center gap-3 py-3">
                        <div className="flex h-11 w-11 shrink-0 items-center justify-center overflow-hidden rounded-lg bg-white/[0.05]">
                          {imageUrl(player.player_image) ? <img src={imageUrl(player.player_image)} alt="" className="h-full w-full object-cover" /> : <span className="text-xs text-white/35">{player.player.slice(0, 1)}</span>}
                        </div>
                        <div className="min-w-[150px] flex-1">
                          <p className="text-sm font-semibold">{player.player}</p>
                          <p className="mt-1 text-[10px] text-white/40">{player.position} · Age {player.age} · {player.club}</p>
                        </div>
                        <AIUnlistedPlayerLoanOffer careerId={career.career_id} player={player} onApproached={refreshAfterLoanApproach} />
                      </div>
                    ))}
                  </div>
                ) : (
                  <p className="mt-4 text-sm text-white/40">No unlisted AI players match this search in the selected league.</p>
                )}
                {filteredUnlistedLoanTargets.length > 30 && <p className="mt-3 text-[10px] text-white/35">Showing the first 30 matches. Refine your search to find another player.</p>}
              </section>
            </>}
          </>}
      </div>
    </main>
  );
};

const AIUnlistedPlayerLoanOffer: React.FC<{
  careerId: number;
  player: CareerTransferHubData["unlisted_loan_targets"][number];
  onApproached: (message: string) => void;
}> = ({ careerId, player, onApproached }) => {
  const [open, setOpen] = useState(false);
  const [duration, setDuration] = useState("12");
  const [playingTime, setPlayingTime] = useState("squad");
  const [wagePercent, setWagePercent] = useState("50");
  const [recall, setRecall] = useState("window");
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");

  const submit = async () => {
    setBusy(true);
    setMessage("");
    try {
      const result = await manageCareerLoan(careerId, "approach", {
        player_id: player.player_id,
        duration_gameweeks: Number(duration),
        playing_time: playingTime,
        wage_contribution_percent: Number(wagePercent),
        recall_terms: recall,
      });
      setMessage(result.message);
      setOpen(false);
      onApproached(result.message);
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Unable to approach this player.");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="w-full sm:w-auto">
      {!open ? (
        <button type="button" onClick={() => setOpen(true)} className="rounded-lg border border-sky-200/25 bg-sky-200/10 px-3 py-2 text-[10px] font-semibold text-sky-100 hover:bg-sky-200/15">Approach for loan</button>
      ) : (
        <div className="grid w-full gap-2 rounded-xl border border-white/[0.08] bg-black/15 p-3 sm:min-w-[440px] sm:grid-cols-2">
          <label className="text-[9px] text-white/45">Duration
            <select value={duration} onChange={(event) => setDuration(event.target.value)} className="mt-1 w-full rounded-md border border-white/10 bg-[#080d0c] px-2 py-2 text-[10px] text-white">
              <option value="4">4 gameweeks</option><option value="8">8 gameweeks</option><option value="12">12 gameweeks</option><option value="38">Rest of season</option>
            </select>
          </label>
          <label className="text-[9px] text-white/45">Expected playing time
            <select value={playingTime} onChange={(event) => setPlayingTime(event.target.value)} className="mt-1 w-full rounded-md border border-white/10 bg-[#080d0c] px-2 py-2 text-[10px] text-white">
              <option value="prospect">Prospect</option><option value="squad">Squad player</option><option value="regular">Regular starter</option><option value="important">Important</option>
            </select>
          </label>
          <label className="text-[9px] text-white/45">Wages paid by your club (%)
            <input type="number" min="0" max="100" value={wagePercent} onChange={(event) => setWagePercent(event.target.value)} className="mt-1 w-full rounded-md border border-white/10 bg-[#080d0c] px-2 py-2 text-[10px] text-white" />
          </label>
          <label className="text-[9px] text-white/45">Recall conditions
            <select value={recall} onChange={(event) => setRecall(event.target.value)} className="mt-1 w-full rounded-md border border-white/10 bg-[#080d0c] px-2 py-2 text-[10px] text-white">
              <option value="immediate">Any time</option><option value="window">Transfer windows only</option><option value="none">No recall</option>
            </select>
          </label>
          <div className="flex items-center gap-2 sm:col-span-2">
            <button type="button" disabled={busy || !/^\d+$/.test(wagePercent) || Number(wagePercent) < 0 || Number(wagePercent) > 100} onClick={submit} className="rounded-lg bg-sky-200 px-3 py-2 text-[10px] font-semibold text-[#07110d] disabled:opacity-40">{busy ? "Sending…" : "Send loan approach"}</button>
            <button type="button" disabled={busy} onClick={() => setOpen(false)} className="rounded-lg border border-white/10 px-3 py-2 text-[10px] text-white/60">Cancel</button>
          </div>
        </div>
      )}
      {message && <p role="status" className="mt-2 text-[10px] leading-4 text-emerald-200/75">{message}</p>}
    </div>
  );
};

const AIPlayerLoanOffer: React.FC<{
  careerId: number;
  listing: CareerTransferHubData["loans"][number];
}> = ({ careerId, listing }) => {
  const [open, setOpen] = useState(false);
  const [duration, setDuration] = useState(String(listing.duration_gameweeks || 12));
  const [playingTime, setPlayingTime] = useState(listing.playing_time || "prospect");
  const [wagePercent, setWagePercent] = useState(String(listing.wage_contribution_percent ?? 50));
  const [recall, setRecall] = useState(listing.recall_terms || "window");
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");

  const submit = async () => {
    setBusy(true);
    setMessage("");
    try {
      const result = await manageCareerLoan(careerId, "approach", {
        ai_listing_id: listing.id,
        duration_gameweeks: Number(duration),
        playing_time: playingTime,
        wage_contribution_percent: Number(wagePercent),
        recall_terms: recall,
      });
      setMessage(result.message);
      setOpen(false);
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Unable to send the loan offer.");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="w-full border-t border-white/[0.06] pt-3">
      {!open ? (
        <button type="button" onClick={() => setOpen(true)} className="rounded-lg bg-sky-200 px-3 py-2 text-[10px] font-semibold text-[#07110d] hover:bg-sky-100">Offer to loan</button>
      ) : (
        <div className="grid w-full gap-2 sm:grid-cols-2 xl:grid-cols-4">
          <label className="text-[9px] text-white/45">Duration
            <select value={duration} onChange={(event) => setDuration(event.target.value)} className="mt-1 w-full rounded-md border border-white/10 bg-[#080d0c] px-2 py-2 text-[10px] text-white">
              <option value="4">4 gameweeks</option><option value="8">8 gameweeks</option><option value="12">12 gameweeks</option><option value="38">Rest of season</option>
            </select>
          </label>
          <label className="text-[9px] text-white/45">Expected playing time
            <select value={playingTime} onChange={(event) => setPlayingTime(event.target.value)} className="mt-1 w-full rounded-md border border-white/10 bg-[#080d0c] px-2 py-2 text-[10px] text-white">
              <option value="prospect">Prospect</option><option value="squad">Squad player</option><option value="regular">Regular starter</option><option value="important">Important</option>
            </select>
          </label>
          <label className="text-[9px] text-white/45">Wages paid by your club (%)
            <input type="number" min="0" max="100" value={wagePercent} onChange={(event) => setWagePercent(event.target.value)} className="mt-1 w-full rounded-md border border-white/10 bg-[#080d0c] px-2 py-2 text-[10px] text-white" />
          </label>
          <label className="text-[9px] text-white/45">Recall conditions
            <select value={recall} onChange={(event) => setRecall(event.target.value)} className="mt-1 w-full rounded-md border border-white/10 bg-[#080d0c] px-2 py-2 text-[10px] text-white">
              <option value="immediate">Any time</option><option value="window">Transfer windows only</option><option value="none">No recall</option>
            </select>
          </label>
          <div className="flex items-center gap-2 sm:col-span-2 xl:col-span-4">
            <button type="button" disabled={busy || !/^\d+$/.test(wagePercent) || Number(wagePercent) < 0 || Number(wagePercent) > 100} onClick={submit} className="rounded-lg bg-sky-200 px-3 py-2 text-[10px] font-semibold text-[#07110d] disabled:opacity-40">{busy ? "Sending…" : "Send loan offer"}</button>
            <button type="button" disabled={busy} onClick={() => setOpen(false)} className="rounded-lg border border-white/10 px-3 py-2 text-[10px] text-white/60">Cancel</button>
          </div>
        </div>
      )}
      {message && <p role="status" className="mt-2 text-[10px] leading-4 text-emerald-200/75">{message}</p>}
    </div>
  );
};

export default ManagerTransferHub;
