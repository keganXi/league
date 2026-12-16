import React, { useEffect, useMemo, useState } from "react";
import { GoalHighlight, Match, SpatialSnapshot } from "../../store/match";

interface Props {
    match?: Match;
    highlight: GoalHighlight;
}

const GoalSpatialReplay: React.FC<Props> = ({ match, highlight }) => {
    const frames = useMemo(() => {
        const all = match?.spatial_snapshots || [];
        const range = highlight.spatial_replay;
        if (!range || !all.length) return [];
        const start = Math.max(0, Math.min(all.length - 1, range.start_index));
        const end = Math.max(start, Math.min(all.length - 1, range.end_index));
        return all.slice(start, end + 1);
    }, [match, highlight]);

    const [frameIndex, setFrameIndex] = useState(0);
    const [playing, setPlaying] = useState(true);

    useEffect(() => {
        setFrameIndex(0);
        setPlaying(true);
    }, [highlight.minute, highlight.scorer?.id]);

    useEffect(() => {
        if (!playing || frames.length < 1) return;
        const timer = window.setInterval(() => {
            setFrameIndex(current => Math.min(frames.length, current + 1));
        }, 480);
        return () => window.clearInterval(timer);
    }, [playing, frames.length]);

    useEffect(() => {
        if (frames.length > 0 && frameIndex >= frames.length) setPlaying(false);
    }, [frameIndex, frames.length]);

    const snapshot: SpatialSnapshot | undefined = frames[
        Math.min(frameIndex, Math.max(0, frames.length - 1))
    ];
    const scoringTeam = snapshot?.teams?.find(team => team.club === highlight.scorer?.club);
    const attacksRight = scoringTeam?.attacks_right !== false;
    const goalReached = frames.length > 0 && frameIndex >= frames.length;
    const ball = goalReached
        ? { x: attacksRight ? 98 : 2, y: 50 }
        : snapshot?.ball;

    const replay = () => {
        setFrameIndex(0);
        setPlaying(true);
    };

    if (!frames.length || !snapshot) {
        return (
            <div className="rounded-lg border border-white/10 bg-black/20 p-4 text-center">
                <p className="text-xs font-semibold text-white">Spatial replay unavailable</p>
                <p className="mt-1 text-[10px] text-slate-400">This goal does not have a recorded pitch-position sequence.</p>
            </div>
        );
    }

    return (
        <div className="space-y-2">
            <div className="relative w-full overflow-hidden rounded-lg border border-white/20"
                style={{ height: "clamp(190px, 30vw, 270px)", background: "repeating-linear-gradient(90deg, #17643d 0%, #17643d 10%, #1d7548 10%, #1d7548 20%)" }}>
                <div className="absolute inset-2 border border-white/60 rounded-sm pointer-events-none" />
                <div className="absolute top-2 bottom-2 left-1/2 border-l border-white/60 pointer-events-none" />
                <div className="absolute rounded-full border border-white/60 pointer-events-none"
                    style={{ width: "72px", height: "72px", left: "calc(50% - 36px)", top: "calc(50% - 36px)" }} />
                <div className="absolute border border-white/60 pointer-events-none"
                    style={{ left: "2%", top: "27%", width: "13%", height: "46%" }} />
                <div className="absolute border border-white/60 pointer-events-none"
                    style={{ right: "2%", top: "27%", width: "13%", height: "46%" }} />
                <div className="absolute border border-white/60 pointer-events-none"
                    style={{ left: "2%", top: "39%", width: "5%", height: "22%" }} />
                <div className="absolute border border-white/60 pointer-events-none"
                    style={{ right: "2%", top: "39%", width: "5%", height: "22%" }} />

                {snapshot.ball_path && !goalReached && (
                    <svg className="absolute inset-0 h-full w-full pointer-events-none" viewBox="0 0 100 100" preserveAspectRatio="none">
                        <line
                            x1={snapshot.ball_path.start.x}
                            y1={snapshot.ball_path.start.y}
                            x2={snapshot.ball_path.end.x}
                            y2={snapshot.ball_path.end.y}
                            stroke="#ffffff"
                            strokeWidth="0.9"
                            strokeDasharray="2 1.5"
                            strokeOpacity="0.95"
                        />
                    </svg>
                )}

                {snapshot.teams.flatMap(team => team.players.map(player => {
                    const home = team.club === match?.stats.home.name;
                    return (
                        <div
                            key={team.club + player.id}
                            title={player.name + " · " + player.position}
                            className={`absolute z-10 flex h-5 w-5 items-center justify-center rounded-full border-2 border-white text-[7px] font-bold text-slate-950 shadow-lg ${home ? "bg-amber-400" : "bg-violet-400"}`}
                            style={{
                                left: `calc(${player.x}% - 10px)`,
                                top: `calc(${player.y}% - 10px)`,
                                transition: "left 430ms ease, top 430ms ease"
                            }}
                        >
                            {player.position || "•"}
                        </div>
                    );
                }))}

                {ball && (
                    <div
                        aria-label="Football"
                        className="absolute z-20 h-[9px] w-[9px] -translate-x-1/2 -translate-y-1/2 rounded-full border border-slate-900 bg-white shadow-[0_0_4px_rgba(255,255,255,0.9)]"
                        style={{ left: String(ball.x) + "%", top: String(ball.y) + "%", transition: "left 430ms ease, top 430ms ease" }}
                    />
                )}
                {goalReached && (
                    <div className="absolute inset-0 z-30 flex items-center justify-center bg-black/20">
                        <div className="rounded-xl border border-violet-300/50 bg-violet-950/80 px-8 py-4 text-center shadow-2xl">
                            <p className="text-2xl font-black tracking-widest text-violet-200">GOAL!</p>
                            <p className="mt-1 text-xs font-semibold text-white">{highlight.scorer?.full_name}</p>
                        </div>
                    </div>
                )}
            </div>
            <div className="flex items-center justify-between gap-3 text-[10px] text-slate-300">
                <span>{highlight.scorer?.club} · {Math.floor(highlight.minute)}'</span>
                <span>{goalReached ? "Goal scored" : `Build-up · ${frameIndex + 1}/${frames.length}`}</span>
                <button type="button" onClick={replay} className="rounded-full border border-violet-300/30 px-3 py-1 font-semibold text-violet-200 hover:bg-violet-300/10">
                    Replay
                </button>
                <button type="button" onClick={() => setPlaying(value => !value)} className="rounded-full border border-white/15 px-3 py-1 hover:bg-white/10">
                    {playing ? "Pause" : goalReached ? "Finished" : "Play"}
                </button>
            </div>
            <div className="h-1 overflow-hidden rounded-full bg-white/10">
                <div className="h-full bg-violet-300 transition-all duration-300" style={{ width: String(goalReached ? 100 : (frameIndex / (frames.length || 1)) * 100) + "%" }} />
            </div>
        </div>
    );
};

export default GoalSpatialReplay;
