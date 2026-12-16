import React, { useState } from "react";
import { Match, Squad, Timeline as TimelineType, PlayerMatchStats } from "../../store/match";
import Commentary from "../watch-screens/Commentary";
import Stats from "../watch-screens/Stats";
import TacticalReplay from "../watch-screens/TacticalReplay";

interface TimelineTypes {
    match?: Match;
    timeline?: Array<TimelineType | undefined>;
    squad?: Squad;
    isHome?: boolean;
    minute?: number;
}

type TeamView = "lineup" | "bench";
type MatchPanel = "commentary" | "stats";

const getTeamPlayers = (squad: Squad | undefined, view: TeamView): PlayerMatchStats[] => {
    if (!squad) return [];
    if (view === "bench") return squad.subs || [];
    return [
        ...(squad.goalkeeper || []),
        ...(squad.defence || []),
        ...(squad.midfield || []),
        ...(squad.attack || [])
    ];
};

const Team: React.FC<{
    squad?: Squad;
    club: string;
    isHome: boolean;
    minute: number;
}> = ({ squad, club, isHome, minute }) => {
    const [view, setView] = useState<TeamView>("lineup");
    const players = getTeamPlayers(squad, view);
    const accentClass = isHome ? "text-emerald-300" : "text-sky-300";

    return (
        <section className="flex min-h-0 flex-col rounded-2xl border border-white/10 bg-[#111827]/90 p-3 shadow-xl">
            <div className="mb-3 flex items-center justify-between gap-2">
                <div className="min-w-0">
                    <p className={`text-[10px] font-bold uppercase tracking-[0.2em] ${accentClass}`}>
                        {isHome ? "Home" : "Away"}
                    </p>
                    <h2 className="truncate text-sm font-bold text-white">{club}</h2>
                </div>
                <div className="flex shrink-0 rounded-lg bg-black/30 p-1 text-[10px]">
                    <button
                        className={`rounded-md px-2.5 py-1.5 transition ${view === "lineup" ? "bg-white text-slate-900" : "text-slate-300 hover:text-white"}`}
                        onClick={() => setView("lineup")}
                    >
                        Lineup
                    </button>
                    <button
                        className={`rounded-md px-2.5 py-1.5 transition ${view === "bench" ? "bg-white text-slate-900" : "text-slate-300 hover:text-white"}`}
                        onClick={() => setView("bench")}
                    >
                        Bench
                    </button>
                </div>
            </div>

            <div className="mb-2 grid grid-cols-[minmax(0,1fr)_42px_42px] gap-2 border-b border-white/10 px-1 pb-2 text-[9px] font-semibold uppercase tracking-wider text-slate-500">
                <span>Player</span>
                <span className="text-center">Pos</span>
                <span className="text-right">Rating</span>
            </div>

            <div className="min-h-0 flex-1 space-y-1 overflow-y-auto pr-1">
                {players.map((player) => {
                    const position = view === "lineup" ? player.match_position : player.position;
                    const rating = minute >= 94 ? player.form_stat : 6.0;
                    const stamina = Math.max(0, Math.min(100, player.stamina * 10));
                    return (
                        <div key={player.id} className="rounded-lg px-1.5 py-2 transition hover:bg-white/5">
                            <div className="grid grid-cols-[minmax(0,1fr)_42px_42px] items-center gap-2">
                                <span className="truncate text-[11px] font-medium text-slate-100">{player.full_name}</span>
                                <span className="text-center text-[10px] text-slate-400">{position || "—"}</span>
                                <span className={`text-right text-[11px] font-semibold ${rating >= 7 ? "text-emerald-300" : "text-slate-300"}`}>
                                    {Number(rating || 0).toFixed(1)}
                                </span>
                            </div>
                            <div className="mt-1.5 h-1 overflow-hidden rounded-full bg-white/10">
                                <div
                                    className={`h-full rounded-full ${stamina >= 60 ? "bg-emerald-400" : stamina >= 35 ? "bg-amber-400" : "bg-rose-400"}`}
                                    style={{ width: `${stamina}%` }}
                                />
                            </div>
                        </div>
                    );
                })}
                {players.length === 0 && (
                    <p className="py-8 text-center text-xs text-slate-500">
                        {view === "lineup" ? "No lineup available" : "No substitutes available"}
                    </p>
                )}
            </div>
            <div className="mt-2 flex items-center justify-between border-t border-white/10 pt-2 text-[9px] text-slate-500">
                <span>{players.length} {view === "lineup" ? "starting players" : "substitutes"}</span>
                <span>Stamina</span>
            </div>
        </section>
    );
};

