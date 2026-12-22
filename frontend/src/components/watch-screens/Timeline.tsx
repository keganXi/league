import React, { useEffect, useState } from "react";

// icons
import { serverUrl } from "../../utils/utils";

// zustand
import { Match, Squad, Timeline as TimelineType, PlayerMatchStats} from "../../store/match";

// components
import Stats from "../watch-screens/Stats";
import TacticalReplay from "../watch-screens/TacticalReplay";
import TacticalSetup from "../watch-screens/TacticalSetup";
import GoalHighlights from "../watch-screens/GoalHighlights";
import PlayerStyleBadges from "../PlayerStyleBadges";



const ROLE_LABELS: Record<string, string> = {
    ball_playing_defender: "Ball-playing defender",
    no_nonsense_centre_back: "No-nonsense defender",
    deep_lying_playmaker: "Deep-lying playmaker",
    box_to_box_midfielder: "Box-to-box midfielder",
    inside_forward: "Inside forward",
    target_forward: "Target forward",
    sweeper_keeper: "Sweeper keeper",
    attacking_fullback: "Attacking fullback",
    underlapping_fullback: "Underlapping fullback",
    inverted_fullback: "Inverted fullback",
    defensive_fullback: "Defensive fullback",
};

interface TimelineTypes {
    match?: Match | undefined,
    timeline?: Array<TimelineType| undefined> | undefined
    squad?: Squad | undefined,
    isHome?: boolean,
    minute?: number
}


interface TeamTypes {
    navigation: {
        lineup: boolean,
        bench: boolean,
    },
}



interface TimelineNavTypes {
    id: number,
    title: "Stats" | "Tactics" | "Manager" | "Highlights",
    screen: JSX.Element
}



const staminaBar = (stamina: number, positionAlign: string, minute: number = 0): string => {
    let staminaStyle = `mt-1 h-[0.5px] absolute ${positionAlign}`;
    if (minute === 94 || minute === 0) {
        if(stamina >= 8.0) {
            return `${staminaStyle} w-[180px] bg-green-500`;

        } else if(stamina >= 6.0) {
            return `${staminaStyle} w-[120px] bg-green-500`;

        } else if(stamina >= 4.0) {
            return `${staminaStyle} w-[80px] bg-yellow-500`;

        } else if(stamina >= 2.0) {
            return `${staminaStyle} w-[40px] bg-orange-500`;

        }
        return `${staminaStyle} w-[20px] bg-red-500`;

    } else{
        return `w-[180px] bg-green-500 ${staminaStyle}`;
    }
};



const Bench: React.FC<TimelineTypes> = (props) => {
    const positionAlign = (props.isHome? "left-44 text-sm": "right-44 text-sm")
    const formAlign = (props.isHome? "left-[420px] text-sm": "right-[420px] text-sm")


    return(
        <div className="space-y-4">
            { 
                props.squad?.subs.map((item) => (
                <p key={item.id}>
                    <span className="inline-flex flex-wrap items-center gap-2"><span>{item.full_name}</span><PlayerStyleBadges badges={item.style_badges} /></span>
                    <span className={`absolute ${positionAlign}`}>{item.position}</span>
                    <span className={`absolute ${formAlign}`}>
                    {props.minute == 94? item.form_stat : 6.0}
                    </span>

                    <div className={staminaBar(item.stamina, positionAlign, props.minute)} />
                </p>
                ))
            }
        </div>
    );
}



type PlayerHeatPoint = { x: number; y: number };
type PlayerShotEvent = {
    player_id: string; minute: number; x: number; y: number;
    goal_x: number; goal_y: number; outcome: string; on_target: boolean;
};
type PlayerPassPath = {
    start: { x: number; y: number }; end: { x: number; y: number };
    passer_id?: string; pass_type?: string; intercepted?: boolean; completed?: boolean;
    minute: number;
};

