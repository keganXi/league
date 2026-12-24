import React, { useMemo } from "react";
import { Match, SpatialPlayerSnapshot, SpatialSnapshot } from "../../store/match";

type Props = { match?: Match; minute: number };
type VisualStage = "formation" | "build-up" | "progression" | "attack" | "outcome";

const clamp = (value: number) => Math.max(0, Math.min(100, value));

const stageForSnapshot = (snapshot: SpatialSnapshot): VisualStage => {
    const action = String(snapshot.last_action?.type || "").toLowerCase();
    const shot = (snapshot.shot_events || []).some(
        event => Math.abs(Number(event.minute || 0) - Number(snapshot.minute || 0)) <= 1
    );
    if (shot || action.includes("shot") || action.includes("intercept")) return "outcome";

    const carrierId = snapshot.ball_state?.carrier_id;
    if (!snapshot.possession_club || carrierId == null) return "formation";

    const possessionTeam = snapshot.teams.find(team => team.club === snapshot.possession_club);
    const ball = snapshot.ball_state || snapshot.ball;
    if (!possessionTeam || !ball) return "formation";

    const attackingProgress = possessionTeam.attacks_right
        ? Number(ball.x)
        : 100 - Number(ball.x);
    if (attackingProgress >= 68) return "attack";
    if (attackingProgress >= 38) return "progression";
    return "build-up";
};

const stageLabel: Record<VisualStage, string> = {
    formation: "Team shape",
    "build-up": "Build-up",
    progression: "Progression",
    attack: "Attacking phase",
    outcome: "Match outcome",
};

/**
 * The engine still calculates its full spatial state on the backend.
 * The spectator view deliberately holds one representative snapshot for each
 * phase, then advances when play enters a new phase instead of interpolating
 * every intermediate coordinate update.
 */
const snapshotAtMinute = (match: Match | undefined, minute: number): {
    snapshot: SpatialSnapshot | null;
    stage: VisualStage;
} => {
    if (!match) return { snapshot: null, stage: "formation" };
    const history = (match.spatial_snapshots || [])
        .filter((snapshot): snapshot is SpatialSnapshot => !!snapshot && Array.isArray(snapshot.teams))
        .sort((a, b) => Number(a.minute || 0) - Number(b.minute || 0));
    const latest = match.spatial_state && Array.isArray(match.spatial_state.teams)
        ? match.spatial_state
        : null;
    const snapshots = [...history];
    if (latest && (!snapshots.length || Number(latest.minute || 0) > Number(snapshots[snapshots.length - 1].minute || 0))) {
        snapshots.push(latest);
    }
    if (!snapshots.length) return { snapshot: null, stage: "formation" };

    let currentIndex = snapshots.findIndex(snapshot => Number(snapshot.minute || 0) > minute);
    currentIndex = currentIndex < 0 ? snapshots.length - 1 : Math.max(0, currentIndex - 1);
    const currentStage = stageForSnapshot(snapshots[currentIndex]);

    // Keep the first meaningful frame in the current phase. This gives the
    // spectator a readable tactical beat rather than a stream of tiny updates.
    let stageStart = currentIndex;
    while (stageStart > 0 && stageForSnapshot(snapshots[stageStart - 1]) === currentStage) {
        stageStart -= 1;
    }
    return { snapshot: snapshots[stageStart], stage: currentStage };
};