const Timeline: React.FC<TimelineTypes> = ({ match, timeline, minute = 0 }) => {
    const [activePanel, setActivePanel] = useState<MatchPanel>("commentary");
    const home = match?.stats.home;
    const away = match?.stats.away;
    const progress = Math.min(100, Math.max(0, (minute / 94) * 100));

    return (
        <div className="grid min-h-0 flex-1 grid-cols-1 gap-3 xl:grid-cols-[minmax(220px,0.82fr)_minmax(420px,1.65fr)_minmax(220px,0.82fr)]">
            <Team squad={home?.squad} club={home?.name || "Home"} isHome={true} minute={minute} />

            <main className="flex min-h-0 flex-col gap-3">
                <section className="rounded-2xl border border-white/10 bg-[#111827]/90 p-3 shadow-xl">
                    <div className="mb-2 flex items-center justify-between text-[10px] font-semibold uppercase tracking-[0.16em] text-slate-400">
                        <span>Match timeline</span>
                        <span className="text-white">{minute.toFixed(0)}' <span className="text-slate-500">/ 94'</span></span>
                    </div>
                    <div className="h-1.5 overflow-hidden rounded-full bg-white/10">
                        <div className="h-full rounded-full bg-emerald-400 transition-all duration-300" style={{ width: `${progress}%` }} />
                    </div>
                    <div className="mt-1.5 flex justify-between text-[9px] text-slate-500">
                        <span>Kick-off</span><span>Half-time · 45'</span><span>Full-time · 94'</span>
                    </div>
                </section>

                <section className="min-h-0 rounded-2xl border border-white/10 bg-[#111827]/90 p-3 shadow-xl">
                    <TacticalReplay match={match} minute={minute} />
                </section>

                <section className="flex min-h-0 flex-1 flex-col overflow-hidden rounded-2xl border border-white/10 bg-[#111827]/90 shadow-xl">
                    <div className="flex items-center justify-between border-b border-white/10 px-3 py-2">
                        <div className="flex gap-1 rounded-lg bg-black/30 p-1">
                            <button
                                className={`rounded-md px-3 py-1.5 text-[10px] font-semibold transition ${activePanel === "commentary" ? "bg-white text-slate-900" : "text-slate-300 hover:text-white"}`}
                                onClick={() => setActivePanel("commentary")}
                            >
                                Commentary
                            </button>
                            {minute >= 94 && (
                                <button
                                    className={`rounded-md px-3 py-1.5 text-[10px] font-semibold transition ${activePanel === "stats" ? "bg-white text-slate-900" : "text-slate-300 hover:text-white"}`}
                                    onClick={() => setActivePanel("stats")}
                                >
                                    Stats
                                </button>
                            )}
                        </div>
                        <span className="text-[9px] uppercase tracking-wider text-slate-500">
                            {activePanel === "commentary" ? "Live events" : "Full-time report"}
                        </span>
                    </div>
                    <div className="min-h-0 flex-1 overflow-y-auto p-2">
                        {activePanel === "commentary"
                            ? <Commentary timeline={timeline} />
                            : <Stats stats={match?.stats} />}
                    </div>
                </section>
            </main>

            <Team squad={away?.squad} club={away?.name || "Away"} isHome={false} minute={minute} />
        </div>
    );
};

export default Timeline;