const PlayerPerformanceCard: React.FC<{
    player: PlayerMatchStats;
    match?: Match;
    onClose: () => void;
}> = ({ player, match, onClose }) => {
    const [view, setView] = useState<"heat" | "shots" | "passes">("heat");
    const snapshots = match?.spatial_snapshots || [];
    const playerId = String(player.id);
    const heatPoints: PlayerHeatPoint[] = snapshots
        .flatMap(snapshot => (snapshot.teams || []).flatMap(team => team.players || []))
        .filter(point => String(point.id) === playerId)
        .map(point => ({ x: Math.max(0, Math.min(100, point.x)), y: Math.max(0, Math.min(100, point.y)) }));
    const shots: PlayerShotEvent[] = snapshots
        .flatMap(snapshot => (snapshot.shot_events || []).map(event => ({ ...event, minute: event.minute ?? snapshot.minute })))
        .filter(event => String(event.player_id) === playerId);
    const passes: PlayerPassPath[] = snapshots
        .filter(snapshot => snapshot.ball_path && String(snapshot.ball_path.passer_id) === playerId)
        .map(snapshot => ({ ...snapshot.ball_path!, minute: snapshot.minute }));
    const stat = (value?: number) => Number(value || 0);
    const image = player.image ? serverUrl.concat(player.image) : "";
    const tabs = [
        { id: "heat" as const, label: "Heat map" },
        { id: "shots" as const, label: "Shots" },
        { id: "passes" as const, label: "Passing" },
    ];

    return (
        <div className="fixed inset-0 z-[120] flex items-center justify-center bg-black/70 p-3 backdrop-blur-sm" onClick={onClose}>
            <section role="dialog" aria-modal="true" aria-label={player.full_name + " match performance"} className="w-full max-w-[390px] overflow-hidden rounded-2xl border border-white/10 bg-[#0b1420] text-white shadow-2xl" onClick={event => event.stopPropagation()}>
                <div className="flex items-center gap-3 border-b border-white/10 bg-gradient-to-r from-[#142b35] to-[#101c2a] p-3">
                    {image ? <img src={image} alt={player.full_name} className="h-14 w-12 shrink-0 rounded-lg bg-black/30 object-cover" /> : <div className="h-14 w-12 shrink-0 rounded-lg bg-black/30 flex items-center justify-center text-lg text-slate-500">?</div>}
                    <div className="min-w-0 flex-1">
                        <p className="truncate text-sm font-bold">{player.full_name}</p>
                        <p className="mt-0.5 text-[10px] uppercase tracking-wider text-emerald-300">{player.match_position || player.position} · Match performance</p>
                        <p className="mt-1 text-xs text-slate-400">Rating <span className="font-semibold text-white">{stat(player.form_stat).toFixed(1)}</span></p>
                    </div>
                    <button type="button" onClick={onClose} aria-label="Close player card" className="rounded-lg px-2 py-1 text-lg leading-none text-slate-400 hover:bg-white/10 hover:text-white">×</button>
                </div>
                <div className="grid grid-cols-2 gap-2 p-3">
                    <div className="rounded-xl border border-white/10 bg-white/[0.035] p-3">
                        <p className="text-[9px] font-bold uppercase tracking-[0.16em] text-slate-400">Dribbling</p>
                        <p className="mt-1 text-xl font-bold tabular-nums">{stat(player.dribbling).toFixed(1)}<span className="ml-1 text-[10px] font-medium text-slate-500">/10</span></p>
                        <p className="mt-1 text-[10px] text-slate-400">{stat(player.dribble_completion)} successful / {stat(player.dribbles_stat)} attempts</p>
                    </div>
                    <div className="rounded-xl border border-white/10 bg-white/[0.035] p-3">
                        <p className="text-[9px] font-bold uppercase tracking-[0.16em] text-slate-400">Shooting</p>
                        <p className="mt-1 text-xl font-bold tabular-nums">{stat(player.shooting).toFixed(1)}<span className="ml-1 text-[10px] font-medium text-slate-500">/10</span></p>
                        <p className="mt-1 text-[10px] text-slate-400">{stat(player.goals_stat)} goals · {stat(player.shots_on_target_stat)} on target · {stat(player.shots_stat)} shots</p>
                    </div>
                    <div className="col-span-2 flex items-center justify-between rounded-xl border border-white/10 bg-white/[0.035] px-3 py-2">
                        <span className="text-[10px] uppercase tracking-wider text-slate-400">Expected goals (xG)</span>
                        <span className="text-sm font-bold tabular-nums">{stat(player.xg_stat).toFixed(2)}</span>
                    </div>
                </div>
                <div className="px-3 pb-3">
                    <div className="mb-2 flex items-center gap-1 rounded-lg bg-black/25 p-1">
                        {tabs.map(tab => (
                            <button key={tab.id} type="button" onClick={() => setView(tab.id)} className={`flex-1 rounded-md px-2 py-2 text-[10px] font-semibold transition ${view === tab.id ? "bg-emerald-300 text-[#0b1420]" : "text-slate-400 hover:bg-white/5 hover:text-white"}`}>
                                {tab.label}
                            </button>
                        ))}
                    </div>
                    <div className="mb-2 flex items-center justify-between">
                        <p className="text-[9px] font-bold uppercase tracking-[0.16em] text-slate-400">
                            {view === "heat" ? "Position heat map" : view === "shots" ? "Shot locations" : "Pass distribution"}
                        </p>
                        <span className="text-[9px] text-slate-500">
                            {view === "heat" ? (heatPoints.length ? "Match movement" : "No tracking data") : view === "shots" ? `${shots.length} shots recorded` : `${passes.length} passes recorded`}
                        </span>
                    </div>
                    <div className="relative mx-auto aspect-[1.55/1] w-full overflow-hidden rounded-lg border border-white/15 bg-[#17352f]">
                        <div className="absolute inset-[5%] border border-white/35" />
                        <div className="absolute bottom-[5%] left-1/2 top-[5%] border-l border-white/30" />
                        <div className="absolute left-1/2 top-1/2 h-[34%] aspect-square -translate-x-1/2 -translate-y-1/2 rounded-full border border-white/30" />
                        <div className="absolute left-[5%] top-[29%] h-[42%] w-[13%] border border-l-0 border-white/30" />
                        <div className="absolute right-[5%] top-[29%] h-[42%] w-[13%] border border-r-0 border-white/30" />
                        {view === "heat" && <>
                            {heatPoints.map((point, index) => <span key={index} className="absolute h-3 w-3 -translate-x-1/2 -translate-y-1/2 rounded-full bg-emerald-300/20 blur-[3px]" style={{ left: point.x + "%", top: point.y + "%" }} />)}
                            {heatPoints.map((point, index) => <span key={"core-" + index} className="absolute h-1.5 w-1.5 -translate-x-1/2 -translate-y-1/2 rounded-full bg-emerald-200/55" style={{ left: point.x + "%", top: point.y + "%" }} />)}
                        </>}
                        {view === "shots" && <>
                            <svg className="absolute inset-0 h-full w-full" viewBox="0 0 100 100" preserveAspectRatio="none">
                                {shots.map((shot, index) => <line key={"line-" + index} x1={shot.x} y1={shot.y} x2={shot.goal_x} y2={shot.goal_y} stroke={shot.outcome === "goal" ? "#34d399" : shot.on_target ? "#60a5fa" : shot.outcome === "blocked" ? "#fbbf24" : "#fb7185"} strokeWidth="0.8" strokeOpacity="0.8" />)}
                            </svg>
                            {shots.map((shot, index) => <span key={index} title={`${shot.minute}' · ${shot.outcome}`} className={`absolute h-2.5 w-2.5 -translate-x-1/2 -translate-y-1/2 rounded-full border border-white/80 shadow ${shot.outcome === "goal" ? "bg-emerald-400" : shot.on_target ? "bg-sky-400" : shot.outcome === "blocked" ? "bg-amber-400" : "bg-rose-400"}`} style={{ left: shot.x + "%", top: shot.y + "%" }} />)}
                        </>}
                        {view === "passes" && <>
                            <svg className="absolute inset-0 h-full w-full" viewBox="0 0 100 100" preserveAspectRatio="none">
                                {passes.map((pass, index) => <line key={index} x1={pass.start.x} y1={pass.start.y} x2={pass.end.x} y2={pass.end.y} stroke={pass.intercepted || pass.completed === false ? "#fb7185" : "#60a5fa"} strokeWidth={pass.pass_type === "through" ? "1.2" : "0.8"} strokeOpacity="0.8" strokeLinecap="round" />)}
                            </svg>
                            {passes.map((pass, index) => <span key={"start-" + index} className="absolute h-1.5 w-1.5 -translate-x-1/2 -translate-y-1/2 rounded-full bg-white" style={{ left: pass.start.x + "%", top: pass.start.y + "%" }} />)}
                            {passes.map((pass, index) => <span key={"end-" + index} title={`${pass.minute}' · ${pass.pass_type || "pass"}`} className={`absolute h-2 w-2 -translate-x-1/2 -translate-y-1/2 rounded-full border border-white/80 ${pass.intercepted || pass.completed === false ? "bg-rose-400" : "bg-sky-400"}`} style={{ left: pass.end.x + "%", top: pass.end.y + "%" }} />)}
                        </>}
                    </div>
                    <div className="mt-2 flex flex-wrap items-center gap-3 text-[9px] text-slate-400">
                        {view === "shots" ? <>
                            <span className="flex items-center gap-1"><i className="h-2 w-2 rounded-full bg-emerald-400" />Goal</span>
                            <span className="flex items-center gap-1"><i className="h-2 w-2 rounded-full bg-sky-400" />Saved / on target</span>
                            <span className="flex items-center gap-1"><i className="h-2 w-2 rounded-full bg-rose-400" />Off target</span>
                            <span className="flex items-center gap-1"><i className="h-2 w-2 rounded-full bg-amber-400" />Blocked</span>
                        </> : view === "passes" ? <>
                            <span className="flex items-center gap-1"><i className="h-2 w-2 rounded-full bg-sky-400" />Completed</span>
                            <span className="flex items-center gap-1"><i className="h-2 w-2 rounded-full bg-rose-400" />Unsuccessful / intercepted</span>
                        </> : <span>Player positions throughout the match</span>}
                    </div>
                    {view !== "heat" && (view === "shots" ? shots.length === 0 : passes.length === 0) && (
                        <p className="mt-2 text-center text-[10px] text-slate-500">No {view === "shots" ? "shot" : "pass"} location data was recorded for this player.</p>
                    )}
                </div>
            </section>
        </div>
    );
};


