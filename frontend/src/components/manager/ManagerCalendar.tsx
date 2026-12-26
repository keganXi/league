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

const ManagerCalendar: React.FC<ManagerCalendarProps> = ({ careerId, onBack, onOpenFixture }) => {
  const [calendar, setCalendar] = useState<CareerCalendarData | null>(null);
  const [displayMonth, setDisplayMonth] = useState("");
  const [selectedDate, setSelectedDate] = useState("");
  const [loading, setLoading] = useState(true);
  const [advancing, setAdvancing] = useState(false);
  const [error, setError] = useState("");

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
      const list = grouped.get(event.date) || [];
      list.push(event);
      grouped.set(event.date, list);
    }
    return grouped;
  }, [calendar?.events]);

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
    <main className="min-h-screen bg-[#080d0c] px-5 py-7 text-white sm:px-8 lg:px-10">
      <div className="mx-auto max-w-[1400px]">
        <div className="flex flex-wrap items-center justify-between gap-4 border-b border-white/[0.08] pb-6">
          <div>
            <button type="button" onClick={onBack} className="mb-3 text-xs text-white/45 transition hover:text-white">← Back to headquarters</button>
            <p className="text-[10px] font-semibold uppercase tracking-[0.2em] text-emerald-200/65">Manager workspace</p>
            <h1 className="mt-1 text-2xl font-semibold tracking-tight">Calendar</h1>
            <p className="mt-1 text-xs text-white/40">The shared football world calendar for {calendar?.club || "your club"}.</p>
          </div>
          <div className="flex items-center gap-3 rounded-xl border border-white/[0.08] bg-white/[0.025] px-4 py-3">
            <div>
              <p className="text-[9px] uppercase tracking-wider text-white/35">Today in your career</p>
              <p className="mt-1 text-sm font-semibold text-emerald-100">{currentDate ? parseDate(currentDate).toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" }) : "Loading…"}</p>
            </div>
            <button type="button" onClick={advanceDay} disabled={advancing || loading || !calendar?.can_advance} className="rounded-lg bg-emerald-300 px-4 py-2.5 text-xs font-semibold text-[#07110d] transition hover:bg-emerald-200 disabled:cursor-not-allowed disabled:opacity-40">
              {advancing ? "Advancing…" : "Continue one day →"}
            </button>
          </div>
        </div>

        {error && <div className="mt-5 rounded-xl border border-amber-300/20 bg-amber-300/[0.06] px-4 py-3 text-xs text-amber-100/85">{error}</div>}

        <div className="mt-7 grid gap-6 xl:grid-cols-[minmax(0,1fr)_330px]">
          <section className="overflow-hidden rounded-2xl border border-white/[0.08] bg-[#101917]">
            <div className="flex items-center justify-between border-b border-white/[0.07] px-5 py-4">
              <div>
                <p className="text-[10px] uppercase tracking-[0.18em] text-emerald-200/60">Season schedule</p>
                <h2 className="mt-1 text-lg font-semibold">{monthLabel}</h2>
              </div>
              <div className="flex gap-2">
                <button type="button" onClick={() => moveMonth(-1)} aria-label="Previous month" className="h-9 w-9 rounded-lg border border-white/10 text-white/65 hover:bg-white/[0.06]">‹</button>
                <button type="button" onClick={() => moveMonth(1)} aria-label="Next month" className="h-9 w-9 rounded-lg border border-white/10 text-white/65 hover:bg-white/[0.06]">›</button>
              </div>
            </div>
            <div className="grid grid-cols-7 border-b border-white/[0.06] bg-black/15">
              {["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"].map((day) => <div key={day} className="px-1 py-3 text-center text-[9px] font-semibold uppercase tracking-wider text-white/35">{day}</div>)}
            </div>
            <div className="grid grid-cols-7">
              {gridDays.map((day) => {
                const key = dateKey(day);
                const dayEvents = eventsByDate.get(key) || [];
                const inMonth = day.getMonth() === monthDate.getMonth();
                const isToday = key === currentDate;
                const selected = key === selectedDate;
                return (
                  <button key={key} type="button" onClick={() => setSelectedDate(key)} className={`min-h-[94px] border-b border-r border-white/[0.055] p-2 text-left transition sm:min-h-[112px] ${inMonth ? "bg-transparent" : "bg-black/15 text-white/20"} ${selected ? "bg-emerald-300/[0.08] ring-1 ring-inset ring-emerald-300/35" : "hover:bg-white/[0.035]"}`}>
                    <span className={`inline-flex h-6 min-w-6 items-center justify-center rounded-full px-1 text-[10px] ${isToday ? "bg-emerald-300 font-bold text-[#07110d]" : inMonth ? "text-white/65" : "text-white/20"}`}>{day.getDate()}</span>
                    <div className="mt-1 space-y-1">
                      {dayEvents.slice(0, 2).map((event) => <div key={event.id} className={`truncate rounded px-1.5 py-1 text-[8px] ${event.is_career_match ? "bg-emerald-300/15 text-emerald-100" : "bg-white/[0.06] text-white/55"}`}>{event.is_career_match ? "Your match" : event.type === "fixture" ? event.league : event.title}</div>)}
                      {dayEvents.length > 2 && <p className="px-1 text-[8px] text-white/35">+{dayEvents.length - 2} more</p>}
                    </div>
                  </button>
                );
              })}
            </div>
            {loading && <p className="px-5 py-3 text-xs text-white/35">Loading fixtures…</p>}
          </section>

          <aside className="rounded-2xl border border-white/[0.08] bg-[#101917] p-5">
            <p className="text-[10px] font-semibold uppercase tracking-[0.18em] text-emerald-200/65">Selected day</p>
            <h2 className="mt-1 text-lg font-semibold">{selectedDate ? parseDate(selectedDate).toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long" }) : "Choose a date"}</h2>
            <div className="mt-5 space-y-3">
              {selectedEvents.length ? selectedEvents.map((event) => (
                <div key={event.id} className="rounded-xl border border-white/[0.07] bg-black/15 p-3">
                  <p className="text-[9px] uppercase tracking-wider text-white/35">{event.subtitle}</p>
                  <p className="mt-2 text-xs font-semibold text-white/85">{event.title}</p>
                  {event.type === "fixture" && event.played && <p className="mt-1 text-[10px] text-white/45">Full time · {event.home_score}–{event.away_score}</p>}
                  {event.type === "transfer" && <p className="mt-1 text-[10px] text-emerald-200/70">Deal completed</p>}
                  {event.type === "negotiation" && <p className="mt-1 text-[10px] text-amber-100/65">Negotiation in progress</p>}
                  {event.is_career_match && !event.played && event.watch_token && <button type="button" onClick={() => onOpenFixture(event.watch_token)} className="mt-3 rounded-lg bg-emerald-300 px-3 py-2 text-[10px] font-semibold text-[#07110d]">Prepare for match →</button>}
                </div>
              )) : <p className="rounded-xl border border-dashed border-white/10 px-3 py-5 text-xs text-white/35">No scheduled fixtures or transfer activity on this date.</p>}
            </div>
            <p className="mt-6 border-t border-white/[0.07] pt-4 text-[10px] leading-5 text-white/35">Continue advances the shared career date by one day. Your club's matchday must be completed before moving past it.</p>
          </aside>
        </div>
      </div>
    </main>
  );
};

export default ManagerCalendar;
