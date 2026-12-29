import React, { useCallback, useEffect, useMemo, useState } from "react";
import {
  CareerCalendarData,
  CareerCalendarEvent,
  advanceCareerCalendar,
  fetchCareerCalendar,
} from "../../api/manager";

interface ManagerCalendarProps {
  careerId: number;
  onBack: () => void;
  onOpenFixture: (watchToken: string) => void;
}

const monthKey = (value: Date) => `${value.getFullYear()}-${String(value.getMonth() + 1).padStart(2, "0")}`;
const dateKey = (value: Date) => `${value.getFullYear()}-${String(value.getMonth() + 1).padStart(2, "0")}-${String(value.getDate()).padStart(2, "0")}`;
const parseDate = (value: string) => new Date(`${value}T12:00:00`);

const LEAGUE_FILTERS = [
  { key: "Premier League", label: "Premier League", active: "border-sky-300/30 bg-sky-300/10 text-sky-100" },
  { key: "English Championship League", label: "Championship", active: "border-amber-300/30 bg-amber-300/10 text-amber-100" },
  { key: "Bundesliga", label: "Bundesliga", active: "border-red-300/30 bg-red-300/10 text-red-100" },
  { key: "La Liga", label: "La Liga", active: "border-rose-300/30 bg-rose-300/10 text-rose-100" },
  { key: "UEFA Champions League", label: "Champions League", active: "border-blue-300/30 bg-blue-300/10 text-blue-100" },
] as const;