const TeamPanel: React.FC<{ club: string; squad?: Squad; match?: Match; minute?: number; side: "home" | "away" }> = ({ club, squad, match, minute = 0, side }) => {
    const [showBench, setShowBench] = useState(false);
    const [selectedPlayer, setSelectedPlayer] = useState<PlayerMatchStats | null>(null);
    const players = [
        ...(squad?.goalkeeper || []), ...(squad?.defence || []),
        ...(squad?.midfield || []), ...(squad?.attack || []),
    ];
    const staminaColor = (value: number) => value >= 7 ? "bg-emerald-400" : value >= 4 ? "bg-amber-300" : "bg-rose-400";
    const ratingColor = (value: number) => value >= 7 ? "text-emerald-300" : value >= 6 ? "text-amber-200" : "text-rose-300";
    return (
        <section className="min-w-0 overflow-hidden rounded-xl border border-white/10 bg-[#101a1d]/90 shadow-xl backdrop-blur-xl xl:min-h-0">
            <div className="flex items-center justify-between gap-2 border-b border-white/[0.07] px-3 py-2">
                <div className="min-w-0">
                    <p className="text-[9px] font-bold uppercase tracking-[0.2em] text-white/35">{side === "home" ? "Home side" : "Away side"}</p>
                    <h3 className="mt-1 truncate text-sm font-bold text-white">{club}</h3>
                </div>
                <div className="flex shrink-0 rounded-lg border border-white/10 bg-black/20 p-1">
                    <button type="button" onClick={() => setShowBench(false)} className={"rounded-md px-3 py-1.5 text-[10px] font-semibold transition " + (!showBench ? "bg-white/10 text-white" : "text-white/40 hover:text-white")}>XI</button>
                    <button type="button" onClick={() => setShowBench(true)} className={"rounded-md px-3 py-1.5 text-[10px] font-semibold transition " + (showBench ? "bg-white/10 text-white" : "text-white/40 hover:text-white")}>Bench <span className="ml-1 text-white/35">{squad?.subs?.length || 0}</span></button>
                </div>
            </div>
            <div className="max-h-[42vh] space-y-0.5 overflow-y-auto p-1.5 xl:max-h-[calc(100%-76px)]">
                {(showBench ? (squad?.subs || []) : players).map((player, index) => {
                    const role = squad?.tactics?.player_instructions?.[String(player.id)]?.role || "none";
                    const stamina = Math.max(0, Math.min(10, Number(player.stamina || 0)));
                    const rating = Number(player.form_stat || 0);
                    return (
                        <div key={player.id} className="group flex items-center gap-2 rounded-lg px-2 py-1.5 transition hover:bg-white/[0.045]">
                            <span className="w-5 shrink-0 text-[9px] font-bold tabular-nums text-white/25">{String(index + 1).padStart(2, "0")}</span>
                            <div className="flex h-7 w-7 shrink-0 items-center justify-center overflow-hidden rounded-lg border border-white/10 bg-white/[0.05]">
                                {player.image ? <img src={serverUrl.concat(player.image)} alt="" className="h-full w-full object-cover" /> : <span className="text-[10px] font-bold text-white/40">{player.full_name.split(" ").map(part => part[0]).slice(0,2).join("")}</span>}
                            </div>
                            <div className="min-w-0 flex-1">
                                <div className="flex min-w-0 items-center gap-1.5">
                                    <span className="truncate text-[11px] font-semibold text-white/85">{player.full_name}</span>
                                    <PlayerStyleBadges badges={player.style_badges} />
                                </div>
                                <div className="mt-1 flex items-center gap-2">
                                    <span className="shrink-0 text-[9px] text-white/35">{player.match_position || player.position}</span>
                                    {role !== "none" && <span className="truncate text-[9px] text-emerald-200/60">{ROLE_LABELS[role] || role.replace(/_/g, " ")}</span>}
                                </div>
                                <div className="mt-1 h-1 overflow-hidden rounded-full bg-white/[0.08]">
                                    <div className={"h-full rounded-full " + staminaColor(stamina)} style={{ width: (stamina * 10) + "%" }} />
                                </div>
                            </div>
                            <div className="flex shrink-0 flex-col items-end gap-1">
                                <span className={"text-[11px] font-bold tabular-nums " + ratingColor(rating)}>{rating ? rating.toFixed(1) : "—"}</span>
                                {minute === 94 && <button type="button" onClick={() => setSelectedPlayer(player)} className="text-[9px] font-semibold text-emerald-200/65 opacity-70 transition hover:text-emerald-200 hover:opacity-100">Stats ↗</button>}
                            </div>
                        </div>
                    );
                })}
                {(showBench ? squad?.subs?.length : players.length) === 0 && <p className="px-3 py-6 text-center text-[10px] text-white/35">No players available.</p>}
            </div>
            <div className="flex items-center justify-between border-t border-white/[0.06] px-4 py-2 text-[9px] text-white/35">
                <span>{showBench ? "Substitutes" : "Starting XI"}</span>
                <span>Stamina</span>
            </div>
            {selectedPlayer && minute === 94 && <PlayerPerformanceCard player={selectedPlayer} match={match} onClose={() => setSelectedPlayer(null)} />}
        </section>
    );
};

