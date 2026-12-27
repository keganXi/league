import React, { useEffect, useState } from "react";

// icons
import Timer from "../../assets/icons/timer.svg";
import { serverUrl } from "../../utils/utils";

// zustand
import { Match, Squad, Timeline as TimelineType, PlayerMatchStats} from "../../store/match";

// components
import Stats from "../watch-screens/Stats";
import TacticalReplay from "../watch-screens/TacticalReplay";
import TacticalSetup from "../watch-screens/TacticalSetup";
import GoalHighlights from "../watch-screens/GoalHighlights";
import PlayerStyleBadges from "../PlayerStyleBadges";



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


const Lineup: React.FC<TimelineTypes> = (props) => {
    const [selectedPlayer, setSelectedPlayer] = useState<PlayerMatchStats | null>(null);
    const positionAlign = (props.isHome? "left-44 text-sm": "right-44 text-sm")
    const formAlign = (props.isHome? "left-[420px] text-sm": "right-[420px] text-sm")


    return(
        <div className="space-y-4">

            { 
                props.squad?.goalkeeper.map((item) => (
                <p key={item.id}>
                    <span className="inline-flex items-center gap-1.5">
                        {item.full_name}
                        <PlayerStyleBadges badges={item.style_badges} />
                        {props.minute === 94 && <button type="button" onClick={() => setSelectedPlayer(item)} aria-label={"View " + item.full_name + " match stats"} title="View match stats" className="inline-flex h-4 w-4 items-center justify-center rounded-full border border-emerald-300/40 text-[9px] font-bold text-emerald-300 transition hover:bg-emerald-300 hover:text-[#0b1420]">i</button>}
                    </span>
                    <span className={`absolute ${positionAlign}`}>{item.match_position}</span>
                    <span className={`absolute ${formAlign}`}>
                    {props.minute == 94? item.form_stat : 6.0}
                    </span>

                    <div className={staminaBar(item.stamina, positionAlign, props.minute)} />
                </p>))
            }
            
            { 
                props.squad?.defence.map((item) => (
                <p key={item.id}>
                    <span className="inline-flex items-center gap-1.5">
                        {item.full_name}
                        <PlayerStyleBadges badges={item.style_badges} />
                        {props.minute === 94 && <button type="button" onClick={() => setSelectedPlayer(item)} aria-label={"View " + item.full_name + " match stats"} title="View match stats" className="inline-flex h-4 w-4 items-center justify-center rounded-full border border-emerald-300/40 text-[9px] font-bold text-emerald-300 transition hover:bg-emerald-300 hover:text-[#0b1420]">i</button>}
                    </span>
                    <span className={`absolute ${positionAlign}`}>{item.match_position}</span>
                    <span className={`absolute ${formAlign}`}>
                    {props.minute == 94? item.form_stat : 6.0}
                    </span>

                    <div className={staminaBar(item.stamina, positionAlign, props.minute)} />
                </p>))
            }

            { 
                props.squad?.midfield.map((item) => (
                <p key={item.id}>
                    <span className="inline-flex items-center gap-1.5">
                        {item.full_name}
                        <PlayerStyleBadges badges={item.style_badges} />
                        {props.minute === 94 && <button type="button" onClick={() => setSelectedPlayer(item)} aria-label={"View " + item.full_name + " match stats"} title="View match stats" className="inline-flex h-4 w-4 items-center justify-center rounded-full border border-emerald-300/40 text-[9px] font-bold text-emerald-300 transition hover:bg-emerald-300 hover:text-[#0b1420]">i</button>}
                    </span>
                    <span className={`absolute ${positionAlign}`}>{item.match_position}</span>
                    <span className={`absolute ${formAlign}`}>
                    {props.minute == 94? item.form_stat : 6.0}
                    </span>

                    <div className={staminaBar(item.stamina, positionAlign, props.minute)} />
                </p>))
            }

            { 
                props.squad?.attack.map((item) => (
                <div key={item.id}>
                    <span className="inline-flex items-center gap-1.5">
                        {item.full_name}
                        <PlayerStyleBadges badges={item.style_badges} />
                        {props.minute === 94 && <button type="button" onClick={() => setSelectedPlayer(item)} aria-label={"View " + item.full_name + " match stats"} title="View match stats" className="inline-flex h-4 w-4 items-center justify-center rounded-full border border-emerald-300/40 text-[9px] font-bold text-emerald-300 transition hover:bg-emerald-300 hover:text-[#0b1420]">i</button>}
                    </span>
                    <span className={`absolute ${positionAlign}`}>{item.match_position}</span>
                    <span className={`absolute ${formAlign}`}>
                    {props.minute == 94? item.form_stat : 6.0}
                    </span>

                    <div className={staminaBar(item.stamina, positionAlign, props.minute)} />
                </div>))
            }
            {selectedPlayer && props.minute === 94 && <PlayerPerformanceCard player={selectedPlayer} match={props.match} onClose={() => setSelectedPlayer(null)} />}
        </div>
    );
}



const Team: React.FC<TimelineTypes> = (props) => {
    const [ navigationState, setNavigationState ] = useState<TeamTypes["navigation"]>({
        lineup: true,
        bench: false,
    });

    const buttonStyle = "rounded-full bg-g-black w-[100px] py-2 hover:bg-white hover:text-g-black duration-200 text-sm";

    const onLineupStyle = (navigationState["lineup"]? "bg-white text-g-black" : "");
    const onBenchStyle = (navigationState["bench"]? "bg-white text-g-black" : "");

    const navigation = (navigation: TeamTypes["navigation"]) => {
        setNavigationState(navigation);
    }

    return(
        <div className="space-y-3">
            <div className="flex">
                <div className="w-full">
                    <button className={`${buttonStyle} ${onLineupStyle}`} onClick={() => 
                        navigation({lineup: true, bench: false })
                        }>Lineup</button>
                </div>

                <div className="w-full">
                    <button className={`${buttonStyle} ${onBenchStyle}`} onClick={() => 
                        navigation({lineup: false, bench: true})
                        }>Bench</button>
                </div>
            </div>

            { navigationState["lineup"]? <Lineup squad={props.squad} match={props.match} isHome={props.isHome} minute={props.minute}/> : <Bench squad={props.squad} isHome={props.isHome} minute={props.minute}/> }  

        </div>
    );
}



