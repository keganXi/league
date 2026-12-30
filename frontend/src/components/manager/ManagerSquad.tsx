import React, { useEffect, useMemo, useState } from "react";
import { CareerPlayer, CareerStart, CareerPlayerSales, CareerSalePlayer, CareerSaleOffer, CareerLoanMarket, fetchCareerSquad, fetchCareerPlayerSales, manageCareerPlayerSale, fetchCareerLoans, manageCareerLoan, changeCareerPlayerPosition } from "../../api/manager";
import { serverUrl } from "../../utils/utils";

interface Props { career: CareerStart; onBack: () => void; initialPanel?: "squad" | "transfers"; }

const groups: Record<string, string[]> = {
  All: [],
  Goalkeepers: ["GK"],
  Defenders: ["CB", "RCB", "LCB", "RB", "LB", "RWB", "LWB"],
  Midfielders: ["CDM", "RCDM", "LCDM", "CM", "RCM", "LCM", "CAM", "LAM", "RAM"],
  Forwards: ["ST", "LS", "RS", "LW", "RW", "LM", "RM"],
};
const imageUrl = (path: string) => path ? (path.startsWith("http") ? path : `${serverUrl}${path}`) : "";
const attrLabel = (key: string) => key.replace(/_/g, " ").replace(/^./, (v) => v.toUpperCase());

