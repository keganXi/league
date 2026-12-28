import React, { useEffect, useState } from "react";
import { CareerChampionsLeagueData, CareerDashboardData, CareerNextFixture, CareerStart, CreatedManager, ResetWorldResult, fetchCareerChampionsLeague, fetchCareerDashboardData, fetchCareerNextFixture, fetchCareerInbox, fetchCareerCalendar, resetFootballWorld } from "../../api/manager";
import { serverUrl } from "../../utils/utils";
import ManagerScouting from "./ManagerScouting";
import ManagerShortlist from "./ManagerShortlist";
import ManagerInbox from "./ManagerInbox";
import ManagerTrophyCabinet from "./ManagerTrophyCabinet";

interface ManagerHomeProps {
  manager: CreatedManager;
  career: CareerStart;
  onExit: () => void;
  onOpenSquad: () => void;
  onOpenTransferHub: () => void;
  onOpenAcademy: () => void;
  onOpenTactics: () => void;
  onOpenCalendar: () => void;
  onOpenMoves: () => void;
  onOpenPlayerAwards: () => void;
  onOpenManagerAwards: () => void;
  onOpenFixture: (watchToken: string) => void;
}

const money = (value: number) =>
  new Intl.NumberFormat("en-GB", {
    style: "currency",
    currency: "GBP",
    maximumFractionDigits: 0,
  }).format(value || 0);

