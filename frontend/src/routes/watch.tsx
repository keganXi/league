import React, { useEffect, useRef, useState } from "react";
import { useParams } from "react-router-dom";

// zustand
import useStore from "../store/store";
import { Fixture } from "../store/fixture";
import { GoalHighlight, Match as MatchType, Timeline as TimelineType } from "../store/match";

// components
import StadiumBackground from "../components/StadiumBackground";

// screens
import Timeline from "../components/watch-screens/Timeline";
import MatchReport from "../components/watch-screens/MatchReport";
import { GoalHighlightModal } from "../components/watch-screens/GoalHighlights";

// api
import { fetchFixture, fetchGameweekResults, fetchProcessCpuUsage, manageLiveMatch, playMatch, preMatch } from "../api/clubs";
import { potmAward } from "../api/player";

// utils
import { baseScreenStyle, mediaUrl, matchAudio } from "../utils/utils";

// storage
import { setWatchToken, getWatchToken } from "../storage/utils";
import { Link } from "react-router-dom";



class BritishCommentator {
    speak(commentary: string): void {
        const synth = window.speechSynthesis;
        const voice = new SpeechSynthesisUtterance(commentary);

        // Set the voice
        voice.lang = 'en-GB'; // British English

        // Optionally, you can specify the voiceURI to ensure it's a British voice
        // voice.voiceURI = 'Microsoft David Desktop - English (United Kingdom)';

        synth.speak(voice);
    }
}



type scoreboardType = {
    homeScore: number | 0,
    awayScore: number | 0
}


const Scoreboard: React.FC<{club : Fixture | undefined, scoreboard: scoreboardType}> = ({ club, scoreboard }) => {
    const logoDim: string = "h-[115px] w-[125px]"; // original watch screen logo dimensions.
    const scoreboardDim: string = "w-full flex space-x-8";
    const teamNameDim: string = "pt-8 w-full";

    return(
        <div className="flex space-x-8 text-[30px] font-semibold">
            <div className={`${scoreboardDim} text-right`}>
                <div className={teamNameDim}>
                    <h1>{ club?.home || ""}</h1>
                </div>

                <div>
                    <img src={mediaUrl.concat(club?.home_image || "")} className={logoDim} />
                </div>
            </div>

            <div className="flex space-x-6 pt-3 text-[55px]">
                <h1>{scoreboard.homeScore}</h1>
                <h1>-</h1>
                <h1>{scoreboard.awayScore}</h1>
            </div>

            <div className={`${scoreboardDim} text-left`}>
                <div>
                    <img src={mediaUrl.concat(club?.away_image || "")} className={logoDim} />
                </div>

                <div className={teamNameDim}>
                    <h1>{ club?.away || ""}</h1>
                </div>
            </div>
        </div>
    );
}



const MatchStatisticsDropdown: React.FC<{ match: MatchType | undefined }> = ({ match }) => {
    const [isOpen, setIsOpen] = useState(false);
    if (!match) return null;

    const home = match.stats.home;
    const away = match.stats.away;
    const playerRows = (team: typeof home) => {
        const seen = new Set<number>();
        return [
            ...team.squad.goalkeeper,
            ...team.squad.defence,
            ...team.squad.midfield,
            ...team.squad.attack,
            ...team.squad.subs,
        ].filter((player) => {
            if (seen.has(player.id)) return false;
            seen.add(player.id);
            return true;
        });
    };
    const total = (team: typeof home, field: string) => playerRows(team).reduce(
        (sum, player) => sum + Number((player as any)[field] || 0),
        0,
    );
    const passTotal = Number(home.passes?.total || 0) + Number(away.passes?.total || 0);
    const homePossession = passTotal ? Math.round(Number(home.passes?.total || 0) / passTotal * 100) : 50;
    const accuracy = (totalAttempts: number, completed: number) => totalAttempts
        ? `${Math.round(completed / totalAttempts * 100)}%`
        : "0%";
    const statRows = [
        { label: "Possession", home: `${homePossession}%`, away: `${100 - homePossession}%` },
        { label: "Expected goals", home: Number(home.xg || 0).toFixed(2), away: Number(away.xg || 0).toFixed(2) },
        { label: "Expected assists", home: Number(home.xa || 0).toFixed(2), away: Number(away.xa || 0).toFixed(2) },
        { label: "Assists", home: home.assists?.length || 0, away: away.assists?.length || 0 },
        { label: "Shots", home: Number(home.shots || 0), away: Number(away.shots || 0) },
        { label: "Shots on target", home: total(home, "shots_on_target_stat"), away: total(away, "shots_on_target_stat") },
        { label: "Passes", home: Number(home.passes?.total || 0), away: Number(away.passes?.total || 0) },
        { label: "Pass accuracy", home: accuracy(Number(home.passes?.total || 0), Number(home.passes?.completion || 0)), away: accuracy(Number(away.passes?.total || 0), Number(away.passes?.completion || 0)) },
        { label: "Crosses", home: Number(home.crosses?.total || 0), away: Number(away.crosses?.total || 0) },
        { label: "Cross accuracy", home: accuracy(Number(home.crosses?.total || 0), Number(home.crosses?.completion || 0)), away: accuracy(Number(away.crosses?.total || 0), Number(away.crosses?.completion || 0)) },
        { label: "Chances created", home: Number(home.chance_creation?.total || 0), away: Number(away.chance_creation?.total || 0) },
        { label: "Corners", home: Number(home.corners || 0), away: Number(away.corners || 0) },
        { label: "Corners against", home: Number(home.corners_against || 0), away: Number(away.corners_against || 0) },
        { label: "Saves", home: total(home, "saves_stat"), away: total(away, "saves_stat") },
        { label: "Tackles", home: total(home, "tackles_stat"), away: total(away, "tackles_stat") },
        { label: "Interceptions", home: total(home, "interceptions_stat"), away: total(away, "interceptions_stat") },
        { label: "Progressive passes", home: total(home, "progressive_passes_stat"), away: total(away, "progressive_passes_stat") },
        { label: "Progressive carries", home: total(home, "progressive_carries_stat"), away: total(away, "progressive_carries_stat") },
        { label: "Successful dribbles", home: total(home, "dribble_completion"), away: total(away, "dribble_completion") },
    ];

    return (
        <section className="mx-auto w-full max-w-3xl overflow-hidden rounded-xl border border-white/10 bg-[#101917]/95 text-white">
            <button
                type="button"
                onClick={() => setIsOpen(current => !current)}
                aria-expanded={isOpen}
                className="flex w-full items-center justify-between gap-3 px-4 py-3 text-left transition hover:bg-white/[0.04]"
            >
                <span>
                    <span className="block text-xs font-semibold">Match statistics</span>
                    <span className="mt-1 block text-[10px] text-white/40">Team performance · xG, shooting, passing and more</span>
                </span>
                <span className="rounded-full border border-white/15 px-3 py-1 text-[10px] text-white/65">{isOpen ? "Hide −" : "Show +"}</span>
            </button>
            {isOpen && (
                <div className="border-t border-white/10 px-4 py-3">
                    <div className="grid grid-cols-[minmax(0,1fr)_72px_72px] gap-x-3 text-xs">
                        <div className="pb-2 text-[10px] font-semibold uppercase tracking-wider text-white/35">Statistic</div>
                        <div className="pb-2 text-right text-[10px] font-semibold text-white/65">{home.name}</div>
                        <div className="pb-2 text-right text-[10px] font-semibold text-white/65">{away.name}</div>
                        {statRows.map((row) => (
                            <React.Fragment key={row.label}>
                                <div className="border-t border-white/[0.06] py-2 text-white/55">{row.label}</div>
                                <div className="border-t border-white/[0.06] py-2 text-right font-semibold tabular-nums text-white/90">{row.home}</div>
                                <div className="border-t border-white/[0.06] py-2 text-right font-semibold tabular-nums text-white/90">{row.away}</div>
                            </React.Fragment>
                        ))}
                    </div>
                </div>
            )}
        </section>
    );
};