const Timeline: React.FC<TimelineTypes> = (props) => {
    const [activeTab, setActiveTab] = useState<"overview" | "lineups" | "stats" | "tactics" | "manager" | "highlights">("overview");
    const [toastVisible, setToastVisible] = useState(false);
    const latestCommentary = props.timeline?.[0];
    const recentEvents = (props.timeline || []).filter((event): event is TimelineType => !!event).slice(0, 8);
    const tabs = [
        { id: "overview" as const, title: "Overview" },
        { id: "lineups" as const, title: "Lineups" },
        { id: "stats" as const, title: "Statistics" },
        { id: "tactics" as const, title: "Tactics" },
        { id: "manager" as const, title: "Manager" },
        ...(props.minute === 94 ? [{ id: "highlights" as const, title: "Highlights" }] : []),
    ];
    useEffect(() => {
        if (!latestCommentary) return;
        setToastVisible(true);
        const text = latestCommentary.commentary || "";
        const important = Boolean(latestCommentary.manager_event || /goal|red card|sent off|injur|substitution|penalty/i.test(text));
        const timeout = window.setTimeout(() => setToastVisible(false), important ? 8500 : 5200);
        return () => window.clearTimeout(timeout);
    }, [latestCommentary]);

    const eventLabel = (event: TimelineType) => event.manager_event?.title || (/GOAL!!!/i.test(event.commentary) ? "GOAL" : /yellow card/i.test(event.commentary) ? "BOOKING" : /red card|sent off/i.test(event.commentary) ? "RED CARD" : "MATCH EVENT");

    return (
        <section className="relative flex min-h-0 w-full flex-1 flex-col overflow-hidden rounded-2xl border border-white/[0.09] bg-[#0d1719]/95 shadow-[0_24px_70px_rgba(0,0,0,0.28)] backdrop-blur-xl">
            {toastVisible && latestCommentary && (
                <div role="status" aria-live="polite" className="fixed right-5 top-5 z-[100] flex w-[min(370px,calc(100vw-2rem))] items-center gap-3 overflow-hidden rounded-2xl border border-emerald-300/20 bg-[#101a1d]/95 p-3 text-left text-white shadow-2xl backdrop-blur-xl">
                    {latestCommentary.manager_event?.manager_image ? <img src={serverUrl.concat(latestCommentary.manager_event.manager_image)} alt={latestCommentary.manager_event.manager_name || "Manager"} className="h-11 w-10 shrink-0 rounded-lg object-cover" /> : latestCommentary.player?.image ? <img src={serverUrl.concat(latestCommentary.player.image)} alt="" className="h-11 w-10 shrink-0 rounded-lg object-cover" /> : <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-emerald-300/10 text-emerald-200">◉</span>}
                    <div className="min-w-0 flex-1">
                        <div className="mb-1 flex items-center gap-2 text-[9px] font-bold uppercase tracking-wider text-emerald-200"><span>{latestCommentary.min}′</span><span>{eventLabel(latestCommentary)}</span></div>
                        {latestCommentary.manager_event && <p className="truncate text-[10px] font-semibold text-white">{latestCommentary.manager_event.manager_name} · {latestCommentary.manager_event.club}</p>}
                        <p className="line-clamp-2 text-[11px] leading-relaxed text-white/75">{latestCommentary.manager_event?.description || latestCommentary.commentary}</p>
                    </div>
                    <button type="button" onClick={() => setToastVisible(false)} aria-label="Dismiss commentary notification" className="self-start rounded-lg px-1.5 text-lg leading-none text-white/35 hover:bg-white/10 hover:text-white">×</button>
                </div>
            )}

            <div className="flex shrink-0 items-center justify-between gap-3 border-b border-white/[0.07] px-4 py-3 sm:px-5">
                <div className="min-w-0">
                    <p className="text-[9px] font-bold uppercase tracking-[0.2em] text-emerald-200/55">Live match centre</p>
                    <h3 className="mt-0.5 truncate text-sm font-bold text-white">{activeTab === "overview" ? "Match overview" : tabs.find(tab => tab.id === activeTab)?.title}</h3>
                </div>
                <span className="shrink-0 rounded-full border border-white/10 bg-black/20 px-3 py-1.5 text-[10px] font-semibold tabular-nums text-white/50">{Math.floor(props.minute || 0)}′</span>
            </div>
            <nav className="flex shrink-0 gap-1 overflow-x-auto border-b border-white/[0.07] bg-black/10 px-3 py-2" aria-label="Match centre sections">
                {tabs.map(tab => (
                    <button key={tab.id} type="button" onClick={() => setActiveTab(tab.id)} aria-current={activeTab === tab.id ? "page" : undefined} className={"shrink-0 rounded-lg px-3.5 py-2 text-[10px] font-bold transition " + (activeTab === tab.id ? "bg-emerald-300 text-[#07110d] shadow-lg shadow-emerald-950/20" : "text-white/45 hover:bg-white/[0.06] hover:text-white")}>{tab.title}</button>
                ))}
            </nav>

            <div className="min-h-0 flex-1 overflow-y-auto p-3 sm:p-4">
                {activeTab === "overview" && (
                    <div className="flex min-h-full flex-col gap-3">
                        <section className="grid shrink-0 grid-cols-2 gap-px overflow-hidden rounded-xl border border-white/[0.08] bg-white/[0.08] sm:grid-cols-4">
                            {[
                                { label: "Possession", home: Math.round(((props.match?.stats.home.passes.total || 0) / Math.max(1, (props.match?.stats.home.passes.total || 0) + (props.match?.stats.away.passes.total || 0))) * 100), away: Math.round(((props.match?.stats.away.passes.total || 0) / Math.max(1, (props.match?.stats.home.passes.total || 0) + (props.match?.stats.away.passes.total || 0))) * 100), suffix: "%" },
                                { label: "Shots", home: props.match?.stats.home.shots || 0, away: props.match?.stats.away.shots || 0, suffix: "" },
                                { label: "Expected goals", home: (props.match?.stats.home.xg || 0).toFixed(2), away: (props.match?.stats.away.xg || 0).toFixed(2), suffix: "" },
                                { label: "Passes", home: props.match?.stats.home.passes.total || 0, away: props.match?.stats.away.passes.total || 0, suffix: "" },
                            ].map(metric => (
                                <div key={metric.label} className="bg-[#111e20] px-3 py-2.5 sm:px-4">
                                    <p className="mb-1.5 text-[8px] font-bold uppercase tracking-[0.16em] text-white/35">{metric.label}</p>
                                    <div className="flex items-center justify-between gap-2 text-xs font-bold tabular-nums text-white">
                                        <span>{metric.home}{metric.suffix}</span>
                                        <span className="text-[9px] font-medium text-white/25">—</span>
                                        <span>{metric.away}{metric.suffix}</span>
                                    </div>
                                    <div className="mt-2 flex h-1 overflow-hidden rounded-full bg-white/10">
                                        <span className="bg-cyan-400" style={{width: (Number(metric.home) + Number(metric.away)) > 0 ? (Number(metric.home) / (Number(metric.home) + Number(metric.away)) * 100) + "%" : "50%"}} />
                                        <span className="flex-1 bg-violet-400" />
                                    </div>
                                </div>
                            ))}
                        </section>

                        <div className="grid min-h-0 flex-1 grid-cols-1 gap-3 2xl:grid-cols-[minmax(0,1fr)_260px]">
                            <section className="min-w-0 overflow-hidden rounded-xl border border-white/[0.08] bg-[#101b1d]">
                                <div className="flex items-center justify-between border-b border-white/[0.07] px-3 py-2.5">
                                    <div><p className="text-[8px] font-bold uppercase tracking-[0.18em] text-emerald-200/55">Live tactical view</p><h4 className="mt-0.5 text-xs font-bold text-white">Match action</h4></div>
                                    <span className="rounded-md bg-emerald-300/10 px-2 py-1 text-[9px] font-bold tabular-nums text-emerald-200">{Math.floor(props.minute || 0)}′</span>
                                </div>
                                <div className="p-2 sm:p-3"><TacticalReplay match={props.match} minute={props.minute}/></div>
                            </section>
                            <section className="min-w-0 rounded-xl border border-white/[0.08] bg-[#101b1d]">
                                <div className="flex items-center justify-between border-b border-white/[0.07] px-3 py-2.5"><div><p className="text-[8px] font-bold uppercase tracking-[0.18em] text-white/35">Match feed</p><h4 className="mt-0.5 text-xs font-bold text-white">Key moments</h4></div><span className="text-[9px] text-white/30">{recentEvents.length} events</span></div>
                                <div className="max-h-[360px] space-y-0 overflow-y-auto p-2">
                                    {recentEvents.length ? recentEvents.map((event, index) => (
                                        <div key={String(event.min) + "-" + index} className="flex gap-2.5 border-b border-white/[0.055] px-2 py-3 last:border-0">
                                            <span className="w-7 shrink-0 pt-0.5 text-[10px] font-bold tabular-nums text-emerald-200/80">{event.min}′</span>
                                            <div className="min-w-0"><p className="mb-1 text-[8px] font-bold uppercase tracking-[0.14em] text-white/30">{eventLabel(event)}</p><p className="text-[10px] leading-relaxed text-white/70">{event.manager_event?.description || event.commentary}</p></div>
                                        </div>
                                    )) : <p className="px-3 py-10 text-center text-[10px] text-white/35">The match feed will update as the game unfolds.</p>}
                                </div>
                                <button type="button" onClick={() => setActiveTab("stats")} className="m-2 w-[calc(100%-1rem)] rounded-lg border border-white/10 px-3 py-2 text-[9px] font-semibold text-white/55 transition hover:bg-white/[0.04] hover:text-white">Full match statistics →</button>
                            </section>
                        </div>
                    </div>
                )}
                {activeTab === "lineups" && (
                    <div className="grid min-h-full grid-cols-1 gap-3 lg:grid-cols-2">
                        <TeamPanel club={props.match?.stats.home.name || "Home"} squad={props.match?.stats.home.squad} match={props.match} minute={props.minute} side="home"/>
                        <TeamPanel club={props.match?.stats.away.name || "Away"} squad={props.match?.stats.away.squad} match={props.match} minute={props.minute} side="away"/>
                    </div>
                )}
                {activeTab === "stats" && <div className="mx-auto w-full max-w-5xl"><Stats stats={props.match?.stats}/></div>}
                {activeTab === "tactics" && <div className="mx-auto w-full max-w-5xl"><TacticalReplay match={props.match} minute={props.minute}/></div>}
                {activeTab === "manager" && <div className="mx-auto w-full max-w-5xl"><TacticalSetup match={props.match}/></div>}
                {activeTab === "highlights" && <div className="mx-auto w-full max-w-5xl"><GoalHighlights match={props.match} highlights={(props.match?.timeline || []).filter(item => item.goal_highlight).map(item => item.goal_highlight!)}/></div>}
            </div>
        </section>
    );
};

export default Timeline;