import React, { useEffect, useState } from "react";
import { fetchManagerMoves, ManagerFeedEvent } from "../../api/manager";
import { serverUrl } from "../../utils/utils";

const imageUrl = (value?: string) => value
  ? value.startsWith("http") ? value : `${serverUrl}${value}`
  : "";

const formatDate = (value: string) => {
  const date = new Date(value);
  return Number.isNaN(date.getTime())
    ? "Recently"
    : date.toLocaleString("en-GB", { day: "numeric", month: "short", year: "numeric" });
};

const initials = (name: string) => name
  .split(/\\s+/)
  .filter(Boolean)
  .slice(0, 2)
  .map((part) => part[0])
  .join("")
  .toUpperCase();

const Portrait: React.FC<{ name: string; image?: string; size?: "sm" | "lg" }> = ({ name, image, size = "lg" }) => {
  const src = imageUrl(image);
  return (
    <div className={`${size === "lg" ? "h-16 w-16 sm:h-[72px] sm:w-[72px]" : "h-12 w-12"} shrink-0 overflow-hidden rounded-2xl border border-white/[0.09] bg-black/25`}>
      {src
        ? <img src={src} alt="" className="h-full w-full object-cover object-top" />
        : <div className="flex h-full items-center justify-center text-sm font-semibold text-white/50">{initials(name)}</div>}
    </div>
  );
};