const Timeline: React.FC<TimelineTypes> = (props) => {
    const [ idState, setIDState ] = useState<number>(3);
    const [ toastVisible, setToastVisible ] = useState(false);
    const latestCommentary = props.timeline?.[0];

    useEffect(() => {
        if (!latestCommentary) return;
        setToastVisible(true);
        const text = latestCommentary.commentary || "";
        const isImportant = Boolean(
            latestCommentary.manager_event ||
            /goal|corner|throw-in|red card|sent off|injur|substitution|penalty/i.test(text)
        );
        const timeout = window.setTimeout(
            () => setToastVisible(false),
            isImportant ? 8500 : 5200
        );
        return () => window.clearTimeout(timeout);
    }, [latestCommentary]);
    const timelineNav: Array<TimelineNavTypes> = [
        {
            id: 2,
            title: "Stats",
            screen: <Stats stats={props.match?.stats}/>
        },
        {
            id: 3,
            title: "Tactics",
            screen: <TacticalReplay match={props.match} minute={props.minute}/>
        },
        {
            id: 4,
            title: "Manager",
            screen: <TacticalSetup match={props.match}/>
        },
        {
            id: 5,
            title: "Highlights",
            screen: <GoalHighlights
                match={props.match}
                highlights={(props.match?.timeline || [])
                    .filter(item => item.goal_highlight)
                    .map(item => item.goal_highlight!)}
            />
        },
    ];


    return(
        <div className="flex h-[400px]">

            {toastVisible && latestCommentary && (
                <div
                    role="status"
                    aria-live="polite"
                    className="fixed right-6 top-6 z-[100] flex w-[min(360px,calc(100vw-2rem))] items-center gap-3 overflow-hidden rounded-xl border border-violet-300/30 bg-[#171426]/95 p-3 text-left text-white shadow-2xl shadow-black/40 backdrop-blur-md animate-commentary-toast"
                >
                    {latestCommentary.manager_event?.manager_image ? (
                        <img
                            src={serverUrl.concat(latestCommentary.manager_event.manager_image)}
                            alt={latestCommentary.manager_event.manager_name || "Manager"}
                            className="h-12 w-10 shrink-0 rounded-md object-cover"
                        />
                    ) : latestCommentary.player?.image ? (
                        <img
                            src={serverUrl.concat(latestCommentary.player.image)}
                            alt=""
                            className="h-12 w-10 shrink-0 rounded-md object-cover"
                        />
                    ) : (
                        <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-violet-400/15 text-lg text-violet-200">◉</span>
                    )}
                    <div className="min-w-0 flex-1">
                        <div className="mb-1 flex items-center gap-2 text-[10px] font-bold uppercase tracking-wider text-violet-200">
                            <span>{latestCommentary.min}'</span>
                            <span>{latestCommentary.manager_event?.title || "Match commentary"}</span>
                        </div>
                        {latestCommentary.manager_event && (
                            <p className="mb-0.5 truncate text-[11px] font-semibold text-white">
                                {latestCommentary.manager_event.manager_name} · {latestCommentary.manager_event.club}
                            </p>
                        )}
                        <p className="line-clamp-2 text-xs leading-relaxed text-gray-200">
                            {latestCommentary.manager_event?.description || latestCommentary.commentary}
                        </p>
                    </div>
                    <button
                        type="button"
                        onClick={() => setToastVisible(false)}
                        aria-label="Dismiss commentary notification"
                        className="self-start rounded-md px-1.5 text-lg leading-none text-gray-400 hover:bg-white/10 hover:text-white"
                    >
                        ×
                    </button>
                </div>
            )}

            {/* home team */}
            <div className="w-1/2 text-left">
                <Team squad={props.match?.stats.home.squad} match={props.match} isHome={true} minute={props.minute}/>
            </div>
            

            {/* timeline */}
            <div className="w-full bg-gradient-to-b from-g-dark-blue py-4 space-y-5">

                {/* timeline navigation */}
                <div className="justify-center flex text-sm space-x-2">
                    {timelineNav
                        .filter(item => (item.id !== 2 && item.id !== 5) || props.minute === 94)
                        .map(item => (
                            <button
                                className={`py-2 px-4 rounded-full duration-200 ${idState === item.id ? "bg-white text-g-black" : "bg-g-black hover:bg-white hover:text-g-black"}`}
                                key={item.id}
                                onClick={() => setIDState(item.id)}
                            >
                                {item.title}
                            </button>
                        ))}
                </div>


                <div className="font-semibold text-center justify-center flex">
                    <p className="flex space-x-2">
                        <img src={Timer} /><span>'{props.minute}</span>
                    </p>
                </div>

                <div className="h-[310px] overflow-y-auto">
                    { timelineNav.find(item => item.id === idState)?.screen}
                </div>
               

            </div>


            {/* away team */}
            <div className="w-1/2 text-right">
                <Team squad={props.match?.stats.away.squad} match={props.match} isHome={false} minute={props.minute}/>
            </div>

        </div>
    );
}


export default Timeline;