const ManagerMatchPreview: React.FC<{
    match: MatchType;
    isLive?: boolean;
    isPaused?: boolean;
    onAction?: (action: Record<string, unknown>) => Promise<void>;
    isActionLoading?: boolean;
    minute: number;
    actionNotice?: string;
    actionError?: string;
}> = ({ match, isLive = false, isPaused = false, onAction, isActionLoading = false, minute, actionNotice = "", actionError = "" }) => {
    const [activeTab, setActiveTab] = useState<"tactics" | "manager" | "starting-xi">("starting-xi");
    const [isOpen, setIsOpen] = useState<boolean>(false);
    const [formation, setFormation] = useState("433");
    const [mentality, setMentality] = useState("balanced");
    const [buildUp, setBuildUp] = useState("mixed");
    const [tempo, setTempo] = useState("standard");
    const [attackingWidth, setAttackingWidth] = useState("balanced");
    const [chanceCreation, setChanceCreation] = useState("mixed");
    const [passingDirectness, setPassingDirectness] = useState("mixed");
    const [wideSupport, setWideSupport] = useState("balanced");
    const [pressing, setPressing] = useState("standard");
    const [defensiveLine, setDefensiveLine] = useState("standard");
    const [defensiveWidth, setDefensiveWidth] = useState("balanced");
    const [pressingTrigger, setPressingTrigger] = useState("standard");
    const [marking, setMarking] = useState("zonal");
    const [defensiveCompactness, setDefensiveCompactness] = useState("standard");
    const [offsideTrap, setOffsideTrap] = useState(false);
    const [defensiveBlock, setDefensiveBlock] = useState("mid");
    const [afterLost, setAfterLost] = useState("regroup");
    const [afterWon, setAfterWon] = useState("hold_shape");
    const [goalkeeperDistribution, setGoalkeeperDistribution] = useState("mixed");
    const [playerOffId, setPlayerOffId] = useState("");
    const [playerOnId, setPlayerOnId] = useState("");
    const [selectedMatchPlayerId, setSelectedMatchPlayerId] = useState<number | null>(null);
    let clubName = "";
    try {
        const session = JSON.parse(localStorage.getItem("TOUCHLINE_MANAGER_SESSION") || "{}");
        clubName = session?.career?.club_name || "";
    } catch {
        clubName = "";
    }
    const team = match.stats.home.name === clubName ? match.stats.home
        : match.stats.away.name === clubName ? match.stats.away : null;
    const starters = team ? [
        ...team.squad.goalkeeper, ...team.squad.defence,
        ...team.squad.midfield, ...team.squad.attack,
    ] : [];
    const tactics = team?.squad.tactics;
    const manager = (team?.squad as any)?.manager || {};
    const firstStarter = starters[0];
    const selectedMatchPlayer = !team || selectedMatchPlayerId === null ? null : [...starters, ...team.squad.subs].find(player => player.id === selectedMatchPlayerId) || null;
    const liveAttributeFields = ["gk", "passing", "vision", "positioning", "dribbling", "shooting", "finishing", "interceptions", "tackling", "speed", "crossing", "physicality", "stamina"];
    const liveForm = (player: typeof starters[number]) => player.form?.length ? player.form.slice(0, 5).reduce((sum, item) => sum + Number(item.form || 0), 0) / Math.min(player.form.length, 5) : 6.5;
    const liveFormTone = (rating: number) => rating >= 7 ? "text-emerald-300 bg-emerald-300/10 border-emerald-300/20" : rating >= 6 ? "text-amber-200 bg-amber-300/10 border-amber-300/20" : "text-rose-300 bg-rose-300/10 border-rose-300/20";
    const staminaTone = (value: number) => value >= 7 ? "bg-emerald-400" : value >= 4 ? "bg-amber-300" : "bg-rose-400";
    const positionOptions = ["LB","LCB","CB","RCB","RB","LWB","RWB","CDM","LCDM","RCDM","LCM","CM","RCM","CAM","LAM","RAM","LM","RM","LW","RW","LS","RS","ST"];
    const canManage = isLive && isPaused && !!onAction;

    useEffect(() => {
        if (!team) return;
        setFormation(String(manager.formation || "433").replace(/-/g, ""));
        setMentality(tactics?.identity || "balanced");
        setBuildUp(tactics?.in_possession?.build_up || "mixed");
        setTempo(tactics?.in_possession?.tempo || "standard");
        setAttackingWidth(tactics?.in_possession?.attacking_width || "balanced");
        setChanceCreation(tactics?.in_possession?.chance_creation || "mixed");
        setPassingDirectness(tactics?.in_possession?.passing_directness || "mixed");
        setWideSupport(tactics?.in_possession?.wide_support || "balanced");
        setPressing(tactics?.out_of_possession?.pressing_intensity || "standard");
        setDefensiveLine(tactics?.out_of_possession?.defensive_line || "standard");
        setDefensiveWidth(tactics?.out_of_possession?.defensive_width || "balanced");
        setPressingTrigger(tactics?.out_of_possession?.pressing_trigger || "standard");
        setMarking(tactics?.out_of_possession?.marking || "zonal");
        setDefensiveCompactness(tactics?.out_of_possession?.defensive_compactness || "standard");
        setOffsideTrap(!!tactics?.out_of_possession?.offside_trap);
        setDefensiveBlock(tactics?.out_of_possession?.block || "mid");
        setAfterLost(tactics?.transitions?.after_possession_lost || "regroup");
        setAfterWon(tactics?.transitions?.after_possession_won || "hold_shape");
        setGoalkeeperDistribution(tactics?.transitions?.goalkeeper_distribution || "mixed");
        setPlayerOffId(firstStarter ? String(firstStarter.id) : "");
        setPlayerOnId(team.squad.subs.length ? String(team.squad.subs[0].id) : "");
    }, [match, team, manager.formation, tactics, firstStarter]);

    if (!team) return null;

    const submitTactics = async () => {
        await onAction?.({
            action: "tactics",
            tactics: {
                identity: mentality,
                in_possession: {
                    build_up: buildUp,
                    tempo,
                    attacking_width: attackingWidth,
                    chance_creation: chanceCreation,
                    passing_directness: passingDirectness,
                    wide_support: wideSupport,
                },
                out_of_possession: {
                    pressing_intensity: pressing,
                    defensive_line: defensiveLine,
                    defensive_width: defensiveWidth,
                    pressing_trigger: pressingTrigger,
                    marking,
                    defensive_compactness: defensiveCompactness,
                    offside_trap: offsideTrap,
                    block: defensiveBlock,
                },
                transitions: {
                    after_possession_lost: afterLost,
                    after_possession_won: afterWon,
                    goalkeeper_distribution: goalkeeperDistribution,
                },
            },
        });
    };

    return (
        <>
            <div className="flex flex-wrap items-center justify-center gap-2">
                <button type="button" onClick={() => setIsOpen(true)} className="rounded-full border border-emerald-300/25 bg-emerald-300/[0.07] px-4 py-2 text-xs font-semibold text-emerald-100 transition hover:border-emerald-200/50 hover:bg-emerald-300/[0.13]">
                    {canManage ? "Manage team" : "Matchday details"} <span className="ml-1 text-emerald-200/60">· {starters.length}/11</span>
                </button>
                {isLive && !isPaused && <span className="text-[11px] text-white/45">Pause the match to make changes</span>}
            </div>
            {isOpen && (
                <div className="fixed inset-0 z-[100] flex items-center justify-center bg-black/70 p-3 backdrop-blur-sm sm:p-4" onMouseDown={(event) => { if (event.target === event.currentTarget) setIsOpen(false); }}>
                    <section role="dialog" aria-modal="true" aria-label="Live match management" className="flex max-h-[min(84vh,780px)] w-full max-w-2xl flex-col overflow-hidden rounded-2xl border border-emerald-300/20 bg-[#0c1713] text-white shadow-2xl">
                        <div className="flex items-center justify-between gap-3 border-b border-white/10 px-4 py-3 sm:px-5">
                            <div>
                                <p className="text-[10px] font-semibold uppercase tracking-[0.18em] text-emerald-200/65">{canManage ? "Live match management" : "Matchday details"}</p>
                                <h2 className="mt-1 text-base font-semibold">{clubName}</h2>
                            </div>
                            <button type="button" aria-label="Close matchday details" onClick={() => setIsOpen(false)} className="rounded-lg px-3 py-1.5 text-lg text-white/55 transition hover:bg-white/10 hover:text-white">×</button>
                        </div>
                        <div className="overflow-y-auto p-4 sm:p-5">
                            <div className="mb-4 flex items-center gap-1 rounded-lg bg-black/25 p-1" role="tablist" aria-label="Matchday information">
                                <button type="button" role="tab" aria-selected={activeTab === "tactics"} onClick={() => setActiveTab("tactics")} className={"flex-1 rounded-md px-3 py-2 text-xs font-medium transition " + (activeTab === "tactics" ? "bg-emerald-300/15 text-emerald-100" : "text-white/45 hover:text-white/75")}>Tactics</button>
                                <button type="button" role="tab" aria-selected={activeTab === "manager"} onClick={() => setActiveTab("manager")} className={"flex-1 rounded-md px-3 py-2 text-xs font-medium transition " + (activeTab === "manager" ? "bg-emerald-300/15 text-emerald-100" : "text-white/45 hover:text-white/75")}>Manager</button>
                                <button type="button" role="tab" aria-selected={activeTab === "starting-xi"} onClick={() => setActiveTab("starting-xi")} className={"flex-1 rounded-md px-3 py-2 text-xs font-medium transition " + (activeTab === "starting-xi" ? "bg-emerald-300/15 text-emerald-100" : "text-white/45 hover:text-white/75")}>Squad</button>
                            </div>

                            {activeTab === "tactics" ? (
                                <div className="space-y-4">
                                    <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                                        <label className="block text-xs text-white/55">Formation
                                            <select value={formation} onChange={event => setFormation(event.target.value)} disabled={!canManage || isActionLoading} className="mt-1.5 w-full rounded-lg border border-white/10 bg-[#17241e] px-3 py-2.5 text-sm text-white outline-none focus:border-emerald-300/60">
                                                <option value="433">4-3-3</option><option value="4231">4-2-3-1</option><option value="442">4-4-2</option><option value="352">3-5-2</option><option value="343">3-4-3</option><option value="4222">4-2-2-2 (double CAM)</option><option value="41212">4-1-2-1-2 (diamond)</option><option value="3241">3-2-4-1</option>
                                            </select>
                                        </label>
                                        <label className="block text-xs text-white/55">Mentality
                                            <select value={mentality} onChange={event => setMentality(event.target.value)} disabled={!canManage || isActionLoading} className="mt-1.5 w-full rounded-lg border border-white/10 bg-[#17241e] px-3 py-2.5 text-sm text-white outline-none focus:border-emerald-300/60">
                                                <option value="balanced">Balanced</option><option value="gegenpress">Gegenpress</option><option value="possession">Possession</option><option value="counter_attack">Counter attack</option><option value="explosive_counter">Explosive counter</option><option value="park_the_bus">Park the bus</option><option value="positional_play">Positional play</option><option value="direct_play">Direct play</option>
                                            </select>
                                        </label>
                                        <label className="block text-xs text-white/55">Build-up
                                            <select value={buildUp} onChange={event => setBuildUp(event.target.value)} disabled={!canManage || isActionLoading} className="mt-1.5 w-full rounded-lg border border-white/10 bg-[#17241e] px-3 py-2.5 text-sm text-white outline-none focus:border-emerald-300/60">
                                                <option value="play_out">Play out from the back</option><option value="mixed">Mixed</option><option value="long_kick">Long / direct</option>
                                            </select>
                                        </label>
                                        <label className="block text-xs text-white/55">Tempo
                                            <select value={tempo} onChange={event => setTempo(event.target.value)} disabled={!canManage || isActionLoading} className="mt-1.5 w-full rounded-lg border border-white/10 bg-[#17241e] px-3 py-2.5 text-sm text-white outline-none focus:border-emerald-300/60">
                                                <option value="slow">Slow</option><option value="standard">Standard</option><option value="fast">Fast</option>
                                            </select>
                                        </label>
                                        <label className="block text-xs text-white/55">Attacking width
                                            <select value={attackingWidth} onChange={event => setAttackingWidth(event.target.value)} disabled={!canManage || isActionLoading} className="mt-1.5 w-full rounded-lg border border-white/10 bg-[#17241e] px-3 py-2.5 text-sm text-white outline-none focus:border-emerald-300/60">
                                                <option value="narrow">Narrow</option><option value="balanced">Balanced</option><option value="wide">Wide</option>
                                            </select>
                                        </label>
                                        <label className="block text-xs text-white/55">Chance creation
                                            <select value={chanceCreation} onChange={event => setChanceCreation(event.target.value)} disabled={!canManage || isActionLoading} className="mt-1.5 w-full rounded-lg border border-white/10 bg-[#17241e] px-3 py-2.5 text-sm text-white outline-none focus:border-emerald-300/60">
                                                <option value="work_ball_into_box">Work ball into box</option><option value="mixed">Mixed</option><option value="early_crosses">Early crosses</option><option value="shoot_on_sight">Shoot on sight</option>
                                            </select>
                                        </label>
                                        <label className="block text-xs text-white/55">Passing directness
                                            <select value={passingDirectness} onChange={event => setPassingDirectness(event.target.value)} disabled={!canManage || isActionLoading} className="mt-1.5 w-full rounded-lg border border-white/10 bg-[#17241e] px-3 py-2.5 text-sm text-white"><option value="short">Short</option><option value="mixed">Mixed</option><option value="direct">Direct</option></select>
                                        </label>
                                        <label className="block text-xs text-white/55">Wide support
                                            <select value={wideSupport} onChange={event => setWideSupport(event.target.value)} disabled={!canManage || isActionLoading} className="mt-1.5 w-full rounded-lg border border-white/10 bg-[#17241e] px-3 py-2.5 text-sm text-white"><option value="overlap">Overlap</option><option value="underlap">Underlap</option><option value="balanced">Balanced</option><option value="none">None</option></select>
                                        </label>
                                        <label className="block text-xs text-white/55">Defensive width
                                            <select value={defensiveWidth} onChange={event => setDefensiveWidth(event.target.value)} disabled={!canManage || isActionLoading} className="mt-1.5 w-full rounded-lg border border-white/10 bg-[#17241e] px-3 py-2.5 text-sm text-white"><option value="narrow">Narrow</option><option value="balanced">Balanced</option><option value="wide">Wide</option></select>
                                        </label>
                                        <label className="block text-xs text-white/55">Pressing trigger
                                            <select value={pressingTrigger} onChange={event => setPressingTrigger(event.target.value)} disabled={!canManage || isActionLoading} className="mt-1.5 w-full rounded-lg border border-white/10 bg-[#17241e] px-3 py-2.5 text-sm text-white"><option value="standard">Standard</option><option value="back_pass">Back pass</option><option value="poor_touch">Poor touch</option><option value="wide_area">Wide area</option><option value="goalkeeper">Goalkeeper</option></select>
                                        </label>
                                        <label className="block text-xs text-white/55">Marking
                                            <select value={marking} onChange={event => setMarking(event.target.value)} disabled={!canManage || isActionLoading} className="mt-1.5 w-full rounded-lg border border-white/10 bg-[#17241e] px-3 py-2.5 text-sm text-white"><option value="zonal">Zonal</option><option value="man_to_man">Man-to-man</option></select>
                                        </label>
                                        <label className="block text-xs text-white/55">Defensive compactness
                                            <select value={defensiveCompactness} onChange={event => setDefensiveCompactness(event.target.value)} disabled={!canManage || isActionLoading} className="mt-1.5 w-full rounded-lg border border-white/10 bg-[#17241e] px-3 py-2.5 text-sm text-white"><option value="narrow">Narrow</option><option value="standard">Standard</option><option value="wide">Wide</option></select>
                                        </label>
                                        <label className="block text-xs text-white/55">Defensive block
                                            <select value={defensiveBlock} onChange={event => setDefensiveBlock(event.target.value)} disabled={!canManage || isActionLoading} className="mt-1.5 w-full rounded-lg border border-white/10 bg-[#17241e] px-3 py-2.5 text-sm text-white"><option value="low">Low</option><option value="mid">Mid</option><option value="high">High</option></select>
                                        </label>
                                        <label className="flex items-center gap-2 rounded-lg border border-white/10 px-3 py-2.5 text-xs text-white/70"><input type="checkbox" checked={offsideTrap} disabled={!canManage || isActionLoading} onChange={event => setOffsideTrap(event.target.checked)} /> Offside trap</label>
                                        <label className="block text-xs text-white/55">After losing possession
                                            <select value={afterLost} onChange={event => setAfterLost(event.target.value)} disabled={!canManage || isActionLoading} className="mt-1.5 w-full rounded-lg border border-white/10 bg-[#17241e] px-3 py-2.5 text-sm text-white outline-none focus:border-emerald-300/60">
                                                <option value="regroup">Regroup</option><option value="counter_press">Counter-press</option>
                                            </select>
                                        </label>
                                        <label className="block text-xs text-white/55">After winning possession
                                            <select value={afterWon} onChange={event => setAfterWon(event.target.value)} disabled={!canManage || isActionLoading} className="mt-1.5 w-full rounded-lg border border-white/10 bg-[#17241e] px-3 py-2.5 text-sm text-white outline-none focus:border-emerald-300/60">
                                                <option value="hold_shape">Hold shape</option><option value="counter">Counter</option><option value="explosive_counter">Explosive counter</option>
                                            </select>
                                        </label>
                                        <label className="block text-xs text-white/55">Goalkeeper distribution
                                            <select value={goalkeeperDistribution} onChange={event => setGoalkeeperDistribution(event.target.value)} disabled={!canManage || isActionLoading} className="mt-1.5 w-full rounded-lg border border-white/10 bg-[#17241e] px-3 py-2.5 text-sm text-white outline-none focus:border-emerald-300/60">
                                                <option value="short">Short</option><option value="mixed">Mixed</option><option value="long">Long</option>
                                            </select>
                                        </label>
                                        <label className="block text-xs text-white/55">Pressing intensity
                                            <select value={pressing} onChange={event => setPressing(event.target.value)} disabled={!canManage || isActionLoading} className="mt-1.5 w-full rounded-lg border border-white/10 bg-[#17241e] px-3 py-2.5 text-sm text-white outline-none focus:border-emerald-300/60">
                                                <option value="low">Low</option><option value="standard">Standard</option><option value="high">High</option><option value="maximum">Maximum</option>
                                            </select>
                                        </label>
                                        <label className="block text-xs text-white/55 sm:col-span-2">Defensive line
                                            <select value={defensiveLine} onChange={event => setDefensiveLine(event.target.value)} disabled={!canManage || isActionLoading} className="mt-1.5 w-full rounded-lg border border-white/10 bg-[#17241e] px-3 py-2.5 text-sm text-white outline-none focus:border-emerald-300/60">
                                                <option value="deep">Deep</option><option value="standard">Standard</option><option value="high">High</option>
                                            </select>
                                        </label>
                                    </div>
                                    {canManage && (
                                        <div className="flex flex-wrap gap-2">
                                            <button type="button" disabled={isActionLoading} onClick={() => onAction?.({ action: "formation", formation })} className="rounded-lg border border-white/15 px-3 py-2 text-xs font-semibold text-white/80 transition hover:bg-white/10 disabled:opacity-50">Apply formation</button>
                                            <button type="button" disabled={isActionLoading} onClick={submitTactics} className="rounded-lg bg-emerald-300 px-3 py-2 text-xs font-semibold text-[#07110d] transition hover:bg-emerald-200 disabled:opacity-50">Apply tactics</button>
                                        </div>
                                    )}
                                    {!canManage && <p className="text-[11px] text-white/40">Pause the live match to edit tactical instructions.</p>}
                                </div>
                            ) : activeTab === "manager" ? (
                                <div className="grid grid-cols-2 gap-2">
                                    {[[ "Manager", manager.full_name || "Manager" ], [ "Formation", manager.formation || "—" ], [ "Mentality", tactics?.identity || "balanced" ], [ "Build-up", tactics?.in_possession?.build_up || "mixed" ], [ "Defensive line", tactics?.out_of_possession?.defensive_line || "standard" ], [ "Pressing", tactics?.out_of_possession?.pressing_intensity || "standard" ]].map(([label, value]) => <div key={label} className="rounded-lg border border-white/[0.07] bg-white/[0.03] p-3"><p className="text-[10px] text-white/40">{label}</p><p className="mt-1 text-sm font-medium capitalize text-white/85">{value}</p></div>)}
                                </div>
                            ) : (
                                <div className="space-y-4">
                                    {canManage && (
                                        <div className="rounded-xl border border-emerald-300/15 bg-emerald-300/[0.04] p-3">
                                            <div className="mb-2 flex items-center justify-between gap-2"><p className="text-xs font-semibold text-emerald-100">Make a substitution</p><span className="text-[10px] text-white/45">{team.squad.sub_changes.length}/5 used</span></div>
                                            <div className="grid grid-cols-1 gap-2 sm:grid-cols-2">
                                                <label className="text-[11px] text-white/50">Take off
                                                    <select value={playerOffId} onChange={event => setPlayerOffId(event.target.value)} disabled={isActionLoading} className="mt-1 w-full rounded-lg border border-white/10 bg-[#17241e] px-2.5 py-2 text-xs text-white">
                                                        {starters.map(player => <option key={player.id} value={String(player.id)}>{player.full_name}</option>)}
                                                    </select>
                                                </label>
                                                <label className="text-[11px] text-white/50">Bring on
                                                    <select value={playerOnId} onChange={event => setPlayerOnId(event.target.value)} disabled={isActionLoading} className="mt-1 w-full rounded-lg border border-white/10 bg-[#17241e] px-2.5 py-2 text-xs text-white">
                                                        {team.squad.subs.map(player => <option key={player.id} value={String(player.id)}>{player.full_name}</option>)}
                                                    </select>
                                                </label>
                                            </div>
                                            <button type="button" disabled={isActionLoading || !playerOffId || !playerOnId || team.squad.sub_changes.length >= 5} onClick={() => onAction?.({ action: "substitution", player_off_id: playerOffId, player_on_id: playerOnId })} className="mt-3 rounded-lg bg-emerald-300 px-3 py-2 text-xs font-semibold text-[#07110d] disabled:opacity-50">Confirm substitution</button>
                                        </div>
                                    )}
                                    <div>
                                        <p className="mb-2 text-xs font-semibold text-white/65">Players on the pitch</p>
                                        <div className="space-y-1.5">
                                            {starters.map(player => (
                                                <div key={player.id} className="flex min-w-0 flex-wrap items-center justify-between gap-2 rounded-lg border border-white/[0.06] bg-white/[0.025] px-2.5 py-2">
                                                    <div className="min-w-0 flex-1"><button type="button" onClick={() => setSelectedMatchPlayerId(player.id)} className="text-left"><span className="mr-2 text-[10px] font-semibold text-emerald-200/70">{player.match_position}</span><span className="text-xs text-white/85">{player.full_name}</span></button><div className="mt-1.5 flex max-w-[190px] items-center gap-2"><div className="h-1.5 flex-1 overflow-hidden rounded-full bg-white/10"><div className={"h-full rounded-full " + staminaTone(player.stamina)} style={{ width: Math.max(0, Math.min(10, player.stamina)) * 10 + "%" }} /></div><span className="text-[9px] tabular-nums text-white/45">{Number(player.stamina).toFixed(1)}/10</span></div></div>
                                                    {canManage && (
                                                        <div className="flex flex-wrap items-center gap-1.5">
                                                        {player.match_position !== "GK" && <select aria-label={"Position for " + player.full_name} value={player.match_position} onChange={event => onAction?.({ action: "player_position", player_id: String(player.id), position: event.target.value })} disabled={isActionLoading} className="max-w-24 rounded-md border border-white/10 bg-[#17241e] px-2 py-1.5 text-[10px] text-white"><option value={player.match_position}>{player.match_position}</option>{positionOptions.filter(position => position !== player.match_position).map(position => <option key={position} value={position}>{position}</option>)}</select>}
                                                        <select aria-label={"Role for " + player.full_name} value={tactics?.player_instructions?.[String(player.id)]?.role || "none"} onChange={event => onAction?.({ action: "player_role", player_id: String(player.id), instruction: { role: event.target.value } })} disabled={isActionLoading} className="max-w-44 rounded-md border border-white/10 bg-[#17241e] px-2 py-1.5 text-[10px] text-white">
                                                            <option value="none">Standard role</option><option value="ball_playing_defender">Ball-playing defender</option><option value="no_nonsense_centre_back">No-nonsense defender</option><option value="deep_lying_playmaker">Deep-lying playmaker</option><option value="box_to_box_midfielder">Box-to-box midfielder</option><option value="inside_forward">Inside forward</option><option value="target_forward">Target forward</option><option value="sweeper_keeper">Sweeper keeper</option><option value="attacking_fullback">Attacking fullback</option><option value="underlapping_fullback">Underlapping fullback</option><option value="inverted_fullback">Inverted fullback</option><option value="defensive_fullback">Defensive fullback</option>
                                                        </select>
                                                        <select aria-label={"Pressing instruction for " + player.full_name} value={tactics?.player_instructions?.[String(player.id)]?.pressing || "standard"} onChange={event => onAction?.({ action: "player_role", player_id: String(player.id), instruction: { pressing: event.target.value } })} disabled={isActionLoading} className="max-w-32 rounded-md border border-white/10 bg-[#17241e] px-2 py-1.5 text-[10px] text-white"><option value="standard">Standard press</option><option value="press_more">Press more</option><option value="hold_position">Hold position</option></select>
                                                        <select aria-label={"Movement instruction for " + player.full_name} value={tactics?.player_instructions?.[String(player.id)]?.attacking_movement || "balanced"} onChange={event => onAction?.({ action: "player_role", player_id: String(player.id), instruction: { attacking_movement: event.target.value } })} disabled={isActionLoading} className="max-w-36 rounded-md border border-white/10 bg-[#17241e] px-2 py-1.5 text-[10px] text-white"><option value="balanced">Balanced movement</option><option value="stay_wide">Stay wide</option><option value="cut_inside">Cut inside</option><option value="get_forward">Get forward</option><option value="roam">Roam</option><option value="drop_deeper">Drop deeper</option></select>
                                                        <select aria-label={"Defensive duty for " + player.full_name} value={tactics?.player_instructions?.[String(player.id)]?.defensive_duty || "balanced"} onChange={event => onAction?.({ action: "player_role", player_id: String(player.id), instruction: { defensive_duty: event.target.value } })} disabled={isActionLoading} className="max-w-36 rounded-md border border-white/10 bg-[#17241e] px-2 py-1.5 text-[10px] text-white"><option value="balanced">Balanced duty</option><option value="stay_back">Stay back</option><option value="join_attack">Join attack</option><option value="mark_tighter">Mark tighter</option></select>
                                                    </div>
                                                    )}
                                                </div>
                                            ))}
                                        </div>
                                    </div>
                                    <div>
                                        <p className="mb-2 text-xs font-semibold text-white/50">Available substitutes · {team.squad.subs.length}</p>
                                        <div className="grid grid-cols-1 gap-1.5 sm:grid-cols-2">
                                            {team.squad.subs.map(player => <div key={player.id} className="rounded-lg border border-white/[0.06] bg-white/[0.025] px-3 py-2"><button type="button" onClick={() => setSelectedMatchPlayerId(player.id)} className="text-left text-xs text-white/75">{player.full_name}</button><div className="mt-1.5 flex items-center gap-2"><div className="h-1.5 flex-1 overflow-hidden rounded-full bg-white/10"><div className={"h-full rounded-full " + staminaTone(player.stamina)} style={{ width: Math.max(0, Math.min(10, player.stamina)) * 10 + "%" }} /></div><span className="text-[9px] text-white/40">{Number(player.stamina).toFixed(1)}/10</span></div></div>)}
                                        </div>
                                    </div>
                                </div>
                            )}
                                                        {selectedMatchPlayer && <div className="fixed inset-0 z-[70] flex items-center justify-center bg-black/75 p-4 backdrop-blur-sm" onClick={() => setSelectedMatchPlayerId(null)}><section role="dialog" aria-modal="true" aria-label={selectedMatchPlayer.full_name + " match attributes"} onClick={event => event.stopPropagation()} className="max-h-[82vh] w-full max-w-md overflow-y-auto rounded-2xl border border-white/10 bg-[#101a16] p-5 shadow-2xl"><div className="flex items-start justify-between"><div><h3 className="text-base font-semibold text-white">{selectedMatchPlayer.full_name}</h3><p className="mt-1 text-[10px] text-white/45">{selectedMatchPlayer.match_position} · {selectedMatchPlayer.position} · Match attributes</p></div><button type="button" onClick={() => setSelectedMatchPlayerId(null)} className="rounded-lg px-2 py-1 text-white/50 hover:bg-white/10">✕</button></div><div className="mt-4 grid grid-cols-2 gap-2"><div className={"rounded-xl border p-3 " + liveFormTone(liveForm(selectedMatchPlayer))}><p className="text-[9px] uppercase tracking-wider opacity-70">Recent form</p><p className="mt-1 text-xl font-semibold">{liveForm(selectedMatchPlayer).toFixed(1)} / 10</p></div><div className="rounded-xl border border-white/10 bg-white/[0.03] p-3"><p className="text-[9px] uppercase tracking-wider text-white/40">Current stamina</p><p className="mt-1 text-xl font-semibold text-white">{Number(selectedMatchPlayer.stamina).toFixed(1)}/10</p><div className="mt-2 h-1.5 overflow-hidden rounded-full bg-white/10"><div className={"h-full rounded-full " + staminaTone(selectedMatchPlayer.stamina)} style={{ width: Math.max(0, Math.min(10, selectedMatchPlayer.stamina)) * 10 + "%" }} /></div></div></div><h4 className="mb-2 mt-4 text-[10px] font-semibold uppercase tracking-wider text-white/45">Match attributes</h4><div className="grid grid-cols-2 gap-2">{liveAttributeFields.map(field => <div key={field} className="flex items-center justify-between rounded-lg bg-white/[0.035] px-3 py-2"><span className="text-[10px] capitalize text-white/55">{field.replace(/_/g, " ")}</span><span className="text-xs font-semibold tabular-nums text-white/85">{Number((selectedMatchPlayer as any)[field] || 0).toFixed(1)}</span></div>)}</div><div className="mt-3 grid grid-cols-2 gap-2 text-[10px] text-white/45"><span>Match rating: {Number(selectedMatchPlayer.form_stat || 0).toFixed(1)}</span><span>Morale: {selectedMatchPlayer.morale || "—"}</span></div></section></div>}
                            {(actionNotice || actionError) && <div role={actionError ? "alert" : "status"} className={"mt-4 rounded-lg px-3 py-2 text-xs " + (actionError ? "bg-red-400/10 text-red-200" : "bg-emerald-300/10 text-emerald-100")}>{actionError || actionNotice}</div>}
                            {canManage && <p className="mt-3 text-[10px] leading-relaxed text-white/40">Changes are applied at the next safe simulation checkpoint, so an action already in progress is allowed to finish.</p>}
                        </div>
                        <div className="flex items-center justify-between border-t border-white/10 px-4 py-3 sm:px-5">
                            <span className="text-[10px] text-white/40">{canManage ? "Manager controls enabled" : "Read-only match information"}</span>
                            <button type="button" onClick={() => setIsOpen(false)} className="rounded-lg border border-white/15 px-3 py-2 text-xs text-white/70 hover:bg-white/10">Close</button>
                        </div>
                    </section>
                </div>
            )}
        </>
    );
};

