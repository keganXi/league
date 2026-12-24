import React, { useEffect, useMemo, useState } from "react";
import { Match, TacticalSnapshot, SpatialSnapshot, SpatialTeamSnapshot } from "../../store/match";

interface Props {
    match?: Match,
    minute?: number
}

const roleCoordinates = (position: string, group: string): [number, number] => {
    const role = (position || "").toUpperCase();
    const positions: Record<string, [number, number]> = {
        GK: [5, 50],
        LB: [20, 18], LWB: [28, 18], LCB: [20, 38], CB: [20, 50],
        RCB: [20, 62], RWB: [28, 82], RB: [20, 82],
        LCDM: [43, 38], CDM: [43, 50], RCDM: [43, 62],
        LM: [52, 15], LW: [72, 15], LCM: [50, 38], CM: [50, 50],
        CAM: [63, 50], RCM: [50, 62], RM: [52, 85], RW: [72, 85],
        LS: [78, 38], ST: [82, 50], RS: [78, 62]
    };
    return positions[role] || ({
        goalkeeper: [5, 50], defence: [22, 50],
        midfield: [50, 50], attack: [78, 50]
    } as Record<string, [number, number]>)[group] || [50, 50];
};

const TacticalReplay: React.FC<Props> = ({ match, minute = 0 }) => {
    const [ replayMinute, setReplayMinute ] = useState(minute);
    const [ isPlaying, setIsPlaying ] = useState(false);
    const [ showTacticalOverlays, setShowTacticalOverlays ] = useState(true);
    const [ isPitchExpanded, setIsPitchExpanded ] = useState(false);
    const [ overlayVisibility, setOverlayVisibility ] = useState({
        defensiveShape: true,
        pressing: true,
        marking: false,
        defensiveLine: true,
        supportRuns: false,
        coverShadows: false,
        ballAndPass: true
    });
    const toggleOverlay = (key: keyof typeof overlayVisibility) => {
        setOverlayVisibility(current => ({ ...current, [key]: !current[key] }));
    };

    useEffect(() => {
        if (minute < 94) setReplayMinute(minute);
        else setReplayMinute(94);
    }, [minute]);

    useEffect(() => {
        if (replayMinute >= 94) setIsPlaying(false);
    }, [replayMinute]);

    useEffect(() => {
        if (!isPlaying || minute < 94) return;
        const timer = window.setInterval(() => {
            setReplayMinute(current => Math.min(94, current + 1));
        }, 900);
        return () => window.clearInterval(timer);
    }, [isPlaying, minute]);

    const snapshots = useMemo(() => {
        const storedSnapshots = match?.tactical_snapshots || [];
        const eventSnapshots = (match?.timeline || [])
            .filter(item => Boolean(item.manager_event?.tactical_snapshot))
            .map(item => ({
                ...item.manager_event!.tactical_snapshot!,
                minute: item.manager_event!.tactical_snapshot!.minute ?? item.min
            }));
        const values: TacticalSnapshot[] = storedSnapshots.length ? storedSnapshots : eventSnapshots;
        return values.sort((a, b) => (a.minute || 0) - (b.minute || 0));
    }, [match]);

    const currentChanges = (match?.timeline || [])
        .filter(item => item.manager_event && item.min <= replayMinute)
        .sort((a, b) => b.min - a.min);
    const latestChange = currentChanges[0]?.manager_event;
    const latestSubstitution = currentChanges.find(
        item => item.manager_event?.event_type === "SUBSTITUTION"
    );

    const spatialSnapshot = useMemo<SpatialSnapshot | undefined>(() => {
        const history = (match?.spatial_snapshots || [])
            .filter(snapshot => snapshot.minute <= replayMinute)
            .sort((a, b) => a.minute - b.minute);
        return history[history.length - 1];
    }, [match, replayMinute]);

    const possessionTotals = useMemo(() => {
        const history = (match?.spatial_snapshots || [])
            .filter(snapshot => snapshot.minute <= replayMinute)
            .sort((a, b) => a.minute - b.minute);
        let homeMinutes = 0;
        let awayMinutes = 0;
        history.forEach((snapshot, index) => {
            const nextMinute = history[index + 1]?.minute ?? replayMinute;
            const duration = Math.max(0, Math.min(replayMinute, nextMinute) - snapshot.minute);
            if (snapshot.possession_club === (match?.stats.home.name || "Home")) homeMinutes += duration;
            else if (snapshot.possession_club === (match?.stats.away.name || "Away")) awayMinutes += duration;
        });
        const total = homeMinutes + awayMinutes;
        const home = total > 0 ? Math.round((homeMinutes / total) * 100) : 50;
        return { home, away: 100 - home };
    }, [match, replayMinute]);
    const teams = useMemo(() => {
        const clubs = [match?.stats.home.name || "Home", match?.stats.away.name || "Away"];
        return clubs.map((club, index) => {
            const spatialTeam = spatialSnapshot?.teams?.find(team => team.club === club);
            const history = snapshots.filter(item => item.club === club && (item.minute || 0) <= replayMinute);
            const current = history[history.length - 1];
            const squad = index === 0 ? match?.stats.home.squad : match?.stats.away.squad;
            const fallbackPlayers = [
                ...(squad?.goalkeeper || []), ...(squad?.defence || []),
                ...(squad?.midfield || []), ...(squad?.attack || [])
            ].filter(player => !player.sub).map(player => {
                const group = player.position === "GK" ? "goalkeeper" :
                    ["LB", "RB", "CB", "LCB", "RCB", "LWB", "RWB"].includes(player.match_position) ? "defence" :
                    ["ST", "LS", "RS", "LW", "RW"].includes(player.match_position) ? "attack" : "midfield";
                const [x, y] = roleCoordinates(player.match_position, group);
                return { id: String(player.id), name: player.full_name, position: player.match_position, group, role: squad?.tactics?.player_instructions?.[String(player.id)]?.role || "none", x, y };
            });
            // Never use the final post-match squad as a live fallback: it
            // already contains players who entered later as substitutes.
            // The backend records a kickoff snapshot at minute 0 for both teams.
            const rawPlayers = spatialTeam?.players || current?.players || (snapshots.length ? [] : fallbackPlayers);
            const uniquePlayers = Array.from(
                new Map(rawPlayers.map(player => [String(player.id || player.name), player])).values()
            ).slice(0, 11);
            return {
                club,
                isHome: index === 0,
                snapshot: {
                    ...(current || {
                        minute: 0, club, manager_name: "", formation: "", instruction: "balanced",
                        defensive_shape: "Balanced defensive block"
                    }),
                    players: uniquePlayers,
                    player_count: uniquePlayers.length,
                    spatial: spatialTeam
                }
            };
        });
    }, [match, replayMinute, snapshots, spatialSnapshot]);

    return (
        <div className="px-3 space-y-3 text-white">
            <div className="flex justify-between items-center text-xs">
                <div>
                    <p className="font-semibold text-sm">Tactical shape</p>
                    <p className="text-gray-400">Live tactical state · {replayMinute.toFixed(0)}'</p>
                </div>
                <button
                    type="button"
                    role="switch"
                    aria-checked={showTacticalOverlays}
                    onClick={() => setShowTacticalOverlays(value => !value)}
                    className="flex items-center gap-2 rounded-full border border-white/20 bg-g-black px-3 py-1.5 text-[11px] hover:border-emerald-300 duration-200"
                    title="Show or hide tactical lines and shapes"
                >
                    <span className={`relative h-4 w-7 rounded-full transition-colors ${showTacticalOverlays ? "bg-emerald-500" : "bg-gray-600"}`}>
                        <span className={`absolute top-0.5 h-3 w-3 rounded-full bg-white transition-transform ${showTacticalOverlays ? "translate-x-3.5" : "translate-x-0.5"}`} />
                    </span>
                    Tactical overlays
                </button>
                {minute >= 94 && (
                    <button
                        className="rounded-full bg-g-black px-3 py-1.5 hover:bg-white hover:text-g-black duration-200"
                        onClick={() => setIsPlaying(value => !value)}
                    >
                        {isPlaying ? "Pause replay" : "Play replay"}
                    </button>
                )}
            </div>

            <div className="rounded-lg border border-white/10 bg-g-dark-blue/80 p-3 space-y-2" aria-label="Live possession">
                <div className="flex items-center justify-between gap-3 text-[11px]">
                    <div className="min-w-0 text-left">
                        <p className={spatialSnapshot?.possession_club === teams[0]?.club ? "font-bold text-amber-300" : "text-gray-300"}>{teams[0]?.club}</p>
                        <p className="text-sm font-semibold tabular-nums">{possessionTotals.home}%</p>
                    </div>
                    <div className="text-center shrink-0">
                        <p className="font-semibold text-gray-200">Possession</p>
                        <p className="text-[10px] text-gray-400">{spatialSnapshot?.possession_club ? spatialSnapshot.possession_club + " in possession" : "Awaiting possession"}</p>
                    </div>
                    <div className="min-w-0 text-right">
                        <p className={spatialSnapshot?.possession_club === teams[1]?.club ? "font-bold text-violet-300" : "text-gray-300"}>{teams[1]?.club}</p>
                        <p className="text-sm font-semibold tabular-nums">{possessionTotals.away}%</p>
                    </div>
                </div>
                <div className="flex h-2.5 w-full overflow-hidden rounded-full bg-slate-700" role="img" aria-label={teams[0]?.club + " " + possessionTotals.home + " percent, " + teams[1]?.club + " " + possessionTotals.away + " percent possession"}>
                    <div className={"h-full transition-all duration-300 " + (spatialSnapshot?.possession_club === teams[0]?.club ? "bg-amber-400" : "bg-amber-400/60")} style={{ width: String(possessionTotals.home) + "%" }} />
                    <div className={"h-full transition-all duration-300 " + (spatialSnapshot?.possession_club === teams[1]?.club ? "bg-violet-400" : "bg-violet-400/60")} style={{ width: String(possessionTotals.away) + "%" }} />
                </div>
                {spatialSnapshot?.last_action && (
                    <p className="pt-1 text-[10px] text-gray-300" aria-live="polite">
                        <span className="font-semibold text-violet-200">
                            {({
                                pass_completed: "Completed pass",
                                pass_intercepted: "Pass intercepted",
                                shoot: "Shot",
                                dribble: "Dribble",
                                through: "Through ball",
                                crossing: "Cross"
                            } as Record<string, string>)[spatialSnapshot.last_action.type] || "Match action"}
                        </span>
                        {spatialSnapshot.last_action.player_name ? " · " + spatialSnapshot.last_action.player_name : ""}
                        {spatialSnapshot.last_action.target_player_name
                            ? (spatialSnapshot.last_action.type === "pass_intercepted" ? " → intercepted by " : " → ") + spatialSnapshot.last_action.target_player_name
                            : ""}
                    </p>
                )}
            </div>
            <details className="rounded-lg border border-white/10 bg-g-dark-blue/70 text-xs">
                <summary className="flex cursor-pointer list-none items-center justify-between px-3 py-2.5 text-gray-200 hover:text-white">
                    <span className="font-semibold">Choose visible overlays</span>
                    <span className="text-[10px] text-gray-400">Customize pitch visuals</span>
                </summary>
                <div className="grid grid-cols-2 gap-2 border-t border-white/10 p-3 sm:grid-cols-3">
                    {([
                        ["defensiveShape", "Defensive shape"],
                        ["pressing", "Pressing"],
                        ["marking", "Marking links"],
                        ["defensiveLine", "Defensive line / offside trap"],
                        ["supportRuns", "Support & counter runs"],
                        ["coverShadows", "Cover shadows"],
                        ["ballAndPass", "Ball & pass path"]
                    ] as const).map(([key, label]) => {
                        const enabled = overlayVisibility[key];
                        return (
                            <button
                                key={key}
                                type="button"
                                role="switch"
                                aria-checked={enabled}
                                onClick={() => toggleOverlay(key)}
                                className="flex min-h-9 items-center gap-2 rounded-md border border-white/10 bg-black/20 px-2 py-1.5 text-left hover:border-white/30"
                            >
                                <span className={`relative h-4 w-7 shrink-0 rounded-full transition-colors ${enabled ? "bg-emerald-500" : "bg-gray-600"}`}>
                                    <span className={`absolute top-0.5 h-3 w-3 rounded-full bg-white transition-transform ${enabled ? "translate-x-3.5" : "translate-x-0.5"}`} />
                                </span>
                                <span className="leading-tight text-gray-200">{label}</span>
                            </button>
                        );
                    })}
                </div>
            </details>

            <div className="flex justify-end">
                <button
                    type="button"
                    onClick={() => setIsPitchExpanded(true)}
                    className="inline-flex items-center gap-2 rounded-xl border border-emerald-300/20 bg-emerald-300/[0.06] px-3 py-2 text-[11px] font-semibold text-emerald-100 shadow-sm transition hover:border-emerald-300/40 hover:bg-emerald-300/[0.12] hover:text-white"
                    aria-label="Expand tactics board"
                >
                    <svg aria-hidden="true" viewBox="0 0 20 20" fill="none" className="h-4 w-4">
                        <path d="M7 3H3v4M13 3h4v4M17 13v4h-4M3 13v4h4" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" />
                    </svg>
                    Expand pitch
                </button>
            </div>
            {isPitchExpanded && (
                <div
                    className="fixed inset-0 z-[110] bg-slate-950/75 backdrop-blur-md"
                    onClick={() => setIsPitchExpanded(false)}
                    aria-label="Close expanded tactics board"
                />
            )}
            <div
                className={isPitchExpanded
                    ? "fixed left-1/2 top-1/2 z-[120] w-[min(92vw,900px)] -translate-x-1/2 -translate-y-1/2 overflow-hidden rounded-2xl border border-emerald-300/25 bg-slate-950 shadow-[0_24px_90px_rgba(0,0,0,0.65)] ring-1 ring-white/10"
                    : "relative w-full overflow-hidden rounded-lg border border-white/20"}
                style={{
                    height: isPitchExpanded ? "min(56vh, 500px)" : "265px",
                    background: "repeating-linear-gradient(90deg, #17643d 0%, #17643d 10%, #1d7548 10%, #1d7548 20%)"
                }}
            >
                {isPitchExpanded && (
                    <div className="absolute inset-x-0 top-0 z-40 flex items-center justify-between border-b border-emerald-200/15 bg-gradient-to-r from-slate-950/95 via-slate-900/90 to-slate-950/95 px-4 py-2.5 shadow-lg backdrop-blur-md">
                        <div>
                            <div className="flex items-center gap-2">
                                <span className="h-2 w-2 rounded-full bg-emerald-400 shadow-[0_0_8px_rgba(52,211,153,0.8)]" />
                                <p className="text-xs font-bold tracking-wide text-white">TACTICS BOARD</p>
                                <span className="rounded-md border border-white/10 bg-white/[0.06] px-1.5 py-0.5 text-[9px] font-semibold tabular-nums text-emerald-200">{replayMinute.toFixed(0)}'</span>
                            </div>
                            <p className="mt-0.5 max-w-[70vw] truncate text-[10px] text-slate-300">{teams[0]?.club} <span className="text-slate-500">vs</span> {teams[1]?.club}</p>
                        </div>
                        <button
                            type="button"
                            onClick={() => setIsPitchExpanded(false)}
                            className="rounded-lg border border-white/15 bg-white/[0.06] px-3 py-1.5 text-[11px] font-medium text-slate-200 transition hover:border-emerald-300/40 hover:bg-emerald-300/10 hover:text-white"
                            aria-label="Close expanded tactics board"
                        >
                            Close ✕
                        </button>
                    </div>
                )}
                <div className="absolute inset-2 border border-white/60 rounded-sm pointer-events-none" />
                <div className="absolute top-2 bottom-2 left-1/2 border-l border-white/60 pointer-events-none" />
                <div className="absolute rounded-full border border-white/60 pointer-events-none"
                    style={{ width: "clamp(44px, 7vw, 68px)", height: "clamp(44px, 7vw, 68px)", left: "calc(50% - clamp(22px, 3.5vw, 34px))", top: "calc(50% - clamp(22px, 3.5vw, 34px))" }} />
                <div className="absolute border border-white/60 pointer-events-none"
                    style={{ left: "2%", top: "27%", width: "13%", height: "46%" }} />
                <div className="absolute border border-white/60 pointer-events-none"
                    style={{ right: "2%", top: "27%", width: "13%", height: "46%" }} />
                <div className="absolute border border-white/60 pointer-events-none"
                    style={{ left: "2%", top: "39%", width: "5%", height: "22%" }} />
                <div className="absolute border border-white/60 pointer-events-none"
                    style={{ right: "2%", top: "39%", width: "5%", height: "22%" }} />


                {showTacticalOverlays && spatialSnapshot && (
                    <svg
                        className="absolute inset-0 z-[5] h-full w-full pointer-events-none"
                        viewBox="0 0 100 100"
                        preserveAspectRatio="none"
                        aria-label="Tactical movement overlays"
                    >
                        <defs>
                            <marker id="tactical-arrow" markerWidth="5" markerHeight="5" refX="4" refY="2.5" orient="auto">
                                <path d="M0,0 L5,2.5 L0,5" fill="#34d399" />
                            </marker>
                        </defs>
                        {teams.map(team => {
                            const spatial = team.snapshot.spatial as SpatialTeamSnapshot | undefined;
                            const players = spatial?.players || [];
                            const defensivePlayers = players.filter(player =>
                                player.group === "defence" || player.group === "midfield"
                            );
                            const trapPlayers = players.filter(player => player.movement === "offside_trap");
                            const defensiveLinePlayers = players.filter(player =>
                                player.movement === "defensive_line" || player.movement === "offside_trap"
                            );
                            const pressers = players.filter(player => player.movement === "press");
                            const markers = players.filter(player =>
                                player.movement === "man_mark" || player.movement === "mark"
                            );
                            const coverPlayers = players.filter(player => player.movement === "cover_shadow");
                            const supportRuns = players.filter(player =>
                                player.movement === "support_run" || player.movement === "build_up_support"
                            );
                            const opponents = (spatialSnapshot.teams || [])
                                .find(other => other.club !== team.club)?.players || [];
                            const minX = defensivePlayers.length ? Math.min(...defensivePlayers.map(player => player.x)) : 0;
                            const maxX = defensivePlayers.length ? Math.max(...defensivePlayers.map(player => player.x)) : 0;
                            const minY = defensivePlayers.length ? Math.min(...defensivePlayers.map(player => player.y)) : 0;
                            const maxY = defensivePlayers.length ? Math.max(...defensivePlayers.map(player => player.y)) : 0;
                            const linePlayers = trapPlayers.length ? trapPlayers : defensiveLinePlayers;
                            const lineX = linePlayers.length
                                ? linePlayers.reduce((sum, player) => sum + player.x, 0) / linePlayers.length
                                : 0;
                            return (
                                <g key={team.club}>
                                    {overlayVisibility.defensiveShape && defensivePlayers.length > 2 && (
                                        <rect
                                            x={minX}
                                            y={minY}
                                            width={Math.max(1, maxX - minX)}
                                            height={Math.max(1, maxY - minY)}
                                            rx="2"
                                            fill={team.isHome ? "rgba(251,191,36,0.09)" : "rgba(167,139,250,0.09)"}
                                            stroke={team.isHome ? "#fbbf24" : "#c4b5fd"}
                                            strokeOpacity="0.7"
                                            strokeDasharray="2 2"
                                            strokeWidth="0.45"
                                        />
                                    )}
                                    {overlayVisibility.pressing && pressers.map(player => spatialSnapshot.ball && (
                                        <line
                                            key={player.id + "-press"}
                                            x1={player.x} y1={player.y}
                                            x2={spatialSnapshot.ball.x} y2={spatialSnapshot.ball.y}
                                            stroke="#fb923c" strokeWidth="0.8" strokeOpacity="0.9"
                                        />
                                    ))}
                                    {overlayVisibility.marking && markers.map(player => {
                                        const threat = opponents
                                            .filter(opponent => opponent.group === "attack" || opponent.group === "midfield")
                                            .sort((a, b) =>
                                                Math.hypot(a.x - player.x, a.y - player.y) -
                                                Math.hypot(b.x - player.x, b.y - player.y)
                                            )[0];
                                        return threat ? (
                                            <line
                                                key={player.id + "-mark"}
                                                x1={player.x} y1={player.y}
                                                x2={threat.x} y2={threat.y}
                                                stroke="#c084fc" strokeWidth="0.65"
                                                strokeDasharray="1.5 1.5" strokeOpacity="0.9"
                                            />
                                        ) : null;
                                    })}
                                    {overlayVisibility.defensiveLine && defensiveLinePlayers.length > 2 && (
                                        <line
                                            x1={lineX} y1={Math.max(2, minY - 4)}
                                            x2={lineX} y2={Math.min(98, maxY + 4)}
                                            stroke={trapPlayers.length ? "#34d399" : "#e2e8f0"}
                                            strokeWidth={trapPlayers.length ? "1.1" : "0.65"}
                                            strokeDasharray={trapPlayers.length ? "3 1.5" : "1.5 1.5"}
                                            strokeOpacity="0.9"
                                        />
                                    )}
                                    {overlayVisibility.coverShadows && coverPlayers.map(player => (
                                        <circle
                                            key={player.id + "-cover"}
                                            cx={player.x} cy={player.y} r="2.3"
                                            fill="none" stroke="#38bdf8" strokeWidth="0.7"
                                            strokeDasharray="1 1"
                                        />
                                    ))}
                                    {overlayVisibility.supportRuns && supportRuns.map(player => (
                                        <line
                                            key={player.id + "-support"}
                                            x1={player.x} y1={player.y}
                                            x2={Math.max(2, Math.min(98, player.x + (spatial?.attacks_right ? 6 : -6)))}
                                            y2={player.y}
                                            stroke={(spatial?.transition === "counter_attack" || spatial?.transition === "explosive_counter") ? "#34d399" : "#67e8f9"}
                                            strokeWidth={(spatial?.transition === "counter_attack" || spatial?.transition === "explosive_counter") ? "1" : "0.55"}
                                            strokeOpacity={(spatial?.transition === "counter_attack" || spatial?.transition === "explosive_counter") ? "1" : "0.65"}
                                            markerEnd={(spatial?.transition === "counter_attack" || spatial?.transition === "explosive_counter") ? "url(#tactical-arrow)" : undefined}
                                        />
                                    ))}
                                    {overlayVisibility.ballAndPass && spatialSnapshot.ball_path && spatialSnapshot.possession_club === team.club && (
                                        <line
                                            x1={spatialSnapshot.ball_path.start.x}
                                            y1={spatialSnapshot.ball_path.start.y}
                                            x2={spatialSnapshot.ball_path.end.x}
                                            y2={spatialSnapshot.ball_path.end.y}
                                            stroke="#ffffff" strokeWidth="0.9"
                                            strokeDasharray="2 1.5" strokeOpacity="0.95"
                                        />
                                    )}
                                </g>
                            );
                        })}
                    </svg>
                )}

                {overlayVisibility.ballAndPass && spatialSnapshot?.ball && (
                    <div
                        aria-label="Football"
                        className={`absolute z-[20] h-[9px] w-[9px] -translate-x-1/2 -translate-y-1/2 rounded-full border-2 bg-white pointer-events-none transition-[left,top] duration-700 ease-out ${
                            spatialSnapshot.possession_club === teams[0]?.club
                                ? "border-amber-400 shadow-[0_0_7px_2px_rgba(251,191,36,0.85)]"
                                : spatialSnapshot.possession_club === teams[1]?.club
                                    ? "border-violet-400 shadow-[0_0_7px_2px_rgba(167,139,250,0.85)]"
                                    : "border-slate-900 shadow-[0_0_3px_rgba(255,255,255,0.9)]"
                        }`}
                        style={{
                            left: String(spatialSnapshot.ball.x) + "%",
                            top: String(spatialSnapshot.ball.y) + "%"
                        }}
                    />
                )}

                {teams.flatMap(team => team.snapshot.players.map(player => {
                    let shapedX = player.x;
                    const defensiveShape = team.snapshot.defensive_shape.toLowerCase();
                    if (player.group !== "goalkeeper") {
                        if (defensiveShape.includes("high press") || defensiveShape.includes("aggressive pressing")) {
                            shapedX = Math.min(92, shapedX + (defensiveShape.includes("high press") ? 8 : 4));
                        } else if (defensiveShape.includes("low block")) {
                            shapedX = Math.max(10, shapedX - 8);
                        }
                    }
                    // Spatial coordinates already include each team's attacking direction.
                    // Manager-only fallback snapshots use the mirrored formation layout.
                    const firstHalf = replayMinute < 45;
                    const x = team.snapshot.spatial
                        ? player.x
                        : (team.isHome
                            ? (firstHalf ? shapedX : 100 - shapedX)
                            : (firstHalf ? 100 - shapedX : shapedX));
                    const isHalftimeSwap = replayMinute >= 45 && replayMinute < 46;
                    const substitutionJustHappened = latestSubstitution
                        && replayMinute - latestSubstitution.min <= 0.5
                        && latestSubstitution.manager_event?.player_on === player.name;
                    return (
                        <React.Fragment key={team.club + player.id}>
                            <div
                                title={player.name + " · " + player.position + (player.role && player.role !== "none" ? " · " + player.role.replaceAll("_", " ") : "")}
                                className={`absolute z-10 flex items-center justify-center rounded-full border-2 border-white shadow-lg text-[8px] font-bold text-slate-950 ${team.isHome ? "bg-amber-400" : "bg-violet-400"} ${substitutionJustHappened ? "ring-4 ring-white scale-125" : ""}`}
                                style={{
                                    left: `calc(${x}% - 10px)`,
                                    top: `calc(${player.y}% - 10px)`,
                                    width: "20px",
                                    height: "20px",
                                    transition: isHalftimeSwap ? "none" : "left 1100ms cubic-bezier(0.22, 1, 0.36, 1), top 1100ms cubic-bezier(0.22, 1, 0.36, 1), transform 300ms ease"
                                }}
                            >
                                {player.position || "•"}
                            </div>
                            <span
                                className="pointer-events-none absolute z-10 max-w-[88px] truncate rounded bg-black/65 px-1 py-0.5 text-[9px] font-semibold leading-none text-white shadow"
                                style={{
                                    left: x > 78 ? `calc(${x}% - 104px)` : `calc(${x}% + 13px)`,
                                    top: `calc(${player.y}% - 7px)`,
                                    textAlign: x > 78 ? "right" : "left"
                                }}
                            >
                                {player.name.split(" ").slice(-1)[0] || player.name}
                            </span>
                        </React.Fragment>
                    );
                }))}
            </div>

            {showTacticalOverlays && spatialSnapshot && (
                <div className="flex flex-wrap gap-x-3 gap-y-1 text-[10px] text-gray-300">
                    {overlayVisibility.pressing && <span><span className="text-orange-400">━━</span> Pressing</span>}
                    {overlayVisibility.marking && <span><span className="text-violet-300">┄┄</span> Marking link</span>}
                    {overlayVisibility.defensiveLine && <span><span className="text-emerald-300">┆</span> Defensive line / offside trap</span>}
                    {overlayVisibility.supportRuns && <span><span className="text-cyan-300">↗</span> Support runs</span>}
                    {overlayVisibility.coverShadows && <span><span className="text-sky-300">◌</span> Cover shadows</span>}
                    {overlayVisibility.defensiveShape && <span><span className="text-emerald-300">▱</span> Defensive shape</span>}
                    {overlayVisibility.ballAndPass && <span><span className="text-white">●</span> Ball / pass path</span>}
                </div>
            )}

            <div className="grid grid-cols-2 gap-2 text-[11px]">
                {teams.map(team => {
                    const formation = team.snapshot.formation;
                    const formationLabel = ({ "433": "4-3-3", "442": "4-4-2", "4231": "4-2-3-1" } as Record<string, string>)[formation] || formation || "—";
                    return (
                    <div key={team.club} className="rounded-md bg-g-dark-blue p-2">
                        <p className="font-semibold truncate">{team.club}</p>
                        <p className="text-gray-300">Formation: {formationLabel}</p>
                        <p className={team.snapshot.player_count === 11 ? "text-emerald-300" : "text-emerald-300"}>
                            {team.snapshot.player_count}/11 players
                        </p>
                        <p className="text-gray-300 truncate">{team.snapshot.defensive_shape}</p>
                    </div>
                    );
                })}
            </div>

            {latestSubstitution && (
                <div className="rounded-md border border-emerald-400/50 bg-emerald-950/40 p-2 text-xs">
                    <p className="font-semibold text-emerald-200">
                        Substitution · {latestSubstitution.min.toFixed(0)}'
                    </p>
                    <p className="text-gray-100 mt-1">
                        {latestSubstitution.manager_event?.description}
                    </p>
                </div>
            )}

            {latestChange && latestChange.event_type !== "SUBSTITUTION" && (
                <div className="rounded-md border border-violet-400/40 bg-violet-950/30 p-2 text-xs">
                    <p className="font-semibold text-violet-200">{latestChange.title} · {currentChanges[0].min}'</p>
                    <p className="text-gray-200 mt-1">{latestChange.description}</p>
                </div>
            )}

            {minute >= 94 && (
                <div className="space-y-1">
                    <input
                        aria-label="Tactical replay minute"
                        className="w-full accent-emerald-400"
                        type="range"
                        min="0"
                        max="94"
                        step="1"
                        value={replayMinute}
                        onChange={event => { setIsPlaying(false); setReplayMinute(Number(event.target.value)); }}
                    />
                    <div className="flex justify-between text-[10px] text-gray-400">
                        <span>0'</span><span>45'</span><span>90'</span><span>94'</span>
                    </div>
                </div>
            )}
        </div>
    );
};

export default TacticalReplay;