const ManagerCalendar: React.FC<ManagerCalendarProps> = ({ careerId, onBack, onOpenFixture }) => {
  const [calendar, setCalendar] = useState<CareerCalendarData | null>(null);
  const [displayMonth, setDisplayMonth] = useState("");
  const [selectedDate, setSelectedDate] = useState("");
  const [loading, setLoading] = useState(true);
  const [advancing, setAdvancing] = useState(false);
  const [error, setError] = useState("");
  const [showCupFixtures, setShowCupFixtures] = useState(true);
  const [visibleLeagues, setVisibleLeagues] = useState<Record<string, boolean>>({
    "Premier League": true,
    "English Championship League": true,
    "Bundesliga": true,
    "La Liga": true,
    "UEFA Champions League": true,
  });

  const load = useCallback(async (month?: string) => {
    setLoading(true);
    setError("");
    try {
      const result = await fetchCareerCalendar(careerId, month);
      setCalendar(result);
      const key = month || result.current_date.slice(0, 7);
      setDisplayMonth(key);
      if (!selectedDate || !selectedDate.startsWith(key)) setSelectedDate(month ? `${key}-01` : result.current_date);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to load the calendar.");
    } finally {
      setLoading(false);
    }
  }, [careerId, selectedDate]);

  useEffect(() => { void load(); }, [careerId]);

  const monthDate = displayMonth ? parseDate(`${displayMonth}-01`) : new Date();
  const monthLabel = monthDate.toLocaleDateString("en-GB", { month: "long", year: "numeric" });
  const eventsByDate = useMemo(() => {
    const grouped = new Map<string, CareerCalendarEvent[]>();
    for (const event of calendar?.events || []) {
      if (event.type === "fixture" && (event.is_cup ? !showCupFixtures : !visibleLeagues[event.league])) continue;
      const list = grouped.get(event.date) || [];
      list.push(event);
      grouped.set(event.date, list);
    }
    return grouped;
  }, [calendar?.events, visibleLeagues, showCupFixtures]);

  const gridDays = useMemo(() => {
    const first = new Date(monthDate.getFullYear(), monthDate.getMonth(), 1, 12);
    const offset = (first.getDay() + 6) % 7;
    const start = new Date(first);
    start.setDate(first.getDate() - offset);
    return Array.from({ length: 42 }, (_, index) => {
      const day = new Date(start);
      day.setDate(start.getDate() + index);
      return day;
    });
  }, [displayMonth]);

  const selectedEvents = eventsByDate.get(selectedDate) || [];
  const currentDate = calendar?.current_date || "";
  const moveMonth = (amount: number) => {
    const next = new Date(monthDate);
    next.setMonth(next.getMonth() + amount);
    void load(monthKey(next));
  };

  const advanceDay = async () => {
    if (advancing || !calendar?.can_advance) return;
    setAdvancing(true);
    setError("");
    try {
      const result = await advanceCareerCalendar(careerId);
      if (result.blocked_by_fixture) {
        setCalendar(result);
        setError(`Matchday: ${result.blocked_by_fixture.home} vs ${result.blocked_by_fixture.away}. Play this fixture before advancing again.`);
        if (result.blocked_by_fixture.watch_token) onOpenFixture(result.blocked_by_fixture.watch_token);
        return;
      }
      setCalendar(result);
      const nextMonth = result.current_date.slice(0, 7);
      setDisplayMonth(nextMonth);
      setSelectedDate(result.current_date);
      if (nextMonth !== displayMonth) await load(nextMonth);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to advance the calendar.");
    } finally {
      setAdvancing(false);
    }
  };

  return (
    <main className="min-h-screen bg-[#080d0c] px-4 py-5 text-white sm:px-6">
      <div className="mx-auto max-w-[1180px]">
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-white/[0.08] pb-4">
          <div>
            <button type="button" onClick={onBack} className="mb-2 text-xs text-white/45 transition hover:text-white">← Back to headquarters</button>
            <p className="text-[10px] font-semibold uppercase tracking-[0.2em] text-emerald-200/65">Manager workspace</p>
            <h1 className="mt-1 text-2xl font-semibold tracking-tight">Calendar</h1>
            <p className="mt-1 text-xs text-white/40">The shared football world calendar for {calendar?.club || "your club"}.</p>
          </div>
          <div className="flex items-center gap-3 rounded-xl border border-white/[0.08] bg-white/[0.025] px-3 py-2.5">
            <div>
              <p className="text-[9px] uppercase tracking-wider text-white/35">Today in your career</p>
              <p className="mt-1 text-sm font-semibold text-emerald-100">{currentDate ? parseDate(currentDate).toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" }) : "Loading…"}</p>
            </div>
            <button type="button" onClick={advanceDay} disabled={advancing || loading || !calendar?.can_advance} className="rounded-lg bg-emerald-300 px-3 py-2 text-xs font-semibold text-[#07110d] transition hover:bg-emerald-200 disabled:cursor-not-allowed disabled:opacity-40">
              {advancing ? "Advancing…" : "Continue one day →"}
            </button>
          </div>
        </div>

        {error && <div className="mt-4 rounded-xl border border-amber-300/20 bg-amber-300/[0.06] px-4 py-3 text-xs text-amber-100/85">{error}</div>}

        <div className="mt-5 grid gap-4 xl:grid-cols-[minmax(0,1fr)_280px]">
          <section className="overflow-hidden rounded-2xl border border-white/[0.08] bg-[#101917]">
            <div className="flex items-center justify-between border-b border-white/[0.07] px-4 py-3">
              <div>
                <p className="text-[9px] uppercase tracking-[0.18em] text-emerald-200/60">Season schedule</p>
                <h2 className="mt-1 text-base font-semibold">{monthLabel}</h2>
              </div>
              <div className="flex gap-2">
                <button type="button" onClick={() => moveMonth(-1)} aria-label="Previous month" className="h-8 w-8 rounded-lg border border-white/10 text-white/65 hover:bg-white/[0.06]">‹</button>
                <button type="button" onClick={() => moveMonth(1)} aria-label="Next month" className="h-8 w-8 rounded-lg border border-white/10 text-white/65 hover:bg-white/[0.06]">›</button>
              </div>
            </div>

            <div className="flex flex-wrap items-center gap-2 border-b border-white/[0.06] px-3 py-2">
              <span className="mr-1 text-[9px] uppercase tracking-wider text-white/35">Show games</span>
              {LEAGUE_FILTERS.map((league) => {
                const active = visibleLeagues[league.key];
                return (
                  <button
                    key={league.key}
                    type="button"
                    aria-pressed={active}
                    onClick={() => setVisibleLeagues((current) => ({ ...current, [league.key]: !current[league.key] }))}
                    className={`rounded-full border px-2.5 py-1 text-[9px] font-semibold transition ${active ? league.active : "border-white/10 bg-white/[0.025] text-white/35"}`}
                  >
                    {active ? "✓ " : ""}{league.label}
                  </button>
                );
              })}
              <button type="button" aria-pressed={showCupFixtures} onClick={() => setShowCupFixtures((value) => !value)} className={`rounded-full border px-2.5 py-1 text-[9px] font-semibold transition ${showCupFixtures ? "border-violet-300/30 bg-violet-300/10 text-violet-100" : "border-white/10 bg-white/[0.025] text-white/35"}`}>{showCupFixtures ? "✓ " : ""}Cup fixtures</button>
              <span className="ml-auto inline-flex items-center gap-1.5 text-[9px] text-white/45">
                <span className="text-emerald-200">↔</span> Transfer window open
              </span>
            </div>

            <div className="grid grid-cols-7 border-b border-white/[0.06] bg-black/15">
              {["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"].map((day) => <div key={day} className="px-1 py-2 text-center text-[9px] font-semibold uppercase tracking-wider text-white/35">{day}</div>)}
            </div>
            <div className="grid grid-cols-7">
              {gridDays.map((day) => {
                const key = dateKey(day);
                const dayEvents = eventsByDate.get(key) || [];
                const inMonth = day.getMonth() === monthDate.getMonth();
                const isToday = key === currentDate;
                const selected = key === selectedDate;
                const transferWindowOpen = [0, 6, 7].includes(day.getMonth());
                return (
                  <button key={key} type="button" onClick={() => setSelectedDate(key)} className={`min-h-[68px] border-b border-r border-white/[0.055] p-1 text-left transition sm:min-h-[82px] ${inMonth ? "bg-transparent" : "bg-black/15 text-white/20"} ${selected ? "bg-emerald-300/[0.08] ring-1 ring-inset ring-emerald-300/35" : "hover:bg-white/[0.035]"}`}>
                    <div className="flex items-center justify-between">
                      <span className={`inline-flex h-5 min-w-5 items-center justify-center rounded-full px-1 text-[9px] ${isToday ? "bg-emerald-300 font-bold text-[#07110d]" : inMonth ? "text-white/65" : "text-white/20"}`}>{day.getDate()}</span>
                      {transferWindowOpen && <span title="Transfer window open" aria-label="Transfer window open" className="pr-0.5 text-[11px] leading-none text-emerald-200">↔</span>}
                    </div>
                    <div className="mt-1 space-y-0.5">
                      {dayEvents.slice(0, 2).map((event) => <div key={event.id} className={`truncate rounded px-1 py-0.5 text-[7px] ${event.is_career_match ? "bg-emerald-300/15 text-emerald-100" : event.type === "negotiation" ? "bg-amber-200/10 text-amber-100/75" : "bg-white/[0.06] text-white/55"}`}>{event.is_pre_season_cup ? "Pre-season cup" : event.is_career_match ? "Your match" : event.type === "fixture" ? event.is_cup ? (event.subtitle || "Cup") : event.league === "English Championship League" ? "Championship" : event.league : event.title}</div>)}
                      {dayEvents.length > 2 && <p className="px-1 text-[7px] text-white/35">+{dayEvents.length - 2} more</p>}
                    </div>
                  </button>
                );
              })}
            </div>
            {loading && <p className="px-4 py-2 text-xs text-white/35">Loading fixtures…</p>}
          </section>

          <aside className="rounded-2xl border border-white/[0.08] bg-[#101917] p-4">
            <p className="text-[9px] font-semibold uppercase tracking-[0.18em] text-emerald-200/65">Selected day</p>
            <h2 className="mt-1 text-base font-semibold">{selectedDate ? parseDate(selectedDate).toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long", year: "numeric" }) : "Choose a date"}</h2>
            <div className="mt-4 space-y-2">
              {selectedEvents.length ? selectedEvents.map((event) => (
                <div key={event.id} className="rounded-xl border border-white/[0.07] bg-black/15 p-3">
                  <p className="text-[9px] uppercase tracking-wider text-white/35">{event.is_pre_season_cup ? `${event.subtitle || "Pre-season cup"} · Pre-season` : event.is_cup ? `${event.subtitle || "Cup"} · Cup fixture` : event.subtitle}</p>
                  <p className="mt-1 text-[9px] text-white/35">{parseDate(event.date).toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" })}</p>
                  <p className="mt-1.5 text-xs font-semibold text-white/85">{event.title}</p>
                  {event.type === "fixture" && event.played && <p className="mt-1 text-[10px] text-white/45">Full time · {event.home_score}–{event.away_score}</p>}
                  {event.type === "transfer" && <p className="mt-1 text-[10px] text-emerald-200/70">Deal completed</p>}
                  {event.type === "negotiation" && <p className="mt-1 text-[10px] text-amber-100/65">Negotiation in progress</p>}
                  {event.is_career_match && !event.played && event.watch_token && (event.can_prepare ? <button type="button" onClick={() => onOpenFixture(event.watch_token)} className="mt-2 rounded-lg bg-emerald-300 px-3 py-1.5 text-[10px] font-semibold text-[#07110d]">Prepare for match →</button> : <p className="mt-2 text-[10px] text-white/30">Available on matchday</p>)}
                </div>
              )) : <p className="rounded-xl border border-dashed border-white/10 px-3 py-4 text-xs text-white/35">No scheduled fixtures or transfer activity on this date.</p>}
            </div>
            <p className="mt-4 border-t border-white/[0.07] pt-3 text-[9px] leading-4 text-white/35">Continue advances the shared career date by one day. Your club's matchday must be completed before moving past it.</p>
          </aside>
        </div>
      </div>
    </main>
  );
};

export default ManagerCalendar;
