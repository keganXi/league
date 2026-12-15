import React, { useEffect, useMemo, useState } from "react";
import { Match, SpatialSnapshot } from "../../store/match";

interface Props {
    match?: Match,
    minute?: number
}

const movementLabels: Record<string, string> = {
    starting_position: "Starting position",
    carry: "Ball carry",
    support_run: "Support run",
    press: "Pressing",
    mark: "Marking an opponent",
    defensive_line: "Defensive line",
    hold_shape: "Holding shape"
};

const movementColours: Record<string, string> = {
    carry: "ring-2 ring-amber-300",
    support_run: "ring-2 ring-emerald-300",
    press: "ring-2 ring-rose-300",
    mark: "ring-2 ring-violet-300",
    defensive_line: "ring-2 ring-sky-300",
    hold_shape: "",
    starting_position: ""
};

const SpatialReplay: React.FC<Props> = ({ match, minute = 0 }) => {
    const snapshots = useMemo(
        () => [...(match?.spatial_snapshots || [])].sort((a, b) => a.minute - b.minute),
        [match?.spatial_snapshots]
    );
    const liveIndex = useMemo(() => {
        let index = 0;
        snapshots.forEach((snapshot, candidate) => {
            if (snapshot.minute <= minute) index = candidate;
        });
        return index;
    }, [snapshots, minute]);

    const [ replayIndex, setReplayIndex ] = useState(0);
    const [ isPlaying, setIsPlaying ] = useState(false);

    useEffect(() => {
        if (minute < 94) {
            setReplayIndex(liveIndex);
            setIsPlaying(false);
        } else if (snapshots.length) {
            setReplayIndex(snapshots.length - 1);
        }
    }, [minute, liveIndex, snapshots.length]);

    useEffect(() => {
        if (!isPlaying || minute < 94 || snapshots.length < 2) return;
        const timer = window.setInterval(() => {
            setReplayIndex(current => {
                return Math.min(snapshots.length - 1, current + 1);
            });
        }, 350);
        return () => window.clearInterval(timer);
    }, [isPlaying, minute, snapshots.length]);

    useEffect(() => {
        if (replayIndex >= snapshots.length - 1) setIsPlaying(false);
    }, [replayIndex, snapshots.length]);

    const snapshot: SpatialSnapshot | undefined = snapshots[replayIndex];
    const teams = [...(snapshot?.teams || [])].sort((a, b) => {
        if (a.club === match?.stats.home.name) return -1;
        if (b.club === match?.stats.home.name) return 1;
        return 0;
    });

    if (!snapshots.length) {
        return (
            <div className="px-3 py-8 text-center text-sm text-gray-300">
                <p className="font-semibold text-white">No spatial match data yet</p>
                <p className="mt-2">Spatial pitch tracking is recorded when a new match is simulated. Older saved matches won't have these snapshots.</p>
            </div>
        );
    }

    return (
        <div className="px-3 space-y-3 text-white">
            <div className="flex items-center justify-between text-xs">
                <div>
                    <p className="font-semibold text-sm">Match engine · 2D pitch</p>
                    <p className="text-gray-400">
                        {minute < 94 ? "Live spatial state" : "Match replay"} · {snapshot?.minute.toFixed(1)}'
                    </p>
                </div>
                {snapshot?.possession_club && (
                    <div className="text-right">
                        <p className="text-gray-400">Possession</p>
                        <p className="font-semibold">{snapshot.possession_club}</p>
                    </div>
                )}
            </div>

            <div
                className="relative w-full overflow-hidden rounded-lg border border-white/30"
                style={{ aspectRatio: "2 / 1", minHeight: "190px", background: "repeating-linear-gradient(90deg, #17643d 0%, #17643d 12.5%, #1c7043 12.5%, #1c7043 25%)" }}
                aria-label="Live two-dimensional football pitch"
            >
                <div className="absolute inset-[2%] border border-white/70 pointer-events-none" />
                <div className="absolute top-[2%] bottom-[2%] left-1/2 border-l border-white/70 pointer-events-none" />
                <div className="absolute left-1/2 top-1/2 -translate-x-1/2 -translate-y-1/2 w-[18%] aspect-square rounded-full border border-white/70 pointer-events-none" />
                <div className="absolute left-[2%] top-[22%] h-[56%] w-[13%] border border-white/70 pointer-events-none" />
                <div className="absolute right-[2%] top-[22%] h-[56%] w-[13%] border border-white/70 pointer-events-none" />
                <div className="absolute left-[2%] top-[36%] h-[28%] w-[5%] border border-white/70 pointer-events-none" />
                <div className="absolute right-[2%] top-[36%] h-[28%] w-[5%] border border-white/70 pointer-events-none" />

                {snapshot?.ball_path && (
                    <svg
                        className="absolute inset-0 z-[5] h-full w-full pointer-events-none"
                        viewBox="0 0 100 100"
                        preserveAspectRatio="none"
                    >
                        <line
                            x1={snapshot.ball_path.start.x}
                            y1={snapshot.ball_path.start.y}
                            x2={snapshot.ball_path.end.x}
                            y2={snapshot.ball_path.end.y}
                            stroke={snapshot.ball_path.intercepted ? "#fb7185" : "#f8fafc"}
                            strokeWidth="0.8"
                            strokeDasharray={snapshot.ball_path.pass_type === "through" ? "2 1.2" : "none"}
                            vectorEffect="non-scaling-stroke"
                        />
                        <circle
                            cx={snapshot.ball_path.end.x}
                            cy={snapshot.ball_path.end.y}
                            r="1.2"
                            fill={snapshot.ball_path.intercepted ? "#fb7185" : "#f8fafc"}
                            stroke="#0f172a"
                            strokeWidth="0.35"
                            vectorEffect="non-scaling-stroke"
                        />
                    </svg>
                )}

                {teams.flatMap(team => team.players.map(player => (
                    <div
                        key={team.club + player.id}
                        title={player.name + " · " + player.position + " · " + (movementLabels[player.movement] || player.movement)}
                        className={`absolute z-10 flex items-center justify-center rounded-full border border-white shadow-md text-[8px] font-bold text-white ${team.club === match?.stats.home.name ? "bg-emerald-700" : "bg-sky-700"} ${movementColours[player.movement] || ""}`}
                        style={{
                            left: `calc(${player.x}% - 11px)`,
                            top: `calc(${player.y}% - 11px)`,
                            width: "22px",
                            height: "22px",
                            transition: "left 300ms linear, top 300ms linear"
                        }}
                    >
                        {player.position || "•"}
                    </div>
                )))}

                {snapshot?.ball && (
                    <div
                        title={`Ball · ${snapshot.ball_to || "In play"}`}
                        className="absolute z-20 rounded-full bg-white border-2 border-slate-900 shadow-lg"
                        style={{
                            left: `calc(${snapshot.ball.x}% - 5px)`,
                            top: `calc(${snapshot.ball.y}% - 5px)`,
                            width: "10px",
                            height: "10px",
                            transition: "left 250ms linear, top 250ms linear"
                        }}
                    />
                )}
            </div>

            <div className="flex flex-wrap gap-x-3 gap-y-1 text-[10px] text-gray-300">
                <span><span className="inline-block h-2 w-2 rounded-full bg-emerald-500 mr-1" />{match?.stats.home.name || "Home"}</span>
                <span><span className="inline-block h-2 w-2 rounded-full bg-sky-500 mr-1" />{match?.stats.away.name || "Away"}</span>
                <span><span className="inline-block h-2 w-2 rounded-full bg-white mr-1" />Ball</span>
                <span className="text-amber-200">Amber: carry</span>
                <span className="text-emerald-200">Green: support</span>
                <span className="text-rose-200">Red: press</span>
                <span className="text-violet-200">Violet: marking</span>
                <span className="text-sky-200">Blue: defensive line</span>
                <span className="text-gray-100">White: pass path</span>
                <span className="text-rose-200">Red path: interception</span>
            </div>

            <div className="grid grid-cols-2 gap-2 text-[11px]">
                {teams.map(team => (
                    <div key={team.club} className="rounded-md bg-g-dark-blue p-2 min-w-0">
                        <p className="font-semibold truncate">{team.club}</p>
                        <p className="text-gray-300">Attacking {team.attacks_right ? "→ right" : "← left"}</p>
                        <p className="text-gray-400 truncate">Plan: {team.tactical_instruction || "balanced"}</p>
                        <p className="text-gray-400">{team.players.length} players on pitch</p>
                    </div>
                ))}
            </div>

            <div className="rounded-md bg-g-dark-blue/80 p-2 text-xs">
                <p className="font-semibold">{snapshot?.ball_path?.intercepted ? `Intercepted by ${snapshot.ball_path.interceptor_name || "a defender"}` : snapshot?.ball_path ? `${snapshot.ball_path.pass_type} to receiver` : snapshot?.through_ball ? "Through ball in progress" : `Ball target: ${snapshot?.ball_to || "Open play"}`}</p>
                <p className="mt-1 text-gray-300">
                    {snapshot?.possession_club || "Possession unknown"} · {snapshot?.minute.toFixed(1)}'
                </p>
            </div>

            {minute >= 94 && (
                <div className="space-y-2">
                    <div className="flex items-center justify-between">
                        <button
                            className="rounded-full bg-g-black px-3 py-1.5 hover:bg-white hover:text-g-black disabled:opacity-40"
                            onClick={() => setIsPlaying(value => !value)}
                            disabled={snapshots.length < 2}
                        >
                            {isPlaying ? "Pause" : "Play replay"}
                        </button>
                        <span className="text-[10px] text-gray-400">
                            Snapshot {replayIndex + 1} / {snapshots.length}
                        </span>
                    </div>
                    <input
                        aria-label="Spatial replay position"
                        className="w-full accent-emerald-400"
                        type="range"
                        min="0"
                        max={snapshots.length - 1}
                        step="1"
                        value={replayIndex}
                        onChange={event => {
                            setIsPlaying(false);
                            setReplayIndex(Number(event.target.value));
                        }}
                    />
                    <div className="flex justify-between text-[10px] text-gray-400">
                        <span>Kick-off</span>
                        <span>{snapshots[snapshots.length - 1]?.minute.toFixed(1)}'</span>
                    </div>
                </div>
            )}
        </div>
    );
};

export default SpatialReplay;