const ManagerHome: React.FC<ManagerHomeProps> = ({ manager, career, onExit, onOpenSquad, onOpenTransferHub, onOpenAcademy, onOpenTactics, onOpenCalendar, onOpenMoves, onOpenPlayerAwards, onOpenManagerAwards, onOpenFixture }) => {
  const [nextFixture, setNextFixture] = useState<CareerNextFixture | null>(null);
  const [careerDate, setCareerDate] = useState<string | null>(null);
  const [calendarEvents, setCalendarEvents] = useState<Awaited<ReturnType<typeof fetchCareerCalendar>>["events"]>([]);
  const [championsLeague, setChampionsLeague] = useState<CareerChampionsLeagueData | null>(null);
  const [championsLeagueLoading, setChampionsLeagueLoading] = useState(true);
  const [championsLeagueError, setChampionsLeagueError] = useState("");
  const [fixtureLoading, setFixtureLoading] = useState(true);
  const [fixtureError, setFixtureError] = useState("");
  const [leagueData, setLeagueData] = useState<CareerDashboardData | null>(null);
  const [leagueLoading, setLeagueLoading] = useState(true);
  const [leagueError, setLeagueError] = useState("");
  const [selectedLeague, setSelectedLeague] = useState("");
  const [selectedStatsCompetition, setSelectedStatsCompetition] = useState("");
  const [activeTab, setActiveTab] = useState<"overview" | "league" | "scouting" | "shortlist" | "inbox" | "trophies">("overview");
  const [inboxUnread, setInboxUnread] = useState(0);
  const [resetDialogOpen, setResetDialogOpen] = useState(false);
  const [resetPhrase, setResetPhrase] = useState("");
  const [resetLoading, setResetLoading] = useState(false);
  const [resetError, setResetError] = useState("");
  const [resetResult, setResetResult] = useState<ResetWorldResult | null>(null);

  const handleWorldReset = async () => {
    if (resetPhrase !== "RESET WORLD" || resetLoading) return;
    setResetLoading(true);
    setResetError("");
    try {
      const result = await resetFootballWorld();
      setResetResult(result);
    } catch (error) {
      setResetError(error instanceof Error ? error.message : "The world reset failed.");
    } finally {
      setResetLoading(false);
    }
  };

  useEffect(() => {
    let active = true;
    fetchCareerCalendar(career.career_id)
      .then((calendar) => { if (active) { setCareerDate(calendar.current_date); setCalendarEvents(calendar.events); } })
      .catch((error: Error) => console.error("Unable to load the current career date:", error));
    return () => { active = false; };
  }, [career.career_id]);

  useEffect(() => {
    let active = true;
    fetchCareerChampionsLeague(career.career_id)
      .then((data) => { if (active) setChampionsLeague(data); })
      .catch((error: Error) => { if (active) setChampionsLeagueError(error.message); })
      .finally(() => { if (active) setChampionsLeagueLoading(false); });
    return () => { active = false; };
  }, [career.career_id]);

  useEffect(() => {
    let active = true;
    fetchCareerNextFixture(career.career_id)
      .then((fixture) => { if (active) setNextFixture(fixture); })
      .catch((error: Error) => { if (active) setFixtureError(error.message); })
      .finally(() => { if (active) setFixtureLoading(false); });
    return () => { active = false; };
  }, [career.career_id]);

  useEffect(() => {
    let active = true;
    setLeagueLoading(true);
    setLeagueError("");
    fetchCareerDashboardData(career.career_id, selectedLeague || undefined, selectedStatsCompetition || undefined)
      .then((data) => {
        if (!active) return;
        setLeagueData(data);
        if (!selectedLeague && data.league) setSelectedLeague(data.league);
        if (!selectedStatsCompetition && data.selected_competition) setSelectedStatsCompetition(data.selected_competition);
      })
      .catch((error: Error) => { if (active) setLeagueError(error.message); })
      .finally(() => { if (active) setLeagueLoading(false); });
    return () => { active = false; };
  }, [career.career_id, selectedLeague, selectedStatsCompetition]);

  useEffect(() => {
    let active = true;
    fetchCareerInbox(career.career_id).then((data) => { if (active) setInboxUnread(data.unread_count); }).catch(() => undefined);
    return () => { active = false; };
  }, [career.career_id, activeTab]);

  const portrait = manager.image
    ? manager.image.startsWith("http") ? manager.image : `${serverUrl}${manager.image}`
    : "";

  const preSeasonCupFixtures = calendarEvents
    .filter((event) => event.is_pre_season_cup && event.is_career_match && !event.played)
    .sort((a, b) => a.date.localeCompare(b.date));

  const objectivePosition = leagueData?.league === leagueData?.career_league
    ? leagueData?.table.find((row) => row.club_id === career.club_id)?.position ?? null
    : null;
  const objectiveStatus = career.objective && objectivePosition !== null
    ? objectivePosition > career.objective ? "below" : objectivePosition === career.objective ? "meeting" : "exceeding"
    : "unknown";
  const objectiveTone = objectiveStatus === "below"
    ? "border-rose-400/30 bg-rose-400/[0.09] text-rose-200"
    : objectiveStatus === "meeting"
      ? "border-emerald-400/30 bg-emerald-400/[0.09] text-emerald-200"
      : objectiveStatus === "exceeding"
        ? "border-purple-400/30 bg-purple-400/[0.09] text-purple-200"
        : "border-white/[0.07] bg-white/[0.025] text-white/90";

  return (
    <main className="relative min-h-screen overflow-hidden bg-[#080d0c] text-white">
      <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(ellipse_at_75%_0%,rgba(16,185,129,0.12),transparent_36%)]" />
      <div className="relative mx-auto flex min-h-screen w-full max-w-[1600px]">
        <aside className="hidden w-64 shrink-0 flex-col border-r border-white/[0.07] bg-black/15 px-6 py-7 lg:flex">
          <div className="flex items-center gap-3">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl border border-emerald-300/20 bg-emerald-300/10 text-sm font-bold text-emerald-200">T</div>
            <div>
              <p className="text-xs font-semibold tracking-[0.2em] text-white/90">TOUCHLINE</p>
              <p className="mt-0.5 text-[10px] text-white/35">MANAGER CAREER</p>
            </div>
          </div>

          <div className="mt-12">
            <p className="mb-3 px-3 text-[10px] font-semibold uppercase tracking-[0.18em] text-white/30">Workspace</p>
            <div className="flex items-center gap-3 rounded-xl border border-emerald-300/15 bg-emerald-300/[0.08] px-3 py-3 text-sm font-medium text-emerald-100">
              <span className="text-emerald-200">⌂</span> Home
            </div>
            <button type="button" onClick={onOpenSquad} className="mt-1 flex w-full items-center justify-between rounded-xl px-3 py-3 text-left text-sm text-white/65 transition hover:bg-white/[0.04] hover:text-white"><span className="flex items-center gap-3"><span>▦</span> Squad</span><span className="text-[9px] uppercase tracking-wider text-emerald-200">Open</span></button>
            <button type="button" onClick={onOpenTransferHub} className="mt-1 flex w-full items-center justify-between rounded-xl px-3 py-3 text-left text-sm text-white/65 transition hover:bg-white/[0.04] hover:text-white"><span className="flex items-center gap-3"><span>⇄</span> Transfer Hub</span><span className="text-[9px] uppercase tracking-wider text-emerald-200">Open</span></button>
            <button type="button" onClick={onOpenAcademy} className="mt-1 flex w-full items-center justify-between rounded-xl px-3 py-3 text-left text-sm text-white/65 transition hover:bg-white/[0.04] hover:text-white"><span className="flex items-center gap-3"><span>♙</span> Youth Academy</span><span className="text-[9px] uppercase tracking-wider text-emerald-200">Open</span></button>
            <button type="button" onClick={onOpenTactics} className="mt-1 flex w-full items-center justify-between rounded-xl px-3 py-3 text-left text-sm text-white/65 transition hover:bg-white/[0.04] hover:text-white"><span className="flex items-center gap-3"><span>⚑</span> Tactics</span><span className="text-[9px] uppercase tracking-wider text-emerald-200">Open</span></button>
            <button type="button" onClick={onOpenCalendar} className="mt-1 flex w-full items-center justify-between rounded-xl px-3 py-3 text-left text-sm text-white/65 transition hover:bg-white/[0.04] hover:text-white"><span className="flex items-center gap-3"><span>▦</span> Calendar</span><span className="text-[9px] uppercase tracking-wider text-emerald-200">Open</span></button>
            <div className="mt-1 space-y-1"><button type="button" onClick={onOpenMoves} className="flex w-full items-center gap-3 rounded-xl px-3 py-3 text-left text-sm text-white/65 transition hover:bg-white/[0.04] hover:text-white"><span>↔</span> Manager moves</button><button type="button" onClick={onOpenPlayerAwards} className="flex w-full items-center gap-3 rounded-xl px-3 py-3 text-left text-sm text-white/65 transition hover:bg-white/[0.04] hover:text-white"><span>★</span> Player of the Month</button><button type="button" onClick={onOpenManagerAwards} className="flex w-full items-center gap-3 rounded-xl px-3 py-3 text-left text-sm text-white/65 transition hover:bg-white/[0.04] hover:text-white"><span>◆</span> Manager of the Month</button></div>
            <button type="button" disabled={!nextFixture} onClick={() => nextFixture && onOpenFixture(nextFixture.watch_token)} className="mt-1 flex w-full items-center justify-between rounded-xl px-3 py-3 text-left text-sm text-white/65 transition hover:bg-white/[0.04] hover:text-white disabled:cursor-not-allowed disabled:text-white/30">
              <span className="flex items-center gap-3"><span>▤</span> Fixtures</span>
              <span className="text-[9px] uppercase tracking-wider text-emerald-200">{nextFixture ? "Next match" : "No fixture"}</span>
            </button>
            <button type="button" onClick={() => setActiveTab("inbox")} className={`mt-1 flex w-full items-center justify-between rounded-xl px-3 py-3 text-left text-sm transition ${activeTab === "inbox" ? "bg-emerald-300/[0.08] text-emerald-100" : "text-white/65 hover:bg-white/[0.04] hover:text-white"}`}>
              <span className="flex items-center gap-3"><span>✉</span> Inbox</span>
              {inboxUnread > 0 && <span className="rounded-full bg-emerald-300 px-2 py-0.5 text-[9px] font-bold text-[#07110d]">{inboxUnread}</span>}
            </button>
          </div>

          <div className="mt-auto rounded-xl border border-white/[0.07] bg-white/[0.025] p-3">
            <div className="flex items-center gap-3">
              <div className="h-9 w-9 overflow-hidden rounded-lg bg-white/10">
                {portrait ? <img src={portrait} alt="" className="h-full w-full object-cover" /> : <div className="flex h-full items-center justify-center text-sm font-semibold text-emerald-200">{manager.name.slice(0, 1).toUpperCase()}</div>}
              </div>
              <div className="min-w-0">
                <p className="truncate text-xs font-medium text-white/85">{manager.name}</p>
                <p className="mt-0.5 text-[10px] text-white/35">Manager · {manager.age}</p>
              </div>
            </div>
            <button type="button" onClick={onExit} className="mt-4 w-full rounded-lg border border-white/[0.08] px-3 py-2 text-left text-[11px] text-white/45 transition hover:border-white/20 hover:text-white/75">Save & exit career</button>
            <button
              type="button"
              onClick={() => { setResetPhrase(""); setResetError(""); setResetResult(null); setResetDialogOpen(true); }}
              className="mt-2 w-full rounded-lg border border-rose-400/20 bg-rose-400/[0.045] px-3 py-2 text-left text-[11px] font-medium text-rose-200/75 transition hover:border-rose-400/40 hover:bg-rose-400/[0.09] hover:text-rose-100"
            >
              <span className="flex items-center justify-between gap-2"><span>Reset entire football world</span><span aria-hidden="true">↻</span></span>
            </button>
          </div>
        </aside>

        <section className="min-w-0 flex-1 px-5 py-7 sm:px-8 lg:px-10 lg:py-9">
          <header className="flex items-center justify-between border-b border-white/[0.07] pb-6">
            <div className="flex items-center gap-3 lg:hidden">
              <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-emerald-300/10 text-sm font-bold text-emerald-200">T</div>
              <span className="text-xs font-semibold tracking-[0.2em]">TOUCHLINE</span>
            </div>
            <div className="hidden lg:block">
              <p className="text-[10px] font-semibold uppercase tracking-[0.2em] text-white/35">Manager workspace / Overview</p>
              <h1 className="mt-1 text-xl font-semibold tracking-tight">Club headquarters</h1>
            </div>
            <div className="ml-auto flex items-center gap-3">
              <span className="hidden rounded-full border border-amber-300/15 bg-amber-300/[0.06] px-3 py-1.5 text-[10px] font-medium text-amber-100/75 sm:inline-flex">Pre-season · Squad setup</span>
              <div className="h-8 w-8 overflow-hidden rounded-full border border-white/10 bg-white/10">
                {portrait ? <img src={portrait} alt="" className="h-full w-full object-cover" /> : <div className="flex h-full items-center justify-center text-xs text-emerald-200">{manager.name.slice(0, 1).toUpperCase()}</div>}
              </div>
            </div>
          </header>

          <div className="mt-7 flex flex-wrap gap-2 border-b border-white/[0.07] pb-3">
            <button type="button" onClick={() => setActiveTab("overview")} className={`rounded-lg px-4 py-2 text-xs font-medium transition ${activeTab === "overview" ? "bg-emerald-300/10 text-emerald-100" : "text-white/45 hover:bg-white/[0.04] hover:text-white/75"}`}>Overview</button>
            <button type="button" onClick={() => setActiveTab("league")} className={`rounded-lg px-4 py-2 text-xs font-medium transition ${activeTab === "league" ? "bg-emerald-300/10 text-emerald-100" : "text-white/45 hover:bg-white/[0.04] hover:text-white/75"}`}>League &amp; fixtures</button>
            <button type="button" onClick={() => setActiveTab("scouting")} className={`rounded-lg px-4 py-2 text-xs font-medium transition ${activeTab === "scouting" ? "bg-emerald-300/10 text-emerald-100" : "text-white/45 hover:bg-white/[0.04] hover:text-white/75"}`}>Scouting</button>
            <button type="button" onClick={() => setActiveTab("shortlist")} className={`rounded-lg px-4 py-2 text-xs font-medium transition ${activeTab === "shortlist" ? "bg-emerald-300/10 text-emerald-100" : "text-white/45 hover:bg-white/[0.04] hover:text-white/75"}`}>Shortlist</button>
            <button type="button" onClick={() => setActiveTab("inbox")} className={`rounded-lg px-4 py-2 text-xs font-medium transition ${activeTab === "inbox" ? "bg-emerald-300/10 text-emerald-100" : "text-white/45 hover:bg-white/[0.04] hover:text-white/75"}`}>Inbox{inboxUnread > 0 ? ` (${inboxUnread})` : ""}</button>
            <button type="button" onClick={() => setActiveTab("trophies")} className={`rounded-lg px-4 py-2 text-xs font-medium transition ${activeTab === "trophies" ? "bg-emerald-300/10 text-emerald-100" : "text-white/45 hover:bg-white/[0.04] hover:text-white/75"}`}>Trophy cabinet</button>
          </div>

          {activeTab === "overview" ? (
          <div className="mt-8 grid gap-7 xl:grid-cols-[minmax(0,1fr)_300px]">
            <div className="min-w-0">
              <div className="relative overflow-hidden rounded-2xl border border-white/[0.08] bg-[#101917] p-6 sm:p-8">
                <div className="pointer-events-none absolute -right-10 -top-20 h-64 w-64 rounded-full bg-emerald-300/[0.07] blur-3xl" />
                <div className="relative">
                  <p className="text-[10px] font-semibold uppercase tracking-[0.22em] text-emerald-200/70">Welcome to your new role</p>
                  <div className="mt-3 flex items-center gap-4">
                    {career.club_image && (
                      <div className="flex h-16 w-16 shrink-0 items-center justify-center rounded-xl border border-white/[0.08] bg-black/20 p-2 sm:h-20 sm:w-20">
                        <img
                          src={career.club_image.startsWith("http") ? career.club_image : `${serverUrl}${career.club_image}`}
                          alt={`${career.club_name} club crest`}
                          className="h-full w-full object-contain"
                        />
                      </div>
                    )}
                    <h2 className="max-w-2xl text-3xl font-semibold tracking-tight sm:text-4xl">{career.club_name}</h2>
                  </div>
                  <p className="mt-3 max-w-xl text-sm leading-6 text-white/45">The work starts now. Get to know your squad, shape your first tactical plan and prepare the team for the season ahead.</p>
                  <div className="mt-7 flex flex-wrap gap-3">
                    <div className="rounded-lg border border-emerald-300/20 bg-emerald-300/[0.07] px-3 py-2.5">
                      <p className="text-[11px] uppercase tracking-wider text-emerald-200/70">Date</p>
                      <p className="mt-1 text-xs font-semibold text-emerald-100">{careerDate ? new Date(`${careerDate}T00:00:00`).toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long", year: "numeric" }) : "Loading date…"}</p>
                    </div>
                    <div className="rounded-lg border border-white/[0.08] bg-black/20 px-3 py-2.5">
                      <p className="text-[11px] uppercase tracking-wider text-white/45">Manager</p>
                      <p className="mt-1 text-xs font-medium text-white/85">{career.manager_name}</p>
                    </div>
                    <div className="rounded-lg border border-white/[0.08] bg-black/20 px-3 py-2.5">
                      <p className="text-[11px] uppercase tracking-wider text-white/45">Manager overall</p>
                      <p className="mt-1 text-xs font-medium text-white/85">{manager.overall.toFixed(1)} <span className="text-white/35">/ 10</span></p>
                    </div>
                    <div className="rounded-lg border border-white/[0.08] bg-black/20 px-3 py-2.5">
                      <p className="text-[11px] uppercase tracking-wider text-white/45">Career status</p>
                      <p className="mt-1 text-xs font-medium text-emerald-200">New appointment</p>
                    </div>
                  </div>
                </div>
              </div>

              <div className="mt-6 grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
                <Metric label="Board confidence" value={`${career.board_trust}%`} note="Starting trust" />
                <Metric label="Transfer budget" value={money(leagueData?.available_transfer_budget ?? career.available_transfer_budget)} note="Full club allocation" accent />
                <Metric label="Club budget" value={money(leagueData?.club_transfer_budget ?? career.club_transfer_budget)} note="Total club allocation" />
                <div className={`rounded-xl border p-4 ${objectiveTone}`}>
                  <p className="text-[10px] opacity-70">Season objective</p>
                  <p className="mt-2 truncate text-xl font-semibold tracking-tight">{career.objective ? `Top ${career.objective}` : "Not set"}</p>
                  <p className="mt-1 text-[10px] opacity-70">{objectivePosition !== null ? `Current position: ${objectivePosition}` : objectiveStatus === "unknown" ? "Board expectation" : "Position unavailable"}</p>
                </div>
              </div>

              <section className="mt-6 overflow-hidden rounded-2xl border border-white/[0.08] bg-[#101917]">
                <div className="flex items-center justify-between border-b border-white/[0.07] px-5 py-4">
                  <div>
                    <p className="text-[10px] font-semibold uppercase tracking-[0.2em] text-emerald-200/65">Club form</p>
                    <h3 className="mt-1 text-sm font-semibold">Last five results</h3>
                  </div>
                  <div className="flex items-center gap-1.5">
                    <span className="text-[9px] text-white/35">W</span><span className="h-2 w-2 rounded-sm bg-emerald-400" />
                    <span className="ml-1 text-[9px] text-white/35">D</span><span className="h-2 w-2 rounded-sm bg-zinc-400" />
                    <span className="ml-1 text-[9px] text-white/35">L</span><span className="h-2 w-2 rounded-sm bg-rose-400" />
                  </div>
                </div>
                {leagueLoading ? (
                  <p className="px-5 py-5 text-xs text-white/40">Loading recent results…</p>
                ) : leagueError ? (
                  <p className="px-5 py-5 text-xs text-rose-300">{leagueError}</p>
                ) : leagueData?.career_recent_results?.length ? (
                  <div className="grid gap-x-5 px-5 py-2 sm:grid-cols-2 xl:grid-cols-5">
                    {leagueData.career_recent_results.slice(0, 5).reverse().map((fixture) => {
                      const isHome = fixture.is_career_club_home;
                      const clubScore = isHome ? fixture.home_score : fixture.away_score;
                      const opponentScore = isHome ? fixture.away_score : fixture.home_score;
                      const result = clubScore > opponentScore ? "W" : clubScore < opponentScore ? "L" : "D";
                      const resultStyle = result === "W"
                        ? "border-emerald-400/25 bg-emerald-400/10 text-emerald-300"
                        : result === "L"
                          ? "border-rose-400/25 bg-rose-400/10 text-rose-300"
                          : "border-zinc-400/25 bg-zinc-400/10 text-zinc-300";
                      return (
                        <div key={fixture.id} className="flex items-center gap-3 border-b border-white/[0.05] py-3 last:border-0">
                          <span className={`flex h-8 w-8 shrink-0 items-center justify-center rounded-lg border text-xs font-bold ${resultStyle}`} title={result === "W" ? "Win" : result === "D" ? "Draw" : "Loss"}>{result}</span>
                          <div className="min-w-0 flex-1">
                            <p className="text-xs font-medium text-white/80">GW {fixture.gw}</p>
                          </div>
                        </div>
                      );
                    })}
                  </div>
                ) : (
                  <p className="px-5 py-5 text-xs text-white/40">No completed league matches yet. Your results will appear here.</p>
                )}
              </section>

              <section className="mt-6 overflow-hidden rounded-2xl border border-emerald-300/15 bg-[#101917]">
                <div className="flex flex-wrap items-center justify-between gap-4 border-b border-white/[0.07] px-5 py-4">
                  <div>
                    <p className="text-[10px] font-semibold uppercase tracking-[0.2em] text-emerald-200/65">Matchday</p>
                    <h3 className="mt-1 text-sm font-semibold">Your next fixture</h3>
                  </div>
                  {nextFixture && <span className="rounded-full border border-white/10 bg-white/[0.04] px-3 py-1.5 text-[10px] text-white/55">{nextFixture.cup_name ? `${nextFixture.cup_name} · ${nextFixture.cup_round}` : nextFixture.league === "UEFA Champions League" && nextFixture.cup_round ? `${nextFixture.league} · ${nextFixture.cup_round}` : `${nextFixture.league} · GW ${nextFixture.gw}`}</span>}
                </div>
                {fixtureLoading ? (
                  <p className="px-5 py-6 text-xs text-white/40">Checking the fixture list…</p>
                ) : fixtureError ? (
                  <p className="px-5 py-6 text-xs text-rose-300">{fixtureError}</p>
                ) : nextFixture ? (
                  <div className="flex flex-wrap items-center justify-between gap-5 px-5 py-5">
                    <div className="min-w-0 flex-1">
                      <p className="mb-4 text-center text-xs font-medium text-emerald-200/75">{new Date(`${nextFixture.date}T00:00:00`).toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long", year: "numeric" })}</p>
                      <div className="flex min-w-0 items-center justify-center gap-4 sm:gap-6">
                      <div className="flex min-w-0 flex-1 items-center justify-end gap-3">
                        <span className="truncate text-right text-xs font-medium text-white/85">{nextFixture.home}</span>
                        {nextFixture.home_image && <img src={nextFixture.home_image.startsWith("http") ? nextFixture.home_image : `${serverUrl}${nextFixture.home_image}`} alt="" className="h-10 w-10 object-contain" />}
                      </div>
                      <span className="text-[10px] font-semibold tracking-widest text-white/30">VS</span>
                      <div className="flex min-w-0 flex-1 items-center gap-3">
                        {nextFixture.away_image && <img src={nextFixture.away_image.startsWith("http") ? nextFixture.away_image : `${serverUrl}${nextFixture.away_image}`} alt="" className="h-10 w-10 object-contain" />}
                        <span className="truncate text-xs font-medium text-white/85">{nextFixture.away}</span>
                      </div>
                    </div>
                    {nextFixture.can_prepare ? <button type="button" onClick={() => onOpenFixture(nextFixture.watch_token)} className="rounded-lg bg-emerald-300 px-4 py-2.5 text-xs font-semibold text-[#07110d] transition hover:bg-emerald-200">Prepare for match <span aria-hidden="true">→</span></button> : <span className="rounded-lg border border-white/10 px-4 py-2.5 text-xs text-white/40">Available on matchday</span>}
                    </div>
                  </div>
                ) : (
                  <div className="px-5 py-6">
                    <p className="text-xs text-white/55">No upcoming fixture is available yet.</p>
                    <p className="mt-1 text-[10px] text-white/30">The season fixture list may not have been generated.</p>
                  </div>
                )}
              </section>

              {preSeasonCupFixtures.length > 0 && (
                <section className="mt-5 overflow-hidden rounded-2xl border border-violet-300/15 bg-[#101917]">
                  <div className="border-b border-white/[0.07] px-5 py-4">
                    <p className="text-[10px] font-semibold uppercase tracking-[0.2em] text-violet-200/70">Pre-season competitions</p>
                    <h3 className="mt-1 text-sm font-semibold">Your pre-season cup fixtures</h3>
                  </div>
                  <div className="divide-y divide-white/[0.05]">
                    {preSeasonCupFixtures.map((event) => (
                      <div key={event.id} className="flex flex-wrap items-center justify-between gap-3 px-5 py-3">
                        <div className="min-w-0">
                          <p className="text-xs font-semibold text-white/85">{event.subtitle}</p>
                          <p className="mt-1 text-[10px] text-white/40">{new Date(event.date + "T00:00:00").toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" })} · {event.cup_round || "Cup fixture"}</p>
                          <p className="mt-1 text-[10px] text-white/55">{event.title}</p>
                        </div>
                        {event.can_prepare ? (
                          <button type="button" onClick={() => onOpenFixture(event.watch_token)} className="rounded-lg bg-violet-300/15 px-3 py-2 text-[10px] font-semibold text-violet-100 transition hover:bg-violet-300/25">Prepare →</button>
                        ) : (
                          <span className="rounded-lg border border-white/10 px-3 py-2 text-[10px] text-white/35">Upcoming</span>
                        )}
                      </div>
                    ))}
                  </div>
                </section>
              )}

              <section className="mt-6 overflow-hidden rounded-2xl border border-sky-300/15 bg-[#101917]">
                <div className="flex flex-wrap items-center justify-between gap-3 border-b border-white/[0.07] px-5 py-4">
                  <div>
                    <p className="text-[10px] font-semibold uppercase tracking-[0.2em] text-sky-200/70">Europe</p>
                    <h3 className="mt-1 text-sm font-semibold">Champions League</h3>
                  </div>
                  {championsLeague && <span className="rounded-full border border-sky-300/20 bg-sky-300/[0.07] px-3 py-1.5 text-[10px] text-sky-100">{championsLeague.current_stage}</span>}
                </div>
                {championsLeagueLoading ? (
                  <p className="px-5 py-5 text-xs text-white/40">Loading European campaign…</p>
                ) : championsLeagueError ? (
                  <p className="px-5 py-5 text-xs text-rose-300">{championsLeagueError}</p>
                ) : championsLeague ? (
                  <div className="p-5">
                    <div className="rounded-xl border border-white/[0.07] bg-black/15 p-4">
                      <p className="text-[10px] font-semibold uppercase tracking-[0.16em] text-sky-200/65">Your European campaign</p>
                      {championsLeague.career_club_position ? (
                        <>
                          <div className="mt-3 flex flex-wrap items-end gap-x-3 gap-y-1">
                            <p className="text-3xl font-semibold tabular-nums">#{championsLeague.career_club_position}</p>
                            <p className="pb-1 text-xs text-white/45">League-phase position</p>
                          </div>
                          <p className="mt-3 text-xs leading-5 text-white/55">{championsLeague.league_phase_complete ? (championsLeague.career_club_position <= 8 ? "Your club has qualified directly for the quarter-finals." : "Your club has finished outside the top eight.") : championsLeague.career_club_position <= 8 ? "Your club is currently in a qualifying position for the quarter-finals." : "Your club needs to move into the top eight to qualify."}</p>
                          <div className="mt-4 grid gap-3 sm:grid-cols-2">
                            {championsLeague.fixtures.filter((fixture) => fixture.is_career_match && !fixture.played).slice(0, 2).map((fixture) => (
                              <div key={fixture.id} className="border-t border-white/[0.07] pt-3">
                                <p className="text-[9px] uppercase tracking-wider text-white/35">Next European fixture</p>
                                <p className="mt-1 text-xs font-semibold text-white/85">{fixture.home} vs {fixture.away}</p>
                                <p className="mt-1 text-[10px] text-white/40">{new Date(fixture.date + "T00:00:00").toLocaleDateString("en-GB", { day: "numeric", month: "short" })} · {fixture.stage}</p>
                              </div>
                            ))}
                          </div>
                        </>
                      ) : (
                        <p className="mt-3 text-xs leading-5 text-white/50">Your club is not among this season’s 15 selected Champions League entrants.</p>
                      )}
                    </div>
                  </div>
                ) : (
                  <p className="px-5 py-5 text-xs text-white/40">Champions League information is not available yet.</p>
                )}
              </section>

              <div className="mt-8">
                <div className="flex items-end justify-between gap-4">
                  <div>
                    <p className="text-[10px] font-semibold uppercase tracking-[0.2em] text-white/35">Your first priorities</p>
                    <h3 className="mt-2 text-xl font-semibold tracking-tight">Build your team</h3>
                  </div>
                  <span className="text-[10px] text-white/30">Pre-season checklist</span>
                </div>
                <div className="mt-4 grid gap-3 md:grid-cols-2">
                  <Priority number="01" title="Get to know the squad" description="Review player quality, positions, attributes and strengths." status="Next phase" />
                  <button type="button" onClick={onOpenTactics} className="rounded-xl border border-emerald-300/15 bg-emerald-300/[0.035] p-4 text-left transition hover:border-emerald-300/30 hover:bg-emerald-300/[0.07]"><div className="flex items-center justify-between"><span className="text-[10px] font-semibold tracking-wider text-emerald-200/70">02</span><span className="text-[9px] uppercase tracking-wider text-emerald-200">Open tactics →</span></div><h4 className="mt-3 text-sm font-semibold">Set your tactical identity</h4><p className="mt-2 text-xs leading-5 text-white/40">Choose a formation, assign roles and shape your starting XI.</p></button>
                </div>
              </div>
            </div>

            <aside className="space-y-4">
              <div className="rounded-2xl border border-white/[0.08] bg-white/[0.025] p-5">
                <p className="text-[10px] font-semibold uppercase tracking-[0.18em] text-white/35">Board briefing</p>
                <h3 className="mt-3 text-lg font-semibold">The expectation</h3>
                <p className="mt-2 text-sm leading-6 text-white/45">{career.objective ? `The board expects the club to finish in the top ${career.objective}. Your progress will shape its confidence and the funds made available to you.` : "The board has not set a league position target for this season. Establish a clear identity and build momentum."}</p>
                <div className="mt-5 border-t border-white/[0.07] pt-4">
                  <div className="flex items-center justify-between text-xs"><span className="text-white/40">Board confidence</span><strong className="text-white/80">{career.board_trust}%</strong></div>
                  <div className="mt-2 h-1.5 overflow-hidden rounded-full bg-white/10"><div className="h-full rounded-full bg-emerald-300" style={{ width: `${Math.max(0, Math.min(100, career.board_trust))}%` }} /></div>
                </div>
              </div>
              <div className="rounded-2xl border border-white/[0.08] bg-white/[0.025] p-5">
                <p className="text-[10px] font-semibold uppercase tracking-[0.18em] text-white/35">Transfer room</p>
                <div className="mt-3 flex items-baseline justify-between gap-3"><span className="text-xs text-white/45">Available to you</span><strong className="text-lg text-emerald-200">{money(career.available_transfer_budget)}</strong></div>
                <div className="mt-3 h-1.5 overflow-hidden rounded-full bg-white/10"><div className="h-full rounded-full bg-emerald-300" style={{ width: "100%" }} /></div>
                <p className="mt-3 text-[11px] leading-5 text-white/35">Your full club transfer allocation is available. The club's financial fair-play limits still apply.</p>
              </div>
              <div className="rounded-2xl border border-emerald-300/10 bg-emerald-300/[0.045] p-5">
                <p className="text-[10px] font-semibold uppercase tracking-[0.18em] text-emerald-200/60">Next milestone</p>
                <h3 className="mt-2 text-sm font-semibold text-white/85">Submit your first squad draft</h3>
                <p className="mt-2 text-xs leading-5 text-white/40">Your first team selection will be saved as a draft. You can keep adjusting it before the opening fixture.</p>
              </div>
            </aside>
          </div>
          ) : activeTab === "league" ? (
            <div className="mt-8">
              <div className="mb-5 flex flex-wrap items-end justify-between gap-4">
                <div>
                  <p className="text-[10px] font-semibold uppercase tracking-[0.2em] text-emerald-200/65">Competition centre</p>
                  <h2 className="mt-1 text-xl font-semibold">League overview</h2>
                  <p className="mt-1 text-xs text-white/40">Explore standings, fixtures and player performance across the season.</p>
                </div>
                <label className="flex min-w-[240px] flex-col gap-1.5 text-[10px] font-semibold uppercase tracking-wider text-white/40">
                  Select league
                  <select value={selectedLeague} onChange={(event) => setSelectedLeague(event.target.value)} className="rounded-lg border border-white/10 bg-[#101917] px-3 py-2.5 text-sm font-medium normal-case tracking-normal text-white outline-none transition focus:border-emerald-300/40">
                    {(leagueData?.available_leagues || []).map((league) => <option key={league} value={league}>{league}</option>)}
                  </select>
                </label>
              </div>
              <div className="mt-6 space-y-6">
                <section className="overflow-hidden rounded-2xl border border-white/[0.08] bg-[#101917]">
                  <div className="flex items-center justify-between gap-3 border-b border-white/[0.07] px-5 py-4">
                    <div>
                      <p className="text-[10px] font-semibold uppercase tracking-[0.2em] text-emerald-200/65">League</p>
                      <h3 className="mt-1 text-sm font-semibold">League table</h3>
                    </div>
                    <div className="flex items-center gap-3">
                      {(leagueData?.league || "").toLowerCase().includes("premier") || (leagueData?.league || "").toLowerCase().includes("la liga") || (leagueData?.league || "").toLowerCase().includes("bundesliga") ? <span className="flex items-center gap-1.5 text-[9px] text-blue-200/75"><span className="h-2 w-2 rounded-sm bg-blue-400/70" /> Top 5 · Champions League</span> : (leagueData?.league || "").toLowerCase().includes("uefa champions") ? <span className="flex items-center gap-1.5 text-[9px] text-emerald-200/75"><span className="h-2 w-2 rounded-sm bg-emerald-400/70" /> Top 8 · Quarter-finals</span> : null}
                      <span className="text-[10px] text-white/35">{leagueData?.league || career.club_name}</span>
                    </div>
                  </div>
                  {leagueLoading ? <p className="px-5 py-6 text-xs text-white/40">Loading standings…</p> : leagueError ? <p className="px-5 py-6 text-xs text-rose-300">{leagueError}</p> : (
                    <div className="max-h-[440px] overflow-y-auto">
                      <table className="w-full text-left text-sm">
                        <thead className="sticky top-0 bg-[#101917] text-[11px] uppercase tracking-wider text-white/45">
                          <tr><th className="px-2 py-3 text-xs font-semibold">#</th><th className="px-2 py-3 text-xs font-semibold">Club</th><th className="px-1.5 py-3 text-center text-xs font-semibold">P</th><th className="px-1.5 py-3 text-center text-xs font-semibold">GF</th><th className="px-1.5 py-3 text-center text-xs font-semibold">GA</th><th className="px-1.5 py-3 text-center text-xs font-semibold">GD</th><th className="px-1.5 py-3 text-center text-xs font-semibold">W</th><th className="px-1.5 py-3 text-center text-xs font-semibold">L</th><th className="px-1.5 py-3 text-center text-xs font-semibold">D</th><th className="px-3 py-3 text-right text-xs font-semibold text-white/65">Pts</th></tr>
                        </thead>
                        <tbody>
                          {leagueData?.table.map((row) => {
                            const leagueKey = (leagueData?.league || "").toLowerCase().replace(/[_-]+/g, " ");
                            const isPremierLeague = leagueKey.includes("premier");
                            const isChampionship = leagueKey.includes("championship");
                            const isLaLiga = leagueKey.includes("la liga") || leagueKey.includes("laliga");
                            const isBundesliga = leagueKey.includes("bundesliga");
                            const isUCL = leagueKey.includes("uefa champions");
                            const position = Number(row.position);
                            const isWinner = position === 1;
                            const isChampionsLeaguePlace = (isPremierLeague || isLaLiga || isBundesliga) && position <= 5;
                            const isUCLQuarterFinalPlace = isUCL && position <= 8;
                            const isAutomaticPromotion = isChampionship && position <= 2;
                            const isPlayoffPlace = isChampionship && position >= 3 && position <= 8;
                            const isRelegationPlace = (isPremierLeague || isChampionship || isLaLiga) && position >= (leagueData?.table.length ?? 0) - 2;
                            const rowTone = isRelegationPlace
                              ? "bg-rose-400/[0.075]"
                              : isChampionsLeaguePlace
                                ? "bg-blue-400/[0.14]"
                                : isUCLQuarterFinalPlace
                                  ? "bg-emerald-400/[0.11]"
                                  : isAutomaticPromotion
                                  ? "bg-emerald-400/[0.09]"
                                  : isPlayoffPlace
                                    ? "bg-amber-300/[0.055]"
                                    : "";
                            const boundary = isWinner || (isChampionship && position === 8) || (isChampionsLeaguePlace && position === 5) || (isUCLQuarterFinalPlace && position === 8)
                              ? "border-b-2 border-dotted border-white/35"
                              : "";
                            const currentClub = row.club_id === career.club_id;
                            return (
                            <tr key={row.club_id} className={`border-t border-white/[0.045] ${rowTone} ${boundary} ${currentClub ? "bg-emerald-300/[0.07] ring-1 ring-inset ring-emerald-300/10" : ""}`}>
                              <td className="px-2 py-3 tabular-nums text-white/55">{row.position}</td>
                              <td className="px-2 py-3">
                                <div className="flex min-w-0 items-center gap-2">
                                  {row.image ? <img src={row.image.startsWith("http") ? row.image : `${serverUrl}${row.image}`} alt="" className="h-5 w-5 shrink-0 object-contain" /> : null}
                                  <span className={`truncate ${row.club_id === career.club_id ? "font-semibold text-emerald-100" : "text-white/75"}`}>{row.club}</span>
                                </div>
                              </td>
                              <td className="px-1.5 py-3 text-center tabular-nums text-white/65">{row.gp}</td>
                              <td className="px-1.5 py-3 text-center tabular-nums text-white/65">{row.gf}</td>
                              <td className="px-1.5 py-3 text-center tabular-nums text-white/65">{row.ga}</td>
                              <td className="px-1.5 py-3 text-center tabular-nums text-white/65">{row.gd > 0 ? `+${row.gd}` : row.gd}</td>
                              <td className="px-1.5 py-3 text-center tabular-nums text-white/65">{row.wins}</td>
                              <td className="px-1.5 py-3 text-center tabular-nums text-white/65">{row.loses}</td>
                              <td className="px-1.5 py-3 text-center tabular-nums text-white/65">{row.draws}</td>
                              <td className="px-3 py-3 text-right font-semibold tabular-nums text-white">{row.pts}</td>
                            </tr>
                            );
                          })}
                        </tbody>
                      </table>
                    </div>
                  )}
                </section>
                <div className={`grid gap-6 ${leagueData?.league === leagueData?.career_league ? "xl:grid-cols-2" : "xl:grid-cols-1"}`}>
                  <section className="overflow-hidden rounded-2xl border border-white/[0.08] bg-[#101917]">
                    <div className="border-b border-white/[0.07] px-5 py-4">
                      <p className="text-[10px] font-semibold uppercase tracking-[0.2em] text-emerald-200/65">Season scheduler</p>
                      <h3 className="mt-1 text-sm font-semibold">League fixtures</h3>
                      <p className="mt-1 text-[11px] text-white/35">{leagueData?.upcoming_fixtures.length ?? 0} fixtures remaining across the league</p>
                    </div>
                    {leagueLoading ? <p className="px-5 py-6 text-xs text-white/40">Loading season schedule…</p> : leagueError ? <p className="px-5 py-6 text-xs text-rose-300">{leagueError}</p> : (
                      <div className="max-h-[560px] divide-y divide-white/[0.05] overflow-y-auto">
                        {(leagueData?.upcoming_fixtures.length || 0) > 0 ? leagueData?.upcoming_fixtures.map((fixture) => (
                          <div key={fixture.id} className={`flex items-center gap-3 px-4 py-3 ${fixture.is_career_club_home || fixture.is_career_club_away ? "bg-emerald-300/[0.045]" : ""}`}>
                            <span className="w-9 shrink-0 text-[11px] font-semibold text-white/50">GW {fixture.gw}</span>
                            <div className="flex min-w-0 flex-1 items-center gap-2">
                              {fixture.home_image ? <img src={fixture.home_image.startsWith("http") ? fixture.home_image : `${serverUrl}${fixture.home_image}`} alt="" className="h-5 w-5 shrink-0 object-contain" /> : null}
                              <span className="min-w-0 flex-1 truncate text-xs text-white/80">{fixture.home}</span>
                              <span className="text-[10px] text-white/35">vs</span>
                              <span className="min-w-0 flex-1 truncate text-right text-xs text-white/80">{fixture.away}</span>
                              {fixture.away_image ? <img src={fixture.away_image.startsWith("http") ? fixture.away_image : `${serverUrl}${fixture.away_image}`} alt="" className="h-5 w-5 shrink-0 object-contain" /> : null}
                            </div>
                          </div>
                        )) : <p className="px-5 py-5 text-xs text-white/40">The league schedule is complete.</p>}
                      </div>
                    )}
                  </section>

                  {leagueData?.league === leagueData?.career_league && (
                  <section className="overflow-hidden rounded-2xl border border-emerald-300/15 bg-[#101917]">
                    <div className="border-b border-white/[0.07] px-5 py-4">
                      <p className="text-[10px] font-semibold uppercase tracking-[0.2em] text-emerald-200/65">Your club</p>
                      <h3 className="mt-1 text-sm font-semibold">Remaining fixtures</h3>
                      <p className="mt-1 text-[11px] text-white/35">{leagueData?.career_fixtures.length ?? 0} matches left · opponent breakdown included</p>
                    </div>
                    {leagueLoading ? <p className="px-5 py-6 text-xs text-white/40">Loading your fixtures…</p> : leagueError ? <p className="px-5 py-6 text-xs text-rose-300">{leagueError}</p> : (
                      <div className="max-h-[560px] divide-y divide-white/[0.05] overflow-y-auto">
                        {(leagueData?.career_fixtures.length || 0) > 0 ? leagueData?.career_fixtures.map((fixture) => (
                          <div key={fixture.id} className="flex items-center gap-3 bg-emerald-300/[0.025] px-4 py-3">
                            <span className="w-9 shrink-0 text-[11px] font-semibold text-white/50">GW {fixture.gw}</span>
                            <div className="flex min-w-0 flex-1 items-center gap-2">
                              {fixture.home_image ? <img src={fixture.home_image.startsWith("http") ? fixture.home_image : `${serverUrl}${fixture.home_image}`} alt="" className="h-5 w-5 shrink-0 object-contain" /> : null}
                              <span className={`min-w-0 flex-1 truncate text-xs ${fixture.is_career_club_home ? "font-semibold text-emerald-100" : "text-white/75"}`}>{fixture.home}</span>
                              <span className="text-[10px] text-white/35">vs</span>
                              <span className={`min-w-0 flex-1 truncate text-right text-xs ${fixture.is_career_club_away ? "font-semibold text-emerald-100" : "text-white/75"}`}>{fixture.away}</span>
                              {fixture.away_image ? <img src={fixture.away_image.startsWith("http") ? fixture.away_image : `${serverUrl}${fixture.away_image}`} alt="" className="h-5 w-5 shrink-0 object-contain" /> : null}
                            </div>
                            {fixture.watch_token && nextFixture?.can_prepare && fixture.watch_token === nextFixture.watch_token ? <button type="button" onClick={() => onOpenFixture(fixture.watch_token)} className="shrink-0 rounded-md border border-emerald-300/20 px-2 py-1 text-[10px] text-emerald-200 hover:bg-emerald-300/10">Prepare</button> : null}
                          </div>
                        )) : <p className="px-5 py-5 text-xs text-white/40">You have no remaining league fixtures.</p>}
                      </div>
                    )}
                    {leagueData && leagueData.remaining_by_opponent.length > 0 && (
                      <div className="border-t border-white/[0.07] px-4 py-4">
                        <p className="mb-3 text-[10px] font-semibold uppercase tracking-wider text-white/45">Matches left against each team</p>
                        <div className="grid grid-cols-2 gap-2 sm:grid-cols-3">
                          {leagueData.remaining_by_opponent.map((opponent) => (
                            <div key={opponent.club_id} className="flex items-center justify-between gap-2 rounded-lg border border-white/[0.06] bg-black/15 px-2.5 py-2">
                              <span className="truncate text-[11px] text-white/65">{opponent.club}</span>
                              <span className="shrink-0 rounded-md bg-emerald-300/10 px-1.5 py-0.5 text-[11px] font-semibold tabular-nums text-emerald-200">{opponent.fixtures_remaining}</span>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}
                  </section>
                  )}
                </div>
                {(leagueData?.recent_results.length || 0) > 0 && (
                  <section className="overflow-hidden rounded-2xl border border-white/[0.08] bg-[#101917]">
                    <div className="border-b border-white/[0.07] px-5 py-4">
                      <p className="text-[10px] font-semibold uppercase tracking-[0.2em] text-white/40">Recent form</p>
                      <h3 className="mt-1 text-sm font-semibold">Latest league results</h3>
                    </div>
                    <div className="grid gap-x-6 px-4 py-2 sm:grid-cols-2 xl:grid-cols-3">
                      {leagueData.recent_results.map((fixture) => (
                        <div key={fixture.id} className="flex items-center gap-2 py-2.5">
                          <span className="w-9 shrink-0 text-[11px] text-white/45">GW {fixture.gw}</span>
                          <span className="min-w-0 flex-1 truncate text-xs text-white/80">{fixture.home}</span>
                          <strong className="shrink-0 text-xs tabular-nums text-white">{fixture.home_score} - {fixture.away_score}</strong>
                          <span className="min-w-0 flex-1 truncate text-right text-xs text-white/80">{fixture.away}</span>
                        </div>
                      ))}
                    </div>
                  </section>
                )}
                <section className="overflow-hidden rounded-2xl border border-white/[0.08] bg-[#101917]">
                  <div className="flex flex-col gap-3 border-b border-white/[0.07] px-5 py-4 sm:flex-row sm:items-center sm:justify-between">
                    <div>
                      <p className="text-[10px] font-semibold uppercase tracking-[0.2em] text-emerald-200/65">Competition analytics</p>
                      <h3 className="mt-1 text-sm font-semibold">Team &amp; player statistics</h3>
                      <p className="mt-1 text-[10px] text-white/35">Season-to-date totals from completed matches in the selected competition.</p>
                    </div>
                    <label className="flex items-center gap-2 text-[10px] text-white/45">
                      <span className="shrink-0">Competition</span>
                      <select value={selectedStatsCompetition || leagueData?.selected_competition || ""} onChange={(event) => setSelectedStatsCompetition(event.target.value)} className="min-w-[190px] rounded-lg border border-white/10 bg-[#17241e] px-3 py-2 text-xs text-white outline-none focus:border-emerald-300/50">
                        {(leagueData?.competition_options || []).map((option) => <option key={option.value} value={option.value}>{option.label}</option>)}
                      </select>
                    </label>
                  </div>
                  {leagueLoading ? <p className="px-5 py-6 text-xs text-white/40">Loading competition statistics…</p> : leagueError ? <p className="px-5 py-6 text-xs text-rose-300">{leagueError}</p> : leagueData?.competition_stats ? (
                    <div className="space-y-5 p-4">
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <p className="text-xs font-semibold text-white/85">{leagueData.competition_stats.name}</p>
                        <span className="rounded-full border border-white/[0.08] px-2.5 py-1 text-[10px] text-white/40">{leagueData.competition_stats.played_fixtures} completed matches</span>
                      </div>
                      <div>
                        <p className="mb-3 text-[10px] font-semibold uppercase tracking-wider text-white/45">Team rankings</p>
                        <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
                          {[
                            ["Goals", "goals", "G"], ["Expected goals", "xg", "xG"],
                            ["Assists", "assists", "A"], ["Possession", "possession", "%"],
                            ["Pass accuracy", "pass_accuracy", "%"], ["Chances created", "chance_creation", ""],
                            ["Tackles", "tackles", ""], ["Interceptions", "interceptions", ""],
                            ["Progressive passes", "progressive_passes", ""], ["Saves", "saves", ""],
                          ].map(([label, metric, suffix]) => <CompetitionRanking key={metric} title={label} rows={leagueData.competition_stats.team_leaderboards[metric] || []} metric={metric} suffix={suffix} kind="team" />)}
                        </div>
                      </div>
                      <div className="border-t border-white/[0.07] pt-5">
                        <p className="mb-3 text-[10px] font-semibold uppercase tracking-wider text-white/45">Player rankings</p>
                        <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
                          {[
                            ["Goals", "goals", "G"], ["Assists", "assists", "A"],
                            ["Expected goals", "xg", "xG"], ["Expected assists", "xa", "xA"],
                            ["Shots on target", "shots_on_target", ""], ["Pass accuracy", "pass_accuracy", "%"],
                            ["Chances created", "chance_creation", ""], ["Progressive passes", "progressive_passes", ""],
                            ["Progressive carries", "progressive_carries", ""], ["Tackles", "tackles", ""],
                            ["Interceptions", "interceptions", ""], ["Saves", "saves", ""],
                          ].map(([label, metric, suffix]) => <CompetitionRanking key={metric} title={label} rows={leagueData.competition_stats.player_leaderboards[metric] || []} metric={metric} suffix={suffix} kind="player" />)}
                        </div>
                      </div>
                    </div>
                  ) : <p className="px-5 py-6 text-xs text-white/40">No statistics are available for this competition yet.</p>}
                </section>
              </div>
            </div>
          ) : activeTab === "shortlist" ? (
            <ManagerShortlist careerId={career.career_id} clubId={career.club_id} />
           ) : activeTab === "inbox" ? (
            <ManagerInbox careerId={career.career_id} onUnreadChange={setInboxUnread} />
          ) : activeTab === "trophies" ? (
            <ManagerTrophyCabinet managerId={manager.id} managerName={manager.name} />
          ) : (
            <ManagerScouting careerId={career.career_id} />
          )}
          <p className="mt-10 border-t border-white/[0.06] pt-5 text-[10px] text-white/25">TOUCHLINE · MANAGER CAREER</p>
        </section>
      </div>

      {resetDialogOpen && !resetLoading && (
        <div className="fixed inset-0 z-50 flex items-center justify-center overflow-y-auto bg-black/80 p-4 backdrop-blur-md">
          <section role="dialog" aria-modal="true" aria-labelledby="world-reset-title" className="my-auto w-full max-w-lg overflow-hidden rounded-2xl border border-rose-300/15 bg-[#0d1513] shadow-2xl">
            <div className="border-b border-white/[0.07] px-6 py-5">
              <p className="text-[10px] font-semibold uppercase tracking-[0.22em] text-rose-200/65">Destructive action</p>
              <h2 id="world-reset-title" className="mt-2 text-xl font-semibold text-white">{resetResult ? "Football world rebuilt" : "Reset the entire football world?"}</h2>
              <p className="mt-2 text-sm leading-6 text-white/45">{resetResult ? "A fresh world has been generated. Your Django accounts and authentication data have been preserved." : "This clears the generated football world and career data, then rebuilds clubs, players, managers and fixtures from the source datasets."}</p>
            </div>
            {resetResult ? (
              <div className="p-6">
                <div className="grid grid-cols-2 gap-3 sm:grid-cols-3">
                  {[
                    ["Clubs", resetResult.counts.clubs], ["Players", resetResult.counts.players],
                    ["Managers", resetResult.counts.managers], ["Fixtures", resetResult.counts.fixtures],
                    ["News items", resetResult.counts.news], ["Scouting runs", resetResult.counts.scouting_runs],
                  ].map(([label, value]) => <div key={label} className="rounded-xl border border-emerald-300/10 bg-emerald-300/[0.045] p-3"><p className="text-[10px] text-white/40">{label}</p><p className="mt-1 text-lg font-semibold tabular-nums text-emerald-100">{value}</p></div>)}
                </div>
                <button type="button" onClick={onExit} className="mt-6 w-full rounded-xl bg-emerald-300 px-4 py-3 text-sm font-semibold text-[#07110d] hover:bg-emerald-200">Return to start</button>
              </div>
            ) : (
              <div className="p-6">
                <div className="rounded-xl border border-rose-300/10 bg-rose-300/[0.045] p-4">
                  <p className="text-xs font-semibold text-rose-100/90">Generated data that will be deleted</p>
                  <p className="mt-2 text-xs leading-5 text-white/50">Clubs, players, managers, fixtures, career saves, results, tactical drafts, transfers, scouting data, player form and statistics, awards and generated news.</p>
                  <p className="mt-3 text-xs leading-5 text-emerald-100/65">Django users, staff accounts, authentication records and migrations are preserved.</p>
                </div>
                <label htmlFor="world-reset-confirmation" className="mt-5 block text-xs font-medium text-white/65">Type <strong className="text-white">RESET WORLD</strong> to confirm</label>
                <input id="world-reset-confirmation" value={resetPhrase} onChange={(event) => setResetPhrase(event.target.value)} placeholder="RESET WORLD" autoComplete="off" className="mt-2 w-full rounded-xl border border-white/10 bg-black/25 px-4 py-3 text-sm text-white outline-none placeholder:text-white/20 focus:border-rose-300/40" />
                {resetError && <p role="alert" className="mt-3 text-xs leading-5 text-rose-300">{resetError}</p>}
                <div className="mt-6 flex flex-col-reverse gap-2 sm:flex-row sm:justify-end">
                  <button type="button" onClick={() => setResetDialogOpen(false)} className="rounded-xl border border-white/10 px-4 py-3 text-xs font-medium text-white/65 hover:bg-white/[0.05]">Cancel</button>
                  <button type="button" disabled={resetPhrase !== "RESET WORLD"} onClick={handleWorldReset} className="rounded-xl bg-rose-400 px-4 py-3 text-xs font-semibold text-[#1b080b] transition hover:bg-rose-300 disabled:cursor-not-allowed disabled:opacity-35">Reset and regenerate world</button>
                </div>
              </div>
            )}
          </section>
        </div>
      )}

      {resetLoading && (
        <div className="fixed inset-0 z-[60] flex min-h-screen items-center justify-center overflow-hidden bg-[#070d0b] px-5 py-10" role="status" aria-live="polite" aria-label="Resetting and rebuilding the football world">
          <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(ellipse_at_50%_35%,rgba(16,185,129,0.16),transparent_48%)]" />
          <div className="pointer-events-none absolute inset-0 opacity-[0.07]" style={{backgroundImage:"linear-gradient(rgba(255,255,255,.25) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,.25) 1px, transparent 1px)",backgroundSize:"44px 44px"}} />
          <div className="relative w-full max-w-xl text-center">
            <div className="mx-auto flex h-20 w-20 items-center justify-center rounded-3xl border border-emerald-200/20 bg-emerald-200/[0.07] shadow-[0_0_70px_rgba(16,185,129,0.12)]">
              <div className="h-10 w-10 animate-spin rounded-full border-2 border-emerald-100/15 border-t-emerald-200" />
            </div>
            <p className="mt-9 text-[10px] font-semibold uppercase tracking-[0.3em] text-emerald-200/65">Touchline · World operations</p>
            <h2 className="mt-4 text-3xl font-semibold tracking-tight text-white sm:text-4xl">Rebuilding the football world</h2>
            <p className="mx-auto mt-4 max-w-md text-sm leading-6 text-white/45">The existing generated world is being cleared and a fresh football universe is being created. This may take a few moments.</p>
            <div className="mx-auto mt-10 max-w-sm">
              <div className="h-1.5 overflow-hidden rounded-full bg-white/10"><div className="h-full w-1/3 animate-[world-reset-progress_1.6s_ease-in-out_infinite] rounded-full bg-gradient-to-r from-emerald-400/40 via-emerald-200 to-emerald-400/40" /></div>
              <p className="mt-4 text-[10px] font-medium uppercase tracking-[0.2em] text-white/35">Resetting data · Regenerating datasets · Preparing new season</p>
            </div>
            <p className="mt-12 text-[10px] text-white/20">Please keep this window open until the process is complete.</p>
          </div>
          <style>{`@keyframes world-reset-progress { 0% { transform: translateX(-120%); } 100% { transform: translateX(420%); } }`}</style>
        </div>
      )}
    </main>
  );
};

const LeagueLeaderboard: React.FC<{
  title: string;
  metric: "goals" | "assists" | "form";
  players: CareerDashboardData["leaderboards"]["top_scorers"];
}> = ({ title, metric, players }) => (
  <div className="min-w-0 rounded-xl border border-white/[0.07] bg-black/15 p-3">
    <h4 className="mb-3 text-xs font-semibold text-white/85">{title}</h4>
    {players.length ? <div className="space-y-2.5">
      {players.map((player, index) => (
        <div key={player.player_id} className="flex min-w-0 items-center gap-2">
          <span className="w-4 shrink-0 text-[10px] tabular-nums text-white/30">{index + 1}</span>
          <div className="h-8 w-8 shrink-0 overflow-hidden rounded-full bg-white/[0.06]">
            {player.image ? <img src={player.image.startsWith("http") ? player.image : `${serverUrl}${player.image}`} alt="" className="h-full w-full object-cover" /> : null}
          </div>
          <div className="min-w-0 flex-1">
            <p className="truncate text-[11px] font-medium text-white/85">{player.name}</p>
            <p className="truncate text-[10px] text-white/35">{player.club} · {player.position}</p>
          </div>
          <strong className="shrink-0 text-xs tabular-nums text-emerald-200">
            {metric === "form" ? (player.form_rating ?? 0).toFixed(2) : player[metric]}
            <span className="ml-1 text-[9px] font-normal text-white/35">{metric === "form" ? "/10" : metric === "goals" ? "G" : "A"}</span>
          </strong>
        </div>
      ))}
    </div> : <p className="py-4 text-[11px] text-white/35">No player data available yet.</p>}
  </div>
);

const CompetitionRanking: React.FC<{
  title: string;
  rows: CareerDashboardData["competition_stats"]["teams"];
  metric: string;
  suffix: string;
  kind: "team" | "player";
}> = ({ title, rows, metric, suffix, kind }) => (
  <div className="min-w-0 rounded-xl border border-white/[0.07] bg-black/15 p-3">
    <h4 className="mb-3 text-xs font-semibold text-white/85">{title}</h4>
    {rows.length ? <div className="space-y-2.5">
      {rows.slice(0, 5).map((row, index) => {
        const name = kind === "team" ? row.club : row.name;
        const image = kind === "team" ? row.club_image : row.image;
        const value = Number(row[metric] || 0);
        return <div key={kind === "team" ? row.club_id : row.player_id} className="flex min-w-0 items-center gap-2">
          <span className="w-4 shrink-0 text-[10px] tabular-nums text-white/30">{index + 1}</span>
          <div className={kind === "team" ? "h-7 w-7 shrink-0 rounded-md bg-white/[0.04] p-1" : "h-7 w-7 shrink-0 overflow-hidden rounded-full bg-white/[0.06]"}>
            {image ? <img src={image.startsWith("http") ? image : serverUrl + image} alt="" className="h-full w-full object-contain" /> : null}
          </div>
          <div className="min-w-0 flex-1">
            <p className="truncate text-[11px] font-medium text-white/85">{name}</p>
            {kind === "player" && <p className="truncate text-[10px] text-white/35">{row.club} · {row.position}</p>}
          </div>
          <strong className="shrink-0 text-xs tabular-nums text-emerald-200">{Number.isInteger(value) ? value : value.toFixed(1)}<span className="ml-1 text-[9px] font-normal text-white/35">{suffix}</span></strong>
        </div>;
      })}
    </div> : <p className="py-4 text-[11px] text-white/35">No statistics recorded yet.</p>}
  </div>
);

const Metric: React.FC<{ label: string; value: string; note: string; accent?: boolean }> = ({ label, value, note, accent }) => (
  <div className="rounded-xl border border-white/[0.07] bg-white/[0.025] p-4">
    <p className="text-[10px] text-white/40">{label}</p>
    <p className={`mt-2 truncate text-xl font-semibold tracking-tight ${accent ? "text-emerald-200" : "text-white/90"}`}>{value}</p>
    <p className="mt-1 text-[10px] text-white/30">{note}</p>
  </div>
);

const Priority: React.FC<{ number: string; title: string; description: string; status: string }> = ({ number, title, description, status }) => (
  <div className="rounded-xl border border-white/[0.07] bg-white/[0.025] p-4">
    <div className="flex items-center justify-between"><span className="text-[10px] font-semibold tracking-wider text-emerald-200/70">{number}</span><span className="text-[9px] uppercase tracking-wider text-white/30">{status}</span></div>
    <h4 className="mt-3 text-sm font-semibold">{title}</h4>
    <p className="mt-2 text-xs leading-5 text-white/40">{description}</p>
  </div>
);

export default ManagerHome;