const LiveSpatialPitch: React.FC<Props> = ({ match, minute }) => {
    const { snapshot, stage } = useMemo(
        () => snapshotAtMinute(match, minute),
        [match, minute]
    );
    if (!snapshot?.teams?.length) return null;

    const homeName = String(match?.stats?.home?.name || "");
    const orderedTeams = [...snapshot.teams].sort((a, b) => {
        if (a.club === homeName) return -1;
        if (b.club === homeName) return 1;
        return 0;
    });
    const allPlayers = orderedTeams.flatMap(team => team.players || []);
    if (!allPlayers.length) return null;

    const ball = snapshot.ball_state || snapshot.ball;
    const ballX = ball ? clamp(Number(ball.x)) * 10 : null;
    const ballY = ball ? clamp(Number(ball.y)) * 6.5 : null;

    return (
        <section className="mx-auto w-full max-w-5xl px-2 sm:px-4" aria-label="Live staged match pitch">
            <div className="mb-2 flex flex-wrap items-center justify-between gap-3 text-xs text-white/55">
                <span className="font-semibold uppercase tracking-[0.16em]">Live match · tactical view</span>
                <span>{Math.round(Number(snapshot.minute ?? minute))}′ · {snapshot.possession_club || "Possession contested"}</span>
            </div>
            <div className="mb-2 flex items-center gap-2 text-[11px]">
                <span className="rounded-full border border-emerald-300/30 bg-emerald-300/10 px-2.5 py-1 font-semibold text-emerald-100">
                    {stageLabel[stage]}
                </span>
                <span className="text-white/40">Players reposition at key phases of play</span>
            </div>
            <div className="overflow-hidden rounded-xl border border-white/15 bg-[#173b2b] shadow-xl">
                <svg viewBox="0 0 1000 650" role="img" aria-label={`${stageLabel[stage]}: ${allPlayers.length} players on the pitch`} className="block h-auto w-full">
                    <rect x="0" y="0" width="1000" height="650" fill="#24613f" />
                    {Array.from({ length: 10 }, (_, i) => <rect key={i} x={i * 100} y="0" width="100" height="650" fill={i % 2 === 0 ? "#ffffff" : "#000000"} opacity="0.025" />)}
                    <g fill="none" stroke="#e8f3e9" strokeWidth="3" opacity="0.8">
                        <rect x="18" y="18" width="964" height="614" rx="2" />
                        <line x1="500" y1="18" x2="500" y2="632" />
                        <circle cx="500" cy="325" r="82" />
                        <circle cx="500" cy="325" r="4" fill="#e8f3e9" />
                        <rect x="18" y="190" width="150" height="270" />
                        <rect x="18" y="250" width="58" height="150" />
                        <rect x="832" y="190" width="150" height="270" />
                        <rect x="924" y="250" width="58" height="150" />
                        <path d="M168 265 A82 82 0 0 1 168 385" />
                        <path d="M832 265 A82 82 0 0 0 832 385" />
                        <path d="M18 295 L5 295 L5 355 L18 355" />
                        <path d="M982 295 L995 295 L995 355 L982 355" />
                    </g>
                    {orderedTeams.map((team, teamIndex) => {
                        const home = team.club === homeName || (teamIndex === 0 && !homeName);
                        const fill = home ? "#f8fafc" : "#facc15";
                        const stroke = home ? "#1e293b" : "#713f12";
                        return (team.players || []).map((player: SpatialPlayerSnapshot) => {
                            const x = clamp(Number(player.x)) * 10;
                            const y = clamp(Number(player.y)) * 6.5;
                            const hasBall = String(snapshot.ball_state?.carrier_id || "") === String(player.id);
                            return (
                                <g key={`${team.club}-${player.id}`} style={{ transition: "transform 520ms ease-in-out" }} transform={`translate(${x}, ${y})`}>
                                    {hasBall && <circle r="18" fill="#fbbf24" opacity="0.22" />}
                                    <circle r="13" fill={fill} stroke={stroke} strokeWidth="2.5" />
                                    <text y="4" textAnchor="middle" fontSize="10" fontWeight="800" fill={stroke}>{String(player.position || "").slice(0, 3)}</text>
                                    <text y="27" textAnchor="middle" fontSize="11" fontWeight="600" fill="#ffffff" stroke="#10251a" strokeWidth="3" paintOrder="stroke">{player.name?.split(" ").slice(-1)[0] || "Player"}</text>
                                </g>
                            );
                        });
                    })}
                    {ballX !== null && ballY !== null && (
                        <g transform={`translate(${ballX}, ${ballY})`} style={{ transition: "transform 420ms ease-in-out" }}>
                            <circle r="10" fill="#ffffff" stroke="#111827" strokeWidth="2" />
                            <path d="M-4 -4 L4 4 M4 -4 L-4 4" stroke="#111827" strokeWidth="1.5" />
                        </g>
                    )}
                </svg>
            </div>
            <div className="mt-2 flex flex-wrap items-center justify-center gap-4 text-[11px] text-white/55">
                <span className="flex items-center gap-1.5"><span className="h-2.5 w-2.5 rounded-full border border-slate-700 bg-slate-100" /> {orderedTeams[0]?.club || "Home"}</span>
                <span className="flex items-center gap-1.5"><span className="h-2.5 w-2.5 rounded-full border border-amber-900 bg-yellow-400" /> {orderedTeams[1]?.club || "Away"}</span>
                <span className="flex items-center gap-1.5"><span className="h-2 w-2 rounded-full bg-white ring-1 ring-slate-500" /> Ball</span>
            </div>
        </section>
    );
};

export default LiveSpatialPitch;