const ManagerNews: React.FC<{ onBack: () => void; mode: "moves" | "player-awards" | "manager-awards" }> = ({ onBack, mode }) => {
  const [events, setEvents] = useState<ManagerFeedEvent[]>([]);
  const [loading, setLoading] = useState(true);\n  const [leagues, setLeagues] = useState<string[]>([]);\n  const [selectedLeague, setSelectedLeague] = useState("All leagues");
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError("");
    fetchManagerMoves(selectedLeague)
      .then((data) => {
        if (!active) return;
        setEvents(data.events);
        setLeagues(data.leagues);
      })
      .catch((reason: Error) => { if (active) setError(reason.message); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [selectedLeague]);

  const visibleEvents = events.filter((event) => mode === "moves" ? event.type === "manager_move" : mode === "player-awards" ? event.type === "player_of_month" : event.type === "manager_of_month");
  const pageTitle = mode === "moves" ? "Manager movements" : mode === "player-awards" ? "Player of the Month" : "Manager of the Month";
  const pageDescription = mode === "moves" ? "Appointments and departures from clubs across the league." : mode === "player-awards" ? "Every monthly player award winner, with their club and performance." : "Every monthly manager award winner and their results during the month.";

  return (
    <main className="relative min-h-screen overflow-hidden bg-[#080d0c] text-white">
      <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(ellipse_at_75%_0%,rgba(16,185,129,0.12),transparent_36%)]" />
      <div className="relative mx-auto min-h-screen w-full max-w-[1200px] px-5 py-7 sm:px-8 lg:px-10 lg:py-9">
        <header className="flex flex-wrap items-end justify-between gap-5 border-b border-white/[0.07] pb-6">
          <div>
            <button type="button" onClick={onBack} className="mb-5 inline-flex items-center gap-2 text-xs text-white/45 transition hover:text-white">
              <span aria-hidden="true">←</span> Back to headquarters
            </button>
            <p className="text-[10px] font-semibold uppercase tracking-[0.22em] text-emerald-200/65">Touchline · Career world</p>
            <h1 className="mt-2 text-3xl font-semibold tracking-tight sm:text-4xl">{pageTitle}</h1>
            <p className="mt-2 max-w-xl text-sm leading-6 text-white/40">{pageDescription}</p>
          </div>
          
        </header>

        <section className="mt-7">
          <div className="mb-5 flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-white/[0.07] bg-[#101917] p-4">
            <div>
              <p className="text-[10px] font-semibold uppercase tracking-[0.16em] text-white/35">Competition filter</p>
              <p className="mt-1 text-xs text-white/55">Choose which league's {mode === "moves" ? "manager movements" : mode === "player-awards" ? "monthly player awards" : "monthly manager awards"} to view.</p>
            </div>
            <select
              value={selectedLeague}
              onChange={(event) => setSelectedLeague(event.target.value)}
              className="min-w-[190px] rounded-xl border border-white/[0.12] bg-[#0a1210] px-4 py-3 text-sm font-medium text-white outline-none transition focus:border-emerald-300/50"
              aria-label="Filter by league"
            >
              <option value="All leagues">All leagues</option>
              {leagues.map((league) => <option key={league} value={league}>{league}</option>)}
            </select>
          </div>
          <div className="mb-4">
            <p className="text-[10px] font-semibold uppercase tracking-[0.18em] text-white/30">Around the league</p>
            <h2 className="mt-1 text-lg font-semibold">{pageTitle}</h2>
          </div>

          {loading ? (
            <div className="rounded-2xl border border-white/[0.07] bg-[#101917] px-5 py-14 text-center text-sm text-white/40">Loading career updates…</div>
          ) : error ? (
            <div role="alert" className="rounded-2xl border border-rose-300/15 bg-rose-300/[0.04] px-5 py-8 text-sm text-rose-200/80">{error}</div>
          ) : visibleEvents.length ? (
            <div className="space-y-3">
              {visibleEvents.map((event) => (
                <article key={event.id} className="relative overflow-hidden rounded-2xl border border-white/[0.08] bg-[#101917] p-4 transition hover:border-white/[0.14] sm:p-5">
                  <div className={`pointer-events-none absolute inset-y-0 left-0 w-1 ${event.type === "manager_move" ? "bg-gradient-to-b from-sky-300/70 to-sky-300/10" : "bg-gradient-to-b from-amber-300/80 to-amber-300/10"}`} />
                  <div className="flex flex-wrap items-center justify-between gap-3 border-b border-white/[0.06] pb-4">
                    <div className="flex min-w-0 items-center gap-3">
                      <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl border border-white/[0.07] bg-black/20 p-2">
                        {imageUrl(event.club_image)
                          ? <img src={imageUrl(event.club_image)} alt="" className="h-full w-full object-contain" />
                          : <span className="text-sm font-bold text-white/45">{initials(event.club || "League")}</span>}
                      </div>
                      <div className="min-w-0">
                        <p className="truncate text-sm font-semibold text-white">{event.club || event.league || "Premier League"}</p>
                        <p className="mt-0.5 text-[10px] text-white/35">{event.season} season · {formatDate(event.created_at)}</p>
                      </div>
                    </div>
                    <EventLabel type={event.type} month={event.month} />
                  </div>

                  {event.type === "manager_move" ? (
                    <div className="grid items-center gap-3 pt-4 sm:grid-cols-[minmax(0,1fr)_auto_minmax(0,1fr)]">
                      {event.previous_manager ? (
                        <PersonPanel name={event.previous_manager} image={event.previous_manager_image} label="Sacked" tone="rose" />
                      ) : (
                        <div className="rounded-xl border border-white/[0.06] bg-white/[0.02] px-4 py-5 text-xs text-white/35">Manager vacancy</div>
                      )}
                      <div className="flex items-center justify-center gap-2 py-1 sm:flex-col sm:py-0">
                        <span className="h-px w-7 bg-white/10 sm:h-7 sm:w-px" />
                        <span className="rounded-full border border-white/[0.08] bg-black/20 px-3 py-1.5 text-[9px] font-bold uppercase tracking-wider text-white/45">Appointment</span>
                        <span className="h-px w-7 bg-white/10 sm:h-7 sm:w-px" />
                      </div>
                      <PersonPanel name={event.appointed_manager || "New manager"} image={event.appointed_manager_image} label="Hired" tone="emerald" />
                    </div>
                  ) : event.type === "player_of_month" ? (
                    <div className="flex flex-wrap items-center gap-4 pt-4">
                      <Portrait name={event.player || "Player"} image={event.player_image} />
                      <div className="min-w-0 flex-1">
                        <p className="text-[9px] font-semibold uppercase tracking-[0.16em] text-amber-200/70">Player of the Month</p>
                        <h3 className="mt-1 text-lg font-semibold text-white">{event.player}</h3>
                        <p className="mt-0.5 text-xs text-white/40">{event.club}</p>
                      </div>
                      <div className="grid grid-cols-3 gap-2 text-center">
                        <AwardMetric label="Rating" value={event.average_rating ?? "—"} />
                        <AwardMetric label="Goals" value={event.goals ?? 0} />
                        <AwardMetric label="Assists" value={event.assists ?? 0} />
                      </div>
                    </div>
                  ) : (
                    <div className="flex flex-wrap items-center gap-4 pt-4">
                      <Portrait name={event.manager || "Manager"} image={event.manager_image} />
                      <div className="min-w-0 flex-1">
                        <p className="text-[9px] font-semibold uppercase tracking-[0.16em] text-amber-200/70">Manager of the Month</p>
                        <h3 className="mt-1 text-lg font-semibold text-white">{event.manager}</h3>
                        <p className="mt-0.5 text-xs text-white/40">{event.club}</p>
                      </div>
                      <div className="grid grid-cols-4 gap-2 text-center">
                        <AwardMetric label="Points" value={event.points ?? 0} />
                        <AwardMetric label="Wins" value={event.wins ?? 0} />
                        <AwardMetric label="Draws" value={event.draws ?? 0} />
                        <AwardMetric label="Losses" value={event.losses ?? 0} />
                      </div>
                    </div>
                  )}
                </article>
              ))}
            </div>
          ) : (
            <div className="rounded-2xl border border-dashed border-white/[0.1] bg-white/[0.015] px-6 py-16 text-center">
              <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl border border-white/[0.08] bg-white/[0.035] text-xl text-white/35">✦</div>
              <h3 className="mt-4 text-sm font-semibold text-white/75">{mode === "moves" ? "No manager movements yet" : mode === "player-awards" ? "No Player of the Month awards yet" : "No Manager of the Month awards yet"}</h3>
              <p className="mx-auto mt-2 max-w-md text-xs leading-5 text-white/40">{mode === "moves" ? "Club appointments and departures will appear here as the season progresses." : "Monthly award winners will appear here as each month is completed."}</p>
            </div>
          )}
        </section>
        <p className="mt-10 border-t border-white/[0.06] pt-5 text-[10px] text-white/25">TOUCHLINE · CAREER UPDATES</p>
      </div>
    </main>
  );
};