const ManagerSquad: React.FC<Props> = ({ career, onBack, initialPanel = "squad" }) => {
  const [players, setPlayers] = useState<CareerPlayer[]>([]);
  const [filter, setFilter] = useState("All");
  const [selected, setSelected] = useState<CareerPlayer | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [sales, setSales] = useState<CareerPlayerSales | null>(null);
  const [saleError, setSaleError] = useState("");
  const [saleBusy, setSaleBusy] = useState(false);
  const [askingPrice, setAskingPrice] = useState("");
  const [counterAmounts, setCounterAmounts] = useState<Record<number, string>>({});
  const [salePage, setSalePage] = useState(1);
  const [loans, setLoans] = useState<CareerLoanMarket | null>(null);
  const [loanError, setLoanError] = useState("");
  const [loanBusy, setLoanBusy] = useState(false);
  const [loanOfferPage, setLoanOfferPage] = useState(1);
  const [outgoingLoanPage, setOutgoingLoanPage] = useState(1);
  const [loanDuration, setLoanDuration] = useState("12");
  const [loanPlayingTime, setLoanPlayingTime] = useState("regular");
  const [loanWageContribution, setLoanWageContribution] = useState("50");
  const [loanRecallTerms, setLoanRecallTerms] = useState("immediate");
  const [positionBusy, setPositionBusy] = useState(false);
  const [positionMessage, setPositionMessage] = useState("");
  const [positionError, setPositionError] = useState("");
  const [loanTermEdits, setLoanTermEdits] = useState<Record<number, {duration_gameweeks:number;playing_time:string;wage_contribution_percent:number;recall_terms:string;loan_fee:number}>>({});

  useEffect(() => {
    if (initialPanel === "transfers") {
      document.getElementById("transfer-hub-panel")?.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }, [initialPanel]);

  useEffect(() => {
    let active = true;
    fetchCareerSquad(career.career_id).then((data) => { if (active) setPlayers(data); })
      .catch((reason: Error) => { if (active) setError(reason.message); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [career.career_id]);

  // Match results can be completed while this screen remains mounted. Refresh
  // squad development counters whenever the manager returns to the app.
  useEffect(() => {
    let active = true;
    const refreshSquad = () => {
      if (document.visibilityState !== "visible") return;
      fetchCareerSquad(career.career_id).then((data) => {
        if (!active) return;
        setPlayers(data);
        setSelected((current) => current
          ? data.find((player) => player.id === current.id) || current
          : current);
      }).catch(() => {
        // Keep the last successful squad snapshot if a background refresh fails.
      });
    };
    window.addEventListener("focus", refreshSquad);
    document.addEventListener("visibilitychange", refreshSquad);
    return () => {
      active = false;
      window.removeEventListener("focus", refreshSquad);
      document.removeEventListener("visibilitychange", refreshSquad);
    };
  }, [career.career_id]);

  // Opening a player's profile also pulls the latest match appearances, which
  // covers in-app navigation that does not trigger a browser focus event.
  useEffect(() => {
    if (!selected) return;
    let active = true;
    fetchCareerSquad(career.career_id).then((data) => {
      if (!active) return;
      setPlayers(data);
      setSelected((current) => current && current.id === selected.id
        ? data.find((player) => player.id === selected.id) || current
        : current);
    }).catch(() => {
      // Keep the existing profile data if this refresh fails.
    });
    return () => { active = false; };
  }, [career.career_id, selected?.id]);

  useEffect(() => {
    let active = true;
    fetchCareerPlayerSales(career.career_id)
      .then((data) => { if (active) setSales(data); })
      .catch((reason: Error) => { if (active) setSaleError(reason.message); });
    return () => { active = false; };
  }, [career.career_id]);

  useEffect(() => {
    let active = true;
    fetchCareerLoans(career.career_id)
      .then((data) => { if (active) setLoans(data); })
      .catch((reason: Error) => { if (active) setLoanError(reason.message); });
    return () => { active = false; };
  }, [career.career_id]);

  const handleSaleAction = async (
    action: "list" | "delist" | "accept" | "reject" | "counter",
    playerId?: number,
    offerId?: number,
    counterAmount?: number,
  ) => {
    setSaleBusy(true);
    setSaleError("");
    try {
      const result = await manageCareerPlayerSale(
        career.career_id, action, playerId,
        action === "list" ? Number(askingPrice) : undefined,
        offerId,
        counterAmount,
      );
      setSales(result.data);
      if (action === "accept") {
        setPlayers(await fetchCareerSquad(career.career_id));
        setSelected(null);
      }
    } catch (reason) {
      setSaleError(reason instanceof Error ? reason.message : "Unable to complete this transfer action.");
    } finally {
      setSaleBusy(false);
    }
  };

  const handleLoanAction = async (
    action: "offer" | "withdraw" | "accept" | "reject" | "counter" | "recall",
    details: {
      player_id?: number;
      listing_id?: number;
      offer_id?: number;
      duration_gameweeks?: number;
      playing_time?: string;
      wage_contribution_percent?: number;
      recall_terms?: string;
      loan_fee?: number;
    } = {},
  ) => {
    setLoanBusy(true);
    setLoanError("");
    try {
      const result = await manageCareerLoan(career.career_id, action, details);
      setLoans(result.data);
      setLoanTermEdits({});
      if (action === "accept") {
        setPlayers(await fetchCareerSquad(career.career_id));
        setSelected(null);
      } else if (action === "recall") {
        setPlayers(await fetchCareerSquad(career.career_id));
      } else if (action === "offer" || action === "withdraw") {
        if (action === "offer") setSelected(null);
        if (action === "withdraw") setPlayers(await fetchCareerSquad(career.career_id));
      }
    } catch (reason) {
      setLoanError(reason instanceof Error ? reason.message : "Unable to complete this loan action.");
    } finally {
      setLoanBusy(false);
    }
  };

  const salePlayer = (playerId: number): CareerSalePlayer | undefined =>
    sales?.players.find((item) => item.id === playerId);
  const pendingOffers = sales?.players.flatMap((player) =>
    player.offers.filter((offer) => ["pending", "buyer_countered", "agreed"].includes(offer.status)).map((offer) => ({ ...offer, player }))
  ) || [];
  const currentOfferAmount = (offer: CareerSaleOffer) =>
    offer.status === "buyer_countered" && offer.buyer_counter_amount !== null
      ? offer.buyer_counter_amount
      : offer.offer_amount;
  const outgoingLoanListings = (loans?.listings || []).filter((item) => item.status === "listed");
  const outgoingLoanPageSize = 3;
  const outgoingLoanPageCount = Math.max(1, Math.ceil(outgoingLoanListings.length / outgoingLoanPageSize));
  const paginatedOutgoingLoans = outgoingLoanListings.slice(
    (outgoingLoanPage - 1) * outgoingLoanPageSize,
    outgoingLoanPage * outgoingLoanPageSize,
  );
  useEffect(() => {
    setOutgoingLoanPage((page) => Math.min(page, outgoingLoanPageCount));
  }, [outgoingLoanPageCount]);
  const loanOfferPageSize = 3;
  const loanOfferPageCount = Math.max(1, Math.ceil((loans?.incoming_offers.length || 0) / loanOfferPageSize));
  const paginatedLoanOffers = (loans?.incoming_offers || []).slice(
    (loanOfferPage - 1) * loanOfferPageSize,
    loanOfferPage * loanOfferPageSize,
  );
  useEffect(() => {
    setLoanOfferPage((page) => Math.min(page, loanOfferPageCount));
  }, [loanOfferPageCount]);
  const salePageSize = 3;
  const salePageCount = Math.max(1, Math.ceil(pendingOffers.length / salePageSize));
  const paginatedOffers = pendingOffers.slice((salePage - 1) * salePageSize, salePage * salePageSize);
  useEffect(() => {
    setSalePage((page) => Math.min(page, salePageCount));
  }, [salePageCount]);
  const formatMoney = (value: number) => new Intl.NumberFormat("en-GB", {
    style: "currency", currency: "GBP", maximumFractionDigits: 0,
  }).format(value || 0);

  const visible = useMemo(() => players.filter((player) => !groups[filter].length || groups[filter].includes(player.position)), [players, filter]);
  const average = players.length ? players.reduce((sum, player) => sum + player.overall, 0) / players.length : 0;

  return (
    <main className="min-h-screen bg-[#080d0c] px-5 py-7 text-white sm:px-8 lg:px-10">
      <div className="mx-auto max-w-[1400px]">
        <button type="button" onClick={onBack} className="mb-7 text-xs text-white/45 transition hover:text-white">← Back to club headquarters</button>
        <header className="flex flex-col justify-between gap-5 border-b border-white/[0.07] pb-6 sm:flex-row sm:items-end">
          <div><p className="text-[10px] font-semibold uppercase tracking-[0.22em] text-emerald-200/75">Squad management</p><h1 className="mt-2 text-3xl font-semibold tracking-tight">{career.club_name}</h1><p className="mt-2 text-sm text-white/40">Review your players, compare their strengths and start shaping your team.</p></div>
          <div className="flex gap-3">
            <div className="rounded-xl border border-white/[0.08] bg-white/[0.025] px-4 py-3"><p className="text-[10px] text-white/35">First-team squad</p><p className="mt-1 text-xl font-semibold">{players.length}</p></div>
            <div className="rounded-xl border border-white/[0.08] bg-white/[0.025] px-4 py-3"><p className="text-[10px] text-white/35">Average overall</p><p className="mt-1 text-xl font-semibold text-emerald-200">{average.toFixed(1)}<span className="ml-1 text-xs text-white/30">/ 10</span></p></div>
          </div>
        </header>

        <div className="mt-6 grid grid-cols-1 items-start gap-5 xl:grid-cols-[minmax(0,1.15fr)_minmax(380px,0.85fr)]">
          <section className="min-w-0 rounded-2xl border border-white/[0.08] bg-[#101917] p-5">
            <div className="mb-4">
              <p className="text-[10px] font-semibold uppercase tracking-[0.18em] text-emerald-200/65">Squad management</p>
              <h2 className="mt-1 text-lg font-semibold">First-team squad</h2>
              <p className="mt-1 text-xs text-white/40">Select a player to manage their transfer status, loan terms and attributes.</p>
            </div>
        <div className="flex flex-wrap gap-2">
          {Object.keys(groups).map((name) => <button key={name} type="button" onClick={() => setFilter(name)} className={`rounded-lg px-4 py-2 text-xs transition ${filter === name ? "bg-emerald-300 text-[#07110d]" : "border border-white/[0.08] bg-white/[0.025] text-white/55 hover:text-white"}`}>{name}</button>)}
        </div>

        {loading ? <p className="mt-10 text-sm text-white/40">Loading squad…</p> : error ? <p role="alert" className="mt-8 text-sm text-rose-300">{error}</p> : visible.length === 0 ? <p className="mt-8 text-sm text-white/40">No players in this group.</p> :
          <div className="mt-5 grid gap-2 sm:grid-cols-2 2xl:grid-cols-2">
            {visible.map((player) => <button key={player.id} type="button" onClick={() => { setSelected(player); setAskingPrice(String(salePlayer(player.id)?.value || 0)); }} className="flex items-center gap-4 rounded-xl border border-white/[0.07] bg-white/[0.025] p-3 text-left transition hover:border-emerald-300/25 hover:bg-white/[0.05]">
              <div className="flex h-14 w-14 shrink-0 items-center justify-center overflow-hidden rounded-lg bg-white/[0.06]">{imageUrl(player.image) ? <img src={imageUrl(player.image)} alt="" className="h-full w-full object-cover" /> : <span className="text-lg text-white/35">{player.name.slice(0,1)}</span>}</div>
              <div className="min-w-0 flex-1"><p className="truncate text-sm font-semibold">{player.name}</p><p className="mt-1 text-[10px] text-white/40">{player.position} · {player.age} years · {player.squad_status}</p><p className="mt-1 text-[9px] text-white/35">Alt positions: {player.alternate_positions.length ? player.alternate_positions.join(", ") : "—"}</p><p className="mt-1 text-[10px] text-emerald-200/80">Market value · {formatMoney(salePlayer(player.id)?.market_value ?? player.market_value ?? 0)}</p><div className="mt-2 flex flex-wrap gap-1">{player.traits.slice(0,2).map((trait) => <span key={trait} className="rounded bg-emerald-300/[0.08] px-1.5 py-0.5 text-[9px] text-emerald-100/75">{trait}</span>)}</div></div>
              <div className="text-right"><p className="text-xl font-semibold text-emerald-200">{player.overall.toFixed(1)}</p><p className="mt-1 text-[9px] text-white/30">OVERALL</p></div>
            </button>)}
          </div>}


          </section>
          <section id="transfer-hub-panel" className="min-w-0 space-y-4 scroll-mt-6">
        <section className="rounded-2xl border border-white/[0.08] bg-[#101917] p-5">
          <div className="flex flex-wrap items-start justify-between gap-3">
            <div><p className="text-[10px] font-semibold uppercase tracking-[0.18em] text-emerald-200/65">Transfer market</p><h2 className="mt-1 text-lg font-semibold">Permanent sales</h2><p className="mt-1 text-xs text-white/40">List squad players, review bids and decide when to sell.</p></div>
            <div className="rounded-lg border border-white/[0.07] bg-black/20 px-3 py-2"><p className="text-[9px] uppercase tracking-wider text-white/35">Club budget</p><p className="mt-1 text-sm font-semibold text-emerald-200">{formatMoney(sales?.transfer_budget || 0)}</p></div>
          </div>
          {saleError && <p role="alert" className="mt-3 rounded-lg border border-rose-300/15 bg-rose-300/[0.05] px-3 py-2 text-xs text-rose-200">{saleError}</p>}
          {pendingOffers.length ? <div className="mt-4 space-y-2">
            <p className="text-[10px] font-semibold uppercase tracking-wider text-white/45">Incoming offers · {pendingOffers.length}</p>
            {paginatedOffers.map((offer) => <div key={offer.id} className="flex flex-wrap items-center gap-3 rounded-xl border border-white/[0.07] bg-black/15 p-3">
              <div className="min-w-[150px] flex-1"><p className="text-xs font-semibold text-white">{offer.player.name}</p><p className="mt-1 text-[10px] text-white/40">{offer.buyer_club} · {offer.approach_type === "unsolicited" ? "Unsolicited approach" : `Listed · Asking ${formatMoney(offer.asking_price)}`} · Market value {formatMoney(offer.market_value)}</p><p className="mt-1 text-[10px] text-white/50">Receive now {formatMoney(offer.upfront_amount)} · Remaining {formatMoney(offer.instalment_amount)} due summer {offer.instalment_due_season}</p><p className="mt-1 text-[9px] text-white/35">{offer.status === "agreed" ? "Club accepted your counter · awaiting your confirmation" : offer.status === "buyer_countered" ? "Club has made a counteroffer" : "Initial offer"} · Round {offer.negotiation_rounds}/3</p></div>
              <div className="text-right"><p className="text-sm font-semibold tabular-nums text-emerald-200">{formatMoney(currentOfferAmount(offer))}</p>{offer.status === "buyer_countered" && <p className="text-[9px] text-white/35">Club counter</p>}</div>
              <div className="flex flex-wrap items-center gap-2">
                <button type="button" disabled={saleBusy} onClick={() => handleSaleAction("accept", undefined, offer.id)} className="rounded-lg bg-emerald-300 px-3 py-2 text-[10px] font-semibold text-[#07110d] disabled:opacity-40">Accept</button>
                <button type="button" disabled={saleBusy} onClick={() => handleSaleAction("reject", undefined, offer.id)} className="rounded-lg border border-white/10 px-3 py-2 text-[10px] text-white/60 hover:bg-white/[0.05] disabled:opacity-40">Reject</button>
                {offer.negotiation_rounds < 3 && <div className="flex items-center gap-1"><input aria-label={`Counteroffer for ${offer.player.name}`} type="number" min={currentOfferAmount(offer)+1} value={counterAmounts[offer.id] ?? String(Math.max(currentOfferAmount(offer)+1, offer.asking_price))} onChange={(event) => setCounterAmounts((current) => ({...current, [offer.id]: event.target.value}))} className="w-28 rounded-lg border border-white/10 bg-black/30 px-2 py-2 text-[10px] text-white" /><button type="button" disabled={saleBusy || !/^\d+$/.test(counterAmounts[offer.id] ?? String(Math.max(currentOfferAmount(offer)+1, offer.asking_price))) || Number(counterAmounts[offer.id] ?? Math.max(currentOfferAmount(offer)+1, offer.asking_price)) <= currentOfferAmount(offer)} onClick={() => handleSaleAction("counter", undefined, offer.id, Number(counterAmounts[offer.id] ?? Math.max(currentOfferAmount(offer)+1, offer.asking_price)))} className="rounded-lg border border-amber-200/20 px-3 py-2 text-[10px] text-amber-100/80 disabled:opacity-40">Counter</button></div>}
              </div>
            </div>)}
            {salePageCount > 1 && <div className="flex items-center justify-between border-t border-white/[0.06] pt-3">
              <p className="text-[10px] text-white/35">Page {salePage} of {salePageCount} · Showing {(salePage - 1) * salePageSize + 1}–{Math.min(salePage * salePageSize, pendingOffers.length)} of {pendingOffers.length} offers</p>
              <div className="flex items-center gap-2">
                <button type="button" disabled={salePage === 1} onClick={() => setSalePage((page) => Math.max(1, page - 1))} className="rounded-lg border border-white/10 px-3 py-1.5 text-[10px] text-white/65 transition hover:bg-white/[0.05] disabled:cursor-not-allowed disabled:opacity-30">Previous</button>
                <button type="button" disabled={salePage === salePageCount} onClick={() => setSalePage((page) => Math.min(salePageCount, page + 1))} className="rounded-lg border border-white/10 px-3 py-1.5 text-[10px] text-white/65 transition hover:bg-white/[0.05] disabled:cursor-not-allowed disabled:opacity-30">Next</button>
              </div>
            </div>}
          </div> : <p className="mt-4 text-xs text-white/35">No incoming offers yet. Other clubs can approach listed players or make unsolicited bids for players you have not listed.</p>}
          {sales?.players.some((player) => player.transfer_status === "Transfer Listed") && <div className="mt-4 border-t border-white/[0.06] pt-3"><p className="text-[10px] font-semibold uppercase tracking-wider text-white/40">Currently listed</p><div className="mt-2 flex flex-wrap gap-2">{sales.players.filter((player) => player.transfer_status === "Transfer Listed").map((player) => <span key={player.id} className="rounded-lg border border-amber-300/15 bg-amber-300/[0.05] px-2.5 py-1.5 text-[10px] text-amber-100/80">{player.name} · {formatMoney(player.value)}</span>)}</div></div>}
        </section>
        <section className="rounded-2xl border border-white/[0.08] bg-[#101917] p-5">
          <div className="flex flex-wrap items-start justify-between gap-3">
            <div>
              <p className="text-[10px] font-semibold uppercase tracking-[0.18em] text-sky-200/65">Squad management</p>
              <h2 className="mt-1 text-lg font-semibold">Outgoing loans</h2>
              <p className="mt-1 text-xs text-white/40">The assistant coach reviews squad depth, development needs and likely minutes. You decide who to offer out.</p>
            </div>
            <div className={`rounded-lg border px-3 py-2 ${loans?.window.is_open ? "border-emerald-300/20 bg-emerald-300/[0.06]" : "border-white/[0.08] bg-black/20"}`}>
              <p className="text-[9px] uppercase tracking-wider text-white/35">Transfer window</p>
              <p className="mt-1 text-xs font-semibold">{loans?.window.label || "Loading"} · GW {loans?.window.current_gameweek ?? "—"}</p>
            </div>
          </div>
          {loanError && <p role="alert" className="mt-3 rounded-lg border border-rose-300/15 bg-rose-300/[0.05] px-3 py-2 text-xs text-rose-200">{loanError}</p>}
          {!loans?.window.is_open && loans && <p className="mt-3 text-[10px] text-amber-100/70">The loan market is closed. New loan listings and acceptances are available during the summer (GW1–4) and January (GW20–22) windows.</p>}
          <div className="mt-4">
            <p className="text-[10px] font-semibold uppercase tracking-wider text-white/45">Assistant coach recommendations</p>
            {loans?.recommendations.length ? <div className="mt-2 grid gap-2 lg:grid-cols-2">
              {loans.recommendations.slice(0, 6).map((item) => <div key={item.player_id} className="flex items-center gap-3 rounded-xl border border-white/[0.07] bg-black/15 p-3">
                <div className="min-w-0 flex-1"><p className="truncate text-xs font-semibold">{item.name} <span className="font-normal text-white/35">· {item.position}, {item.age}</span></p><p className="mt-1 text-[10px] text-white/45">{item.reason}</p></div>
                <button type="button" disabled={!loans.window.is_open || loanBusy} onClick={() => { const player = players.find((entry) => entry.id === item.player_id); if (player) { setSelected(player); setLoanDuration("12"); setLoanPlayingTime(item.age <= 23 ? "prospect" : "regular"); setLoanWageContribution("50"); setLoanRecallTerms("immediate"); } }} className="shrink-0 rounded-lg border border-sky-200/20 bg-sky-200/[0.07] px-3 py-2 text-[10px] font-semibold text-sky-100 disabled:opacity-35">Offer for loan</button>
              </div>)}
            </div> : <p className="mt-2 text-xs text-white/35">The assistant coach has not identified any players who currently need a loan move.</p>}
          </div>
          {loans?.incoming_offers.length ? <div className="mt-5 border-t border-white/[0.06] pt-4">
            <p className="text-[10px] font-semibold uppercase tracking-wider text-white/45">Loan offers & negotiations · {loans.incoming_offers.length}</p>
            <div className="mt-2 space-y-2">
              {paginatedLoanOffers.map((offer) => <div key={offer.id} className="flex flex-wrap items-center gap-3 rounded-xl border border-white/[0.07] bg-black/15 p-3">
                <div className="min-w-[150px] flex-1"><p className="text-xs font-semibold">{offer.player_name}</p><p className="mt-1 text-[10px] text-white/40">{offer.approach_type === "manager" ? `Your offer to ${offer.parent_club || "the club"}` : offer.borrower_club} · {offer.duration_gameweeks} GWs · One-off fee {formatMoney(offer.loan_fee)}</p><p className="mt-1 text-[9px] uppercase tracking-wider text-sky-100/60">{offer.approach_type === "manager" ? "Your outgoing loan offer" : offer.approach_type === "unsolicited" ? "Unsolicited approach" : "Response to your loan listing"}</p></div>
                <p className="text-[10px] text-sky-100/70">{offer.playing_time.replace(/_/g, " ")} · {offer.recall_terms.replace(/_/g, " ")}</p>
                <p className="w-full text-[9px] text-white/35">{offer.status === "buyer_countered" ? "The club has countered your terms." : offer.status === "agreed" ? "The club has agreed. Confirm to register the loan." : "Review the proposal or negotiate the terms."} · Round {offer.negotiation_rounds}/3</p>
                <div className="grid w-full gap-2 sm:grid-cols-4">
                  <label className="text-[9px] text-white/45">Duration
                    <select disabled={offer.status === "agreed"} value={loanTermEdits[offer.id]?.duration_gameweeks ?? offer.duration_gameweeks} onChange={(event) => setLoanTermEdits((current) => ({...current, [offer.id]: {...(current[offer.id] ?? {duration_gameweeks:offer.duration_gameweeks,playing_time:offer.playing_time,wage_contribution_percent:offer.wage_contribution_percent,recall_terms:offer.recall_terms,loan_fee:offer.loan_fee}), duration_gameweeks:Number(event.target.value)}}))} className="mt-1 w-full rounded-md border border-white/10 bg-[#080d0c] px-2 py-1.5 text-[10px] text-white"><option value="4">4 GWs</option><option value="8">8 GWs</option><option value="12">12 GWs</option><option value="38">Rest of season</option></select>
                  </label>
                  <label className="text-[9px] text-white/45">Playing time
                    <select disabled={offer.status === "agreed"} value={loanTermEdits[offer.id]?.playing_time ?? offer.playing_time} onChange={(event) => setLoanTermEdits((current) => ({...current, [offer.id]: {...(current[offer.id] ?? {duration_gameweeks:offer.duration_gameweeks,playing_time:offer.playing_time,wage_contribution_percent:offer.wage_contribution_percent,recall_terms:offer.recall_terms}), playing_time:event.target.value}}))} className="mt-1 w-full rounded-md border border-white/10 bg-[#080d0c] px-2 py-1.5 text-[10px] text-white"><option value="prospect">Prospect</option><option value="squad">Squad player</option><option value="regular">Regular starter</option><option value="important">Important</option></select>
                  </label>
                  <label className="text-[9px] text-white/45">Wages paid by borrower (%)
                    <input disabled={offer.status === "agreed"} type="number" min="0" max="100" value={loanTermEdits[offer.id]?.wage_contribution_percent ?? offer.wage_contribution_percent} onChange={(event) => setLoanTermEdits((current) => ({...current, [offer.id]: {...(current[offer.id] ?? {duration_gameweeks:offer.duration_gameweeks,playing_time:offer.playing_time,wage_contribution_percent:offer.wage_contribution_percent,recall_terms:offer.recall_terms}), wage_contribution_percent:Number(event.target.value)}}))} className="mt-1 w-full rounded-md border border-white/10 bg-[#080d0c] px-2 py-1.5 text-[10px] text-white" />
                  </label>
                  <label className="text-[9px] text-white/45">One-off loan fee (£)
                    <input disabled={offer.status === "agreed"} type="number" min="0" step="1000" value={loanTermEdits[offer.id]?.loan_fee ?? offer.loan_fee} onChange={(event) => setLoanTermEdits((current) => ({...current, [offer.id]: {...(current[offer.id] ?? {duration_gameweeks:offer.duration_gameweeks,playing_time:offer.playing_time,wage_contribution_percent:offer.wage_contribution_percent,recall_terms:offer.recall_terms,loan_fee:offer.loan_fee}), loan_fee:Math.max(0,Number(event.target.value))}}))} className="mt-1 w-full rounded-md border border-white/10 bg-[#080d0c] px-2 py-1.5 text-[10px] text-white" />
                  </label>
                  <label className="text-[9px] text-white/45">Recall
                    <select disabled={offer.status === "agreed"} value={loanTermEdits[offer.id]?.recall_terms ?? offer.recall_terms} onChange={(event) => setLoanTermEdits((current) => ({...current, [offer.id]: {...(current[offer.id] ?? {duration_gameweeks:offer.duration_gameweeks,playing_time:offer.playing_time,wage_contribution_percent:offer.wage_contribution_percent,recall_terms:offer.recall_terms}), recall_terms:event.target.value}}))} className="mt-1 w-full rounded-md border border-white/10 bg-[#080d0c] px-2 py-1.5 text-[10px] text-white"><option value="immediate">Any time</option><option value="window">Transfer windows</option><option value="none">No recall</option></select>
                  </label>
                </div>
                <div className="flex flex-wrap items-center gap-2">
                  <button type="button" disabled={loanBusy || offer.status === "agreed" || offer.negotiation_rounds >= 3} onClick={() => { const terms = loanTermEdits[offer.id] ?? offer; handleLoanAction("counter", { offer_id: offer.id, duration_gameweeks: terms.duration_gameweeks, playing_time: terms.playing_time, wage_contribution_percent: terms.wage_contribution_percent, recall_terms: terms.recall_terms, loan_fee: terms.loan_fee }); }} className="rounded-lg border border-amber-200/20 px-3 py-2 text-[10px] text-amber-100/80 disabled:opacity-35">Counter terms</button>
                  <button type="button" disabled={loanBusy || !loans.window.is_open} onClick={() => handleLoanAction("accept", { offer_id: offer.id })} className="rounded-lg bg-sky-200 px-3 py-2 text-[10px] font-semibold text-[#07110d] disabled:opacity-40">{offer.status === "agreed" ? "Confirm loan" : "Accept terms"}</button>
                  <button type="button" disabled={loanBusy} onClick={() => handleLoanAction("reject", { offer_id: offer.id })} className="rounded-lg border border-white/10 px-3 py-2 text-[10px] text-white/60 disabled:opacity-40">Reject</button>
                </div>
              </div>)}
            </div>
            {loanOfferPageCount > 1 && <div className="mt-3 flex items-center justify-between border-t border-white/[0.06] pt-3">
              <p className="text-[10px] text-white/35">Showing {(loanOfferPage - 1) * loanOfferPageSize + 1}–{Math.min(loanOfferPage * loanOfferPageSize, loans.incoming_offers.length)} of {loans.incoming_offers.length} offers</p>
              <div className="flex items-center gap-2">
                <button type="button" disabled={loanOfferPage === 1} onClick={() => setLoanOfferPage((page) => Math.max(1, page - 1))} className="rounded-lg border border-white/10 px-3 py-1.5 text-[10px] text-white/65 disabled:opacity-30">Previous</button>
                <span className="text-[10px] tabular-nums text-white/45">{loanOfferPage} / {loanOfferPageCount}</span>
                <button type="button" disabled={loanOfferPage === loanOfferPageCount} onClick={() => setLoanOfferPage((page) => Math.min(loanOfferPageCount, page + 1))} className="rounded-lg border border-white/10 px-3 py-1.5 text-[10px] text-white/65 disabled:opacity-30">Next</button>
              </div>
            </div>}
          </div> : null}
          {outgoingLoanListings.length > 0 && <div className="mt-5 border-t border-white/[0.06] pt-4">
            <p className="text-[10px] font-semibold uppercase tracking-wider text-white/45">Players offered out · {outgoingLoanListings.length}</p>
            <div className="mt-2 flex flex-wrap gap-2">
              {paginatedOutgoingLoans.map((item) => <div key={item.id} className="flex items-center gap-2 rounded-lg border border-sky-200/15 bg-sky-200/[0.04] px-3 py-2"><span className="text-[10px] text-sky-100/80">{item.player_name} · {item.offers.filter((offer) => offer.status === "pending").length} offers</span><button type="button" disabled={loanBusy} onClick={() => handleLoanAction("withdraw", { listing_id: item.id })} className="text-[10px] text-white/45 hover:text-white">Withdraw</button></div>)}
            </div>
            {outgoingLoanPageCount > 1 && <div className="mt-3 flex items-center justify-between border-t border-white/[0.06] pt-3">
              <p className="text-[10px] text-white/35">Showing {(outgoingLoanPage - 1) * outgoingLoanPageSize + 1}–{Math.min(outgoingLoanPage * outgoingLoanPageSize, outgoingLoanListings.length)} of {outgoingLoanListings.length} players</p>
              <div className="flex items-center gap-2">
                <button type="button" disabled={outgoingLoanPage === 1} onClick={() => setOutgoingLoanPage((page) => Math.max(1, page - 1))} className="rounded-lg border border-white/10 px-3 py-1.5 text-[10px] text-white/65 disabled:opacity-30">Previous</button>
                <span className="text-[10px] tabular-nums text-white/45">{outgoingLoanPage} / {outgoingLoanPageCount}</span>
                <button type="button" disabled={outgoingLoanPage === outgoingLoanPageCount} onClick={() => setOutgoingLoanPage((page) => Math.min(outgoingLoanPageCount, page + 1))} className="rounded-lg border border-white/10 px-3 py-1.5 text-[10px] text-white/65 disabled:opacity-30">Next</button>
              </div>
            </div>}
          </div>}
          {loans?.active_loans.length ? <div className="mt-5 border-t border-white/[0.06] pt-4">
            <p className="text-[10px] font-semibold uppercase tracking-wider text-white/45">Currently out on loan</p>
            <div className="mt-2 flex flex-col gap-2">{loans.active_loans.map((item) => <div key={item.id} className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-white/[0.08] px-3 py-2"><span className="text-[10px] text-white/60">{item.player_name} → {item.borrower_club} · GW {item.start_gameweek}–{item.end_gameweek} · {formatMoney(item.loan_fee || 0)} one-off fee · {item.recall_terms === "immediate" ? "Immediate recall" : item.recall_terms === "window" ? "Window-only recall" : "No recall clause"}</span><button type="button" disabled={loanBusy || !item.can_recall} onClick={() => handleLoanAction("recall", { listing_id: item.id })} className="rounded-lg border border-amber-200/20 px-3 py-1.5 text-[10px] text-amber-100/80 disabled:cursor-not-allowed disabled:opacity-30">{item.can_recall ? "Recall player" : item.recall_terms === "none" ? "No recall clause" : "Recall in transfer window"}</button></div>)}</div>
          </div> : null}
        </section>


          </section>
        </div>

        {selected && <div className="fixed inset-0 z-40 flex items-center justify-center bg-black/75 p-4 backdrop-blur-sm" onClick={() => setSelected(null)}>
          <section role="dialog" aria-modal="true" aria-label={`${selected.name} player profile`} onClick={(event) => event.stopPropagation()} className="max-h-[90vh] w-full max-w-2xl overflow-y-auto rounded-2xl border border-white/10 bg-[#101917] p-5 shadow-2xl sm:p-7">
            <div className="flex items-start justify-between gap-4"><div className="flex items-center gap-4"><div className="h-20 w-20 overflow-hidden rounded-xl bg-white/10">{imageUrl(selected.image) && <img src={imageUrl(selected.image)} alt="" className="h-full w-full object-cover" />}</div><div><p className="text-[10px] uppercase tracking-[0.18em] text-emerald-200/65">{selected.position} · Age {selected.age}</p><h2 className="mt-1 text-2xl font-semibold">{selected.name}</h2><p className="mt-1 text-xs text-white/40">{selected.squad_status} · {selected.morale}</p><p className="mt-1 text-[10px] text-white/40">Alternate positions: {selected.alternate_positions.length ? selected.alternate_positions.join(", ") : "None"}</p></div></div><button type="button" onClick={() => setSelected(null)} className="rounded-lg border border-white/10 px-3 py-2 text-xs text-white/55 hover:text-white">Close</button></div>
            {selected.age <= 21 && <div className="mt-5 rounded-xl border border-emerald-200/15 bg-emerald-200/[0.035] p-4">
              <div className="flex flex-wrap items-start justify-between gap-3">
                <div><p className="text-xs font-semibold">Position development</p><p className="mt-1 text-[10px] text-white/45">Attribute-based role suggestions. A player must appear in a suggested position 12 times in the current season before you can make it their primary position.</p></div>
                <span className="rounded-md bg-emerald-200/[0.08] px-2 py-1 text-[9px] text-emerald-100/75">Eligible · U21</span>
              </div>
              {positionMessage && <p role="status" className="mt-3 text-[10px] text-emerald-200">{positionMessage}</p>}
              {positionError && <p role="alert" className="mt-3 text-[10px] text-rose-200">{positionError}</p>}
              {selected.position_change_suggestions.length ? <div className="mt-3 space-y-2">
                {selected.position_change_suggestions.map((suggestion) => <div key={suggestion.position} className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-white/[0.07] bg-black/15 px-3 py-2.5">
                  <div><p className="text-xs font-semibold text-white/85">{suggestion.position} <span className="ml-2 text-[10px] font-normal text-emerald-200/70">Attribute fit {suggestion.score.toFixed(1)}/10</span></p><p className="mt-1 text-[10px] text-white/55">Projected overall: <span className="font-semibold text-white/85">{suggestion.projected_overall?.toFixed(1) ?? "—"}</span> <span className="mx-1 text-white/20">·</span> <span className="text-white/40">{suggestion.appearances}/{suggestion.required_appearances} appearances this season</span></p></div>
                  <div className="flex items-center gap-2">
                    <div className="h-1.5 w-20 overflow-hidden rounded-full bg-white/10"><div className="h-full rounded-full bg-emerald-300" style={{ width: `${Math.min(100, suggestion.appearances / suggestion.required_appearances * 100)}%` }} /></div>
                    <button type="button" disabled={!suggestion.eligible || positionBusy} onClick={async () => {
                      setPositionBusy(true); setPositionError(""); setPositionMessage("");
                      try {
                        const result = await changeCareerPlayerPosition(career.career_id, selected.id, suggestion.position);
                        const refreshed = await fetchCareerSquad(career.career_id);
                        setPlayers(refreshed);
                        setSelected(refreshed.find((player) => player.id === selected.id) || null);
                        setPositionMessage(result.message);
                      } catch (reason) {
                        setPositionError(reason instanceof Error ? reason.message : "Unable to change this player's position.");
                      } finally { setPositionBusy(false); }
                    }} className="rounded-lg border border-emerald-200/20 px-3 py-2 text-[10px] font-semibold text-emerald-100 disabled:cursor-not-allowed disabled:opacity-30">{positionBusy ? "Saving…" : suggestion.eligible ? "Change position" : "12 games required"}</button>
                  </div>
                </div>)}
              </div> : <p className="mt-3 text-[10px] text-white/40">No strong alternative positions are currently suggested by this player's attributes.</p>}
            </div>}
            {(() => {
              const listedPlayer = salePlayer(selected.id);
              const isListed = listedPlayer?.transfer_status === "Transfer Listed";
              return <div className="mt-5 rounded-xl border border-white/[0.08] bg-black/15 p-4">
                <div className="flex flex-wrap items-center justify-between gap-3"><div><p className="text-xs font-semibold">Permanent transfer</p><p className="mt-1 text-[10px] text-white/40">{isListed ? "This player is on the transfer list." : "Set an asking price to invite offers from other clubs."}</p></div>{isListed ? <button type="button" disabled={saleBusy} onClick={() => handleSaleAction("delist", selected.id)} className="rounded-lg border border-white/10 px-3 py-2 text-[10px] text-white/65 hover:bg-white/[0.05] disabled:opacity-40">Remove from list</button> : <div className="flex items-center gap-2"><input aria-label="Asking price" type="number" min="1" value={askingPrice} onChange={(event) => setAskingPrice(event.target.value)} className="w-32 rounded-lg border border-white/10 bg-black/30 px-3 py-2 text-xs text-white outline-none focus:border-emerald-300/40" /><button type="button" disabled={saleBusy || !askingPrice || Number(askingPrice) <= 0} onClick={() => handleSaleAction("list", selected.id)} className="rounded-lg bg-emerald-300 px-3 py-2 text-[10px] font-semibold text-[#07110d] disabled:opacity-40">List player</button></div>}</div>
                {listedPlayer?.offers.filter((offer) => offer.status !== "pending").length ? <p className="mt-3 text-[10px] text-white/35">Previous bids: {listedPlayer.offers.filter((offer) => offer.status !== "pending").length}</p> : null}
              </div>;
            })()}
            {(() => {
              const currentListing = loans?.listings.find((item) => item.player_id === selected.id && (item.status === "listed" || item.status === "loaned"));
              return <div className="mt-4 rounded-xl border border-sky-200/15 bg-sky-200/[0.035] p-4">
                <div className="flex flex-wrap items-start justify-between gap-3"><div><p className="text-xs font-semibold">Offer for loan</p><p className="mt-1 text-[10px] text-white/40">{currentListing ? "This player already has an active loan listing." : "Set the terms and let interested clubs respond."}</p></div>{currentListing && <span className="rounded-md bg-sky-200/[0.08] px-2 py-1 text-[9px] text-sky-100/80">{currentListing.status === "loaned" ? "Out on loan" : "Listed"}</span>}</div>
                {!currentListing && <div className="mt-3 grid gap-3 sm:grid-cols-2">
                  <label className="text-[10px] text-white/50">Loan duration
                    <select value={loanDuration} onChange={(event) => setLoanDuration(event.target.value)} className="mt-1 w-full rounded-lg border border-white/10 bg-[#080d0c] px-3 py-2 text-xs text-white"><option value="4">4 gameweeks</option><option value="8">8 gameweeks</option><option value="12">12 gameweeks</option><option value="38">Rest of season</option></select>
                  </label>
                  <label className="text-[10px] text-white/50">Expected playing time
                    <select value={loanPlayingTime} onChange={(event) => setLoanPlayingTime(event.target.value)} className="mt-1 w-full rounded-lg border border-white/10 bg-[#080d0c] px-3 py-2 text-xs text-white"><option value="prospect">Develop as a prospect</option><option value="squad">Squad player</option><option value="regular">Regular starter</option><option value="important">Important first-team player</option></select>
                  </label>
                  <label className="text-[10px] text-white/50">Wages paid by receiving club (%)
                    <input type="number" min="0" max="100" value={loanWageContribution} onChange={(event) => setLoanWageContribution(event.target.value)} className="mt-1 w-full rounded-lg border border-white/10 bg-[#080d0c] px-3 py-2 text-xs text-white" />
                  </label>
                  <label className="text-[10px] text-white/50">Recall conditions
                    <select value={loanRecallTerms} onChange={(event) => setLoanRecallTerms(event.target.value)} className="mt-1 w-full rounded-lg border border-white/10 bg-[#080d0c] px-3 py-2 text-xs text-white"><option value="immediate">Recall at any time</option><option value="window">Transfer windows only</option><option value="none">No recall clause</option></select>
                  </label>
                  <div className="sm:col-span-2"><button type="button" disabled={loanBusy || !loans?.window.is_open || !/^\d+$/.test(loanWageContribution) || Number(loanWageContribution) < 0 || Number(loanWageContribution) > 100} onClick={() => handleLoanAction("offer", { player_id: selected.id, duration_gameweeks: Number(loanDuration), playing_time: loanPlayingTime, wage_contribution_percent: Number(loanWageContribution), recall_terms: loanRecallTerms })} className="rounded-lg bg-sky-200 px-4 py-2.5 text-[10px] font-semibold text-[#07110d] disabled:opacity-40">{loanBusy ? "Processing…" : "Offer player for loan"}</button></div>
                </div>}
              </div>;
            })()}
            <div className="mt-6 rounded-xl border border-white/[0.08] bg-black/15 p-4">
              <div className="flex items-center justify-between gap-3"><h3 className="text-sm font-semibold">Season statistics</h3><span className="text-[9px] uppercase tracking-wider text-white/35">Current season</span></div>
              <div className="mt-3 grid grid-cols-2 gap-2 sm:grid-cols-4">
                <ProfileMetric label="Appearances" value={String(selected.season_stats.appearances)} />
                <ProfileMetric label="Goals" value={String(selected.season_stats.goals)} />
                <ProfileMetric label="Assists" value={String(selected.season_stats.assists)} />
                <ProfileMetric label="Shots" value={String(selected.season_stats.shots)} />
                <ProfileMetric label="Tackles" value={String(selected.season_stats.tackles)} />
                <ProfileMetric label="Interceptions" value={String(selected.season_stats.interceptions)} />
                <ProfileMetric label="Passes completed" value={String(selected.season_stats.passes_complete)} />
                <ProfileMetric label="Chances created" value={String(selected.season_stats.chance_creation)} />
              </div>
            </div>
            <div className="mt-6 grid grid-cols-2 gap-2 sm:grid-cols-4"><ProfileMetric label="Overall" value={selected.overall.toFixed(1)} /><ProfileMetric label="Fitness" value={selected.fitness.toFixed(1)} /><ProfileMetric label="Height" value={`${selected.height} cm`} /><ProfileMetric label="Market value" value={formatMoney(salePlayer(selected.id)?.market_value ?? selected.market_value ?? 0)} /></div>
            <div className="mt-7">
              <div className="flex flex-wrap items-end justify-between gap-2">
                <h3 className="text-sm font-semibold">Player attributes</h3>
                <p className="text-[10px] text-white/35">Baseline · current · form change</p>
              </div>
              <div className="mt-4 grid gap-x-6 gap-y-4 sm:grid-cols-2">
                {Object.entries(selected.attributes).map(([key, value]) => {
                  const baseline = selected.baseline_attributes?.[key] ?? value;
                  const change = Number((value - baseline).toFixed(2));
                  const changed = Math.abs(change) >= 0.005;
                  return <div key={key}>
                    <div className="mb-1 flex items-center justify-between gap-2 text-[11px]">
                      <span className="text-white/55">{attrLabel(key)}</span>
                      <div className="flex items-center gap-2 tabular-nums">
                        <span className="text-[9px] text-white/35">Base {baseline.toFixed(2)}</span>
                        {changed && <span className={change > 0 ? "text-green-400 font-semibold" : "text-red-400 font-semibold"}>{change > 0 ? "+" : "−"}{Math.abs(change).toFixed(2)}</span>}
                        <strong className={changed ? (change > 0 ? "text-green-300" : "text-red-300") : "text-white/85"}>{value.toFixed(2)}</strong>
                      </div>
                    </div>
                    <div className="h-1.5 overflow-hidden rounded-full bg-white/10">
                      <div className={changed ? (change > 0 ? "h-full rounded-full bg-green-400" : "h-full rounded-full bg-red-400") : "h-full rounded-full bg-emerald-300"} style={{ width: Math.max(0, Math.min(100, value * 10)) + "%" }} />
                    </div>
                  </div>;
                })}
              </div>
              <p className="mt-3 text-[10px] text-white/35">Form adjustments are temporary and separate from permanent attribute development.</p>
            </div>
            <div className="mt-6 flex flex-wrap gap-2">{selected.traits.map((trait) => <span key={trait} className="rounded-lg border border-emerald-300/15 bg-emerald-300/[0.06] px-3 py-1.5 text-[10px] text-emerald-100">{trait}</span>)}{selected.alternate_positions.map((position) => <span key={position} className="rounded-lg border border-white/10 px-3 py-1.5 text-[10px] text-white/55">{position}</span>)}</div>
          </section>
        </div>}
      </div>
    </main>
  );
};

const ProfileMetric: React.FC<{label:string;value:string}> = ({label,value}) => <div className="rounded-xl bg-black/20 p-3"><p className="text-[10px] text-white/35">{label}</p><p className="mt-1 text-lg font-semibold">{value}</p></div>;

export default ManagerSquad;