const Watch: React.FC = () => {
    const [ playState, setPlayState ] = useState<boolean>(false)
    const [ isGeneratingMatch, setIsGeneratingMatch ] = useState<boolean>(false);
    const [ playError, setPlayError ] = useState<string>("");
    const [ managerActionError, setManagerActionError ] = useState<string>("");
    const [ managerActionNotice, setManagerActionNotice ] = useState<string>("");
    const [ isManagerActionLoading, setIsManagerActionLoading ] = useState<boolean>(false);
    const liveChunkRequestRef = useRef<boolean>(false);
    const lastCpuSampleRef = useRef<{ cpu: number; wall: number } | null>(null);
    const [serverCpuUsage, setServerCpuUsage] = useState<number | null>(null);
    const [ matchSetupError, setMatchSetupError ] = useState<string>("");
    const [ otherMatchResults, setOtherMatchResults ] = useState<Fixture[]>([]);
    const [ showAroundGrounds, setShowAroundGrounds ] = useState<boolean>(true);
    const [ showMatchReport, setShowMatchReport ] = useState<boolean>(false);
    const [ activeGoalHighlight, setActiveGoalHighlight ] = useState<GoalHighlight | null>(null);
    const [ minuteState, setMinuteState] = useState<number>(0);
    const [ timelineState, setTimelineState ] = useState<Array<TimelineType | undefined>>();
    const [ scoreboardState, setScoreboardState ] = useState<scoreboardType>(
        {
            homeScore: 0,
            awayScore: 0
        }
    );
    const fullTime = 94;

    useEffect(() => {
        if (minuteState >= fullTime && playState) setShowMatchReport(true);
    }, [minuteState, playState]);
    const params = useParams(); // router
    const store = useStore(); // zustand store
    const careerId = new URLSearchParams(window.location.search).get("career_id");

    useEffect(() => {
        if (!isGeneratingMatch || minuteState > 0 || !params.watchToken) return;

        let active = true;
        const loadResults = async () => {
            try {
                const results = await fetchGameweekResults(params.watchToken || "");
                if (active) setOtherMatchResults(results);
            } catch (error) {
                console.warn("Unable to refresh other match results:", error);
            }
        };

        loadResults();
        const interval = window.setInterval(loadResults, 1200);

        return () => {
            active = false;
            window.clearInterval(interval);
        };
    }, [isGeneratingMatch, minuteState, params.watchToken]);



    useEffect(() => {
        const watchToken = params.watchToken;
        const careerId = new URLSearchParams(window.location.search).get("career_id");
        setMatchSetupError("");
        store.loadMatch([]);
        fetchFixture(watchToken || "").then(data => {
            store.loadFixture([data]);
        });
        preMatch(watchToken || "", careerId ? Number(careerId) : null).then(data => {
            if (!careerId && watchToken === getWatchToken() && localStorage.getItem("PRE_MATCH")) {
                const getPreMatch = JSON.parse(localStorage.getItem("PRE_MATCH") || "{}");
                store.loadMatch([getPreMatch]);
            } else {
                store.loadMatch([data]);
                localStorage.setItem("PRE_MATCH", JSON.stringify(data));
                setWatchToken(watchToken || "");
            }
        }).catch((error: Error) => {
            setMatchSetupError(error.message || "Unable to prepare this match.");
        });
    }, []);



    useEffect(() => {
        if (!careerId || (!playState && !isGeneratingMatch) || store.match.at(0)?.simulation_status === "completed") {
            lastCpuSampleRef.current = null;
            setServerCpuUsage(null);
            return;
        }

        let active = true;
        let inFlight = false;
        const sampleCpu = async () => {
            if (inFlight) return;
            inFlight = true;
            try {
                const sample = await fetchProcessCpuUsage();
                if (!active) return;
                const wall = performance.now();
                const previous = lastCpuSampleRef.current;
                if (previous) {
                    const elapsed = (wall - previous.wall) / 1000;
                    const cpuElapsed = Math.max(0, sample.process_cpu_seconds - previous.cpu);
                    const usage = elapsed > 0
                        ? (cpuElapsed / elapsed / Math.max(1, sample.logical_cpu_count)) * 100
                        : 0;
                    setServerCpuUsage(Math.max(0, Math.min(100, usage)));
                }
                lastCpuSampleRef.current = { cpu: sample.process_cpu_seconds, wall };
            } catch (error) {
                console.warn("Unable to sample server CPU usage:", error);
            } finally {
                inFlight = false;
            }
        };

        sampleCpu();
        const interval = window.setInterval(sampleCpu, 1000);
        return () => {
            active = false;
            window.clearInterval(interval);
        };
    }, [careerId, playState, isGeneratingMatch, store.match]);

    useEffect(() => {
        if (!playState || minuteState >= fullTime) return;

        const timeout = window.setTimeout(() => {
            const nextMinute = parseFloat((minuteState + 0.1).toFixed(1));
            const timelineEntries = (store.match.at(0)?.timeline || []).filter(
                item => parseFloat(Number(item.min).toFixed(1)) === minuteState
            );
            const currentTimeline = timelineEntries.find(item => item.goal_highlight)
                || timelineEntries.find(item => item.commentary.includes("GOAL!!!"))
                || timelineEntries.find(item => item.manager_event)
                || timelineEntries[0];
            const importantEvents = timelineEntries.filter(item =>
                item.manager_event ||
                item.goal_highlight ||
                ["GOAL!!!", "EXQUISITE", "SENSATIONAL", "get's away", "fails to get", "dribbles", "shot away", "Quick", "Wonderful", "ball through", "Sub", "SAVED", "CUT BACK", "EARLY CROSS"].some(event => (item.commentary || "").includes(event))
            );

            setMinuteState(nextMinute);

            if (currentTimeline?.goal_highlight) {
                setActiveGoalHighlight(currentTimeline.goal_highlight);
                setPlayState(false);
            }

            if (importantEvents.length > 0) {
                setTimelineState(previous => [...importantEvents, ...(previous || [])]);

                const awayScore = currentTimeline?.away_score || 0;
                const homeScore = currentTimeline?.home_score || 0;
                setScoreboardState(previous => ({
                    homeScore: Math.max(previous.homeScore, homeScore),
                    awayScore: Math.max(previous.awayScore, awayScore),
                }));

                if (importantEvents.some(item => (item.commentary || "").includes("GOAL!!!"))) {
                    matchAudio("GOAL");
                }
            }
        }, 200);

        return () => window.clearTimeout(timeout);
    }, [playState, minuteState, store.match]);




    const onManagerAction = async (action: Record<string, unknown>): Promise<void> => {
        if (!careerId || !params.watchToken || isManagerActionLoading) return;
        setIsManagerActionLoading(true);
        setManagerActionError("");
        setManagerActionNotice("");
        try {
            const result = await manageLiveMatch(params.watchToken, careerId, action);
            store.loadMatch([result.match]);
            setManagerActionNotice(
                `Change queued for ${Math.floor(result.applies_from_minute)}′, the next safe simulation checkpoint.`
            );
        } catch (error) {
            setManagerActionError(error instanceof Error ? error.message : "Unable to apply this manager change.");
        } finally {
            setIsManagerActionLoading(false);
        }
    };

    const advanceLiveChunk = async (): Promise<void> => {
        if (!careerId || isGeneratingMatch || liveChunkRequestRef.current || !params.watchToken) return;
        liveChunkRequestRef.current = true;
        // Fetch the next simulation checkpoint in the background. The spectator
        // clock and pitch should keep playing while the backend prepares it.
        setIsGeneratingMatch(true);
        setPlayError("");
        try {
            const data = await playMatch(store.match.at(0), params.watchToken, true, careerId);
            store.loadMatch([data]);
            if (data.simulation_status === "completed") {
                potmAward(store.fixture.at(0)?.gw.toString() || "");
            }
        } catch (error) {
            setPlayState(false);
            setPlayError(error instanceof Error ? error.message : "Unable to continue the live match.");
        } finally {
            liveChunkRequestRef.current = false;
            setIsGeneratingMatch(false);
        }
    };

    useEffect(() => {
        const match = store.match.at(0);
        if (!careerId || !playState || isGeneratingMatch || !match ||
            match.simulation_status !== "paused" ||
            // Start preparing the next one-minute engine checkpoint half a
            // minute before the spectator clock reaches the current boundary.
            minuteState < Math.max(0, Number(match.simulation_minute || 0) - 0.5)) return;
        advanceLiveChunk();
    }, [careerId, minuteState, playState, isGeneratingMatch, store.match, advanceLiveChunk]);

    const onPlay = async (simulateImmediately = false): Promise<void> => {
        if (isGeneratingMatch) return;

        if (!simulateImmediately && careerId && store.match.at(0)?.simulation_status === "paused") {
            setPlayState(true);
            matchAudio("DEFAULT");
            return;
        }

        setIsGeneratingMatch(true);
        setOtherMatchResults([]);
        setPlayError("");

        try {
            const data = await playMatch(
                store.match.at(0), params.watchToken,
                !!careerId && !simulateImmediately, careerId
            );
            store.loadMatch([data]);

            // Other gameweek fixtures are no longer simulated on the live
            // kickoff request. Settle them independently so they cannot delay
            // the first live passage or block the match UI.
            if (careerId && !simulateImmediately && data.simulation_status !== "completed") {
                void playMatch(undefined, params.watchToken, false, careerId, true)
                    .then(() => fetchGameweekResults(params.watchToken || ""))
                    .then(results => setOtherMatchResults(results))
                    .catch(error => console.warn("Unable to simulate other gameweek fixtures:", error));
            }

            if (simulateImmediately) {
                setMinuteState(fullTime);
                setScoreboardState({
                    homeScore: data.scoreboard.home_score,
                    awayScore: data.scoreboard.away_score,
                });
                setPlayState(false);
                setShowMatchReport(true);
            } else {
                setPlayState(true);
                matchAudio("DEFAULT");
            }

            if (!careerId || simulateImmediately || data.simulation_status === "completed") {
                const gw = store.fixture.at(0)?.gw.toString() || "";
                potmAward(gw);
            }
        } catch (error) {
            console.error("Unable to generate match:", error);
            setPlayError("The match could not be generated. Please try again.");
        } finally {
            setIsGeneratingMatch(false);
        }
    }


    const liveIndicator = playState && minuteState < 94? "text-red-600 border-red-600" : "text-white border-white";
    const liveIndicatorBall = playState && minuteState < 94? "bg-red-600" : "bg-white";


    return(
        <div>
            <style>{`
                @keyframes watch-match-loading {
                    0% { transform: translateX(-110%); }
                    100% { transform: translateX(310%); }
                }
                .watch-match-loading {
                    animation: watch-match-loading 1.4s ease-in-out infinite;
                }
            `}</style>
            <div className={`absolute z-20 italic right-[568px] top-[47px] text-center text-sm rounded-md py-0.5 h-fit w-[55px] border-2 font-semibold ${liveIndicator}`}>
                <div className="justify-center flex space-x-1">
                    <span>Live</span>
                    <span className={`h-[5px] w-[5px] rounded-full mt-2 ${liveIndicatorBall}`}></span>
                </div>
            </div>


            <div className={baseScreenStyle}>


                <div className="w-g-full mt-[3%] space-y-6">

                    <h1 className="text-center text-g-lg font-semibold">{ store.fixture.at(0)?.league}</h1>

                    {new URLSearchParams(window.location.search).has("career_id") && store.match.at(0) && (
                        <ManagerMatchPreview
                            match={store.match.at(0)!}
                            isLive={minuteState > 0 && minuteState < fullTime && !!careerId}
                            isPaused={!playState && !isGeneratingMatch}
                            minute={minuteState}
                            onAction={onManagerAction}
                            isActionLoading={isManagerActionLoading}
                            actionNotice={managerActionNotice}
                            actionError={managerActionError}
                        />
                    )}

                    {/* Scoreboard */}
                    <Scoreboard club={store.fixture.at(0)} scoreboard={scoreboardState}/>

                    {minuteState > 0 && <MatchStatisticsDropdown match={store.match.at(0)} />}

                    <Timeline match={store.match.at(0)} minute={minuteState} timeline={timelineState}/>

                    {minuteState > 0 && minuteState < fullTime && (
                        <div className="mx-auto flex w-full max-w-md flex-wrap items-center justify-center gap-3 pt-2">
                            <button
                                type="button"
                                onClick={() => setPlayState(current => !current)}
                                disabled={isManagerActionLoading}
                                aria-label={playState ? "Pause match" : "Resume match"}
                                className={playState
                                    ? "inline-flex min-w-36 items-center justify-center gap-2 rounded-full border border-white/20 bg-white/[0.06] px-5 py-2.5 text-sm font-semibold text-white transition hover:border-white/40 hover:bg-white/10"
                                    : "inline-flex min-w-36 items-center justify-center gap-2 rounded-full bg-emerald-300 px-5 py-2.5 text-sm font-semibold text-[#07110d] shadow-lg shadow-emerald-950/20 transition hover:bg-emerald-200"}
                            >
                                <span aria-hidden="true">{playState ? "Ⅱ" : "▶"}</span>
                                {playState ? "Pause match" : "Resume match"}
                            </button>

                            {careerId && (playState || isGeneratingMatch) && serverCpuUsage !== null && (
                                <span
                                    className="rounded-full border border-white/10 bg-white/[0.04] px-3 py-2 text-[11px] font-medium tabular-nums text-white/65"
                                    title="Backend process CPU usage, averaged across logical CPU cores"
                                >
                                    Server CPU · {serverCpuUsage.toFixed(1)}%
                                </span>
                            )}
                            {new URLSearchParams(window.location.search).has("career_id") && (
                                <span className="rounded-full border border-emerald-300/20 bg-emerald-300/[0.06] px-3 py-2 text-xs font-medium text-emerald-100/80">
                                    {playState ? "Live match" : "Match paused"} · {Math.floor(minuteState)}′
                                </span>
                            )}
                        </div>
                    )}

                    <div className="text-center pt-6">
                        {minuteState === 0 ? (
                            <div className="mx-auto w-full max-w-sm space-y-3">
                                {isGeneratingMatch && (
                                    <div className="space-y-2" role="status" aria-live="polite">
                                        <p className="text-sm text-white/80">Generating match… the match engine is working.</p>
                                        <div
                                            className="h-2 w-full overflow-hidden rounded-full bg-white/15"
                                            aria-label="Generating match"
                                        >
                                            <div className="watch-match-loading h-full w-1/3 rounded-full bg-white" />
                                        </div>
                                    </div>
                                )}
                                {isGeneratingMatch && showAroundGrounds && (
                                    <div className="fixed bottom-6 right-6 z-50 w-[min(390px,calc(100vw-2rem))] rounded-xl border border-white/20 bg-[#111318]/95 p-4 text-left shadow-2xl backdrop-blur-md">
                                        <div className="mb-3 flex items-start justify-between gap-3">
                                            <div>
                                                <p className="text-sm font-semibold">Around the grounds</p>
                                                <p className="text-xs text-white/60">
                                                    {store.fixture.at(0)?.league} · GW {store.fixture.at(0)?.gw}
                                                </p>
                                            </div>
                                            <div className="flex items-center gap-2">
                                                <span className="rounded-full bg-white/10 px-2.5 py-1 text-xs text-white/80">
                                                    {otherMatchResults.length} {otherMatchResults.length === 1 ? "final" : "finals"}
                                                </span>
                                                <button
                                                    type="button"
                                                    aria-label="Close Around the grounds"
                                                    className="rounded-md px-2 py-1 text-white/60 hover:bg-white/10 hover:text-white"
                                                    onClick={() => setShowAroundGrounds(false)}
                                                >
                                                    ×
                                                </button>
                                            </div>
                                        </div>
                                        {otherMatchResults.length > 0 ? (
                                            <div className="max-h-56 space-y-2 overflow-y-auto pr-1">
                                                {otherMatchResults.map((result) => (
                                                    <div
                                                        key={result.id}
                                                        className="flex items-center justify-between gap-3 rounded-lg bg-white/5 px-3 py-2 text-xs"
                                                    >
                                                        <span className="min-w-0 flex-1 truncate text-right">{result.home}</span>
                                                        <span className="shrink-0 rounded-md bg-white/10 px-2 py-1 font-semibold tabular-nums">
                                                            {result.home_score} - {result.away_score}
                                                        </span>
                                                        <span className="min-w-0 flex-1 truncate text-left">{result.away}</span>
                                                        <span className="shrink-0 text-[10px] uppercase tracking-wide text-white/50">FT</span>
                                                    </div>
                                                ))}
                                            </div>
                                        ) : (
                                            <p className="py-3 text-center text-xs text-white/55">
                                                Waiting for the other matches to finish…
                                            </p>
                                        )}
                                    </div>
                                )}
                                {isGeneratingMatch && !showAroundGrounds && (
                                    <button
                                        type="button"
                                        className="fixed bottom-6 right-6 z-50 rounded-full border border-white/20 bg-[#111318]/95 px-4 py-2 text-xs font-semibold text-white shadow-xl backdrop-blur-md hover:bg-white/10"
                                        onClick={() => setShowAroundGrounds(true)}
                                    >
                                        Around the grounds · {otherMatchResults.length}
                                    </button>
                                )}
                                {matchSetupError && (
                                    <div role="alert" className="space-y-2">
                                        <p className="text-sm text-red-400">{matchSetupError}</p>
                                        {new URLSearchParams(window.location.search).has("career_id") && (
                                            <Link to="/" className="inline-flex text-xs text-emerald-200 hover:text-emerald-100">Return to headquarters and edit your tactics →</Link>
                                        )}
                                    </div>
                                )}
                                {playError && <p className="text-sm text-red-400">{playError}</p>}
                                <div className="flex flex-wrap justify-center gap-3">
                                    <button
                                        className="rounded-full bg-emerald-300 px-5 py-2 text-sm font-semibold text-[#07110d] transition hover:bg-emerald-200 disabled:cursor-wait disabled:opacity-60"
                                        onClick={() => onPlay(false)}
                                        disabled={isGeneratingMatch || !!matchSetupError || !store.match.at(0)}
                                    >
                                        {isGeneratingMatch ? "Preparing…" : "Watch Live"}
                                    </button>
                                    <button
                                        className="rounded-full border border-white/20 px-5 py-2 text-sm text-white/75 transition hover:border-white/40 hover:bg-white/10 disabled:cursor-wait disabled:opacity-40"
                                        onClick={() => onPlay(true)}
                                        disabled={isGeneratingMatch || !!matchSetupError || !store.match.at(0) || (!!careerId && store.match.at(0)?.simulation_status === "paused")}
                                    >
                                        Simulate
                                    </button>
                                </div>
                            </div>
                        ) : null}

                        {minuteState === 94?
                         <button className="mr-3 rounded-full border border-white/20 px-5 py-2 text-sm hover:bg-white hover:text-g-black duration-200" onClick={() => setShowMatchReport(true)}>Match report</button> : null}

                        {minuteState === 94?
                         <Link to="/">
                             <button className="py-2 w-[100px] bg-g-black rounded-full text-sm hover:bg-white hover:text-g-black duration-200">Done</button>
                         </Link> : null}

                    </div>

                </div>
            </div>

            {showMatchReport && minuteState >= fullTime && store.match.at(0) && (
                <MatchReport
                    match={store.match.at(0)!}
                    homeImage={store.fixture.at(0)?.home_image}
                    awayImage={store.fixture.at(0)?.away_image}
                    onClose={() => setShowMatchReport(false)}
                />
            )}

            {activeGoalHighlight && (
                <GoalHighlightModal
                    highlight={activeGoalHighlight}
                    match={store.match.at(0)}
                    onClose={() => {
                        setActiveGoalHighlight(null);
                        if (minuteState < fullTime) setPlayState(true);
                    }}
                />
            )}

            {/* Stadium Background */}
            <StadiumBackground />
        </div>
    );
}


export default Watch;