const SummaryStat: React.FC<{ label: string; value: number }> = ({ label, value }) => (
  <div className="min-w-[92px] rounded-2xl border border-white/[0.08] bg-white/[0.025] px-3 py-3">
    <p className="text-[9px] font-semibold uppercase tracking-[0.14em] text-white/35">{label}</p>
    <p className="mt-1 text-xl font-semibold tabular-nums text-white">{value}</p>
  </div>
);

const EventLabel: React.FC<{ type: ManagerFeedEvent["type"]; month?: string }> = ({ type, month }) => {
  const label = type === "manager_move" ? "Manager movement" : type === "player_of_month" ? "Player of the Month" : "Manager of the Month";
  return <span className={`rounded-full border px-3 py-1.5 text-[9px] font-semibold uppercase tracking-[0.12em] ${type === "manager_move" ? "border-sky-300/20 bg-sky-300/[0.07] text-sky-100" : "border-amber-300/20 bg-amber-300/[0.07] text-amber-100"}`}>{month ? `${label} · ${month}` : label}</span>;
};

const AwardMetric: React.FC<{ label: string; value: string | number }> = ({ label, value }) => (
  <div className="min-w-[54px] rounded-xl border border-white/[0.07] bg-black/20 px-3 py-2">
    <p className="text-sm font-semibold tabular-nums text-white">{value}</p>
    <p className="mt-1 text-[8px] font-semibold uppercase tracking-wider text-white/35">{label}</p>
  </div>
);

const PersonPanel: React.FC<{ name: string; image?: string; label: string; tone: "rose" | "emerald" }> = ({ name, image, label, tone }) => {
  const outgoing = tone === "rose";
  return (
    <div className={`flex min-w-0 items-center gap-3 rounded-xl border px-3 py-3 ${outgoing ? "border-rose-300/10 bg-rose-300/[0.035]" : "border-emerald-300/10 bg-emerald-300/[0.045]"}`}>
      <Portrait name={name} image={image} size="sm" />
      <div className="min-w-0 flex-1">
        <p className={`text-[9px] font-semibold uppercase tracking-[0.16em] ${outgoing ? "text-rose-200/65" : "text-emerald-200/70"}`}>{label}</p>
        <p className="mt-1 break-words text-sm font-semibold leading-5 text-white/90">{name}</p>
      </div>
    </div>
  );
};

export default ManagerNews;
