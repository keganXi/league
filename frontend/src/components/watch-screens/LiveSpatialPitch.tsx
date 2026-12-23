import React, { useMemo } from "react";
import { Match, SpatialPlayerSnapshot, SpatialSnapshot } from "../../store/match";

type Props = { match?: Match; minute: number };

const clamp = (value: number) => Math.max(0, Math.min(100, value));
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

const snapshotAtMinute = (match: Match | undefined, minute: number): SpatialSnapshot | null => {
    if (!match) return null;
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
    if (!snapshots.length && latest) snapshots.push(latest);
    if (!snapshots.length) return null;

    let before = snapshots[0];
    let after = snapshots[snapshots.length - 1];
    for (const snapshot of snapshots) {
        if (Number(snapshot.minute || 0) <= minute) before = snapshot;
        if (Number(snapshot.minute || 0) >= minute) {
            after = snapshot;
            break;
        }
    }
    if (before === after) return before;

    const span = Number(after.minute || 0) - Number(before.minute || 0);
    const progress = span > 0 ? Math.max(0, Math.min(1, (minute - Number(before.minute || 0)) / span)) : 1;
    const afterTeams = new Map(after.teams.map(team => [team.club, team]));
    const teams = before.teams.map(team => {
        const nextTeam = afterTeams.get(team.club);
        if (!nextTeam) return team;
        const nextPlayers = new Map(nextTeam.players.map(player => [String(player.id), player]));
        return {
            ...team,
            players: team.players.map(player => {
                const next = nextPlayers.get(String(player.id));
                if (!next) return player;
                return { ...player, x: lerp(Number(player.x), Number(next.x), progress), y: lerp(Number(player.y), Number(next.y), progress) };
            })
        };
    });
    const ball = before.ball && after.ball
        ? { x: lerp(before.ball.x, after.ball.x, progress), y: lerp(before.ball.y, after.ball.y, progress) }
        : before.ball || after.ball;
    const ballState = before.ball_state && after.ball_state
        ? { ...before.ball_state, x: lerp(before.ball_state.x, after.ball_state.x, progress), y: lerp(before.ball_state.y, after.ball_state.y, progress) }
        : before.ball_state || after.ball_state;
    return { ...before, teams, ball, ball_state: ballState };
};

const LiveSpatialPitch: React.FC<Props> = ({ match, minute }) => {
    const snapshot = useMemo(() => snapshotAtMinute(match, minute), [match, minute]);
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
        <section className="mx-auto w-full max-w-5xl px-2 sm:px-4" aria-label="Live spatial match pitch">
            <div className="mb-2 flex items-center justify-between gap-3 text-xs text-white/55">
                <span className="font-semibold uppercase tracking-[0.16em]">Live match · spatial view</span>
                <span>{Math.round(Number(snapshot.minute ?? minute))}′ · {snapshot.possession_club || "Possession contested"}</span>
            </div>
            <div className="overflow-hidden rounded-xl border border-white/15 bg-[#173b2b] shadow-xl">
                <svg viewBox="0 0 1000 650" role="img" aria-label={`Live pitch showing ${allPlayers.length} players and the ball`} className="block h-auto w-full">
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
                                <g key={`${team.club}-${player.id}`} style={{ transition: "transform 180ms linear" }} transform={`translate(${x}, ${y})`}>
                                    {hasBall && <circle r="18" fill="#fbbf24" opacity="0.22" />}
                                    <circle r="13" fill={fill} stroke={stroke} strokeWidth="2.5" />
                                    <text y="4" textAnchor="middle" fontSize="10" fontWeight="800" fill={stroke}>{String(player.position || "").slice(0, 3)}</text>
                                    <text y="27" textAnchor="middle" fontSize="11" fontWeight="600" fill="#ffffff" stroke="#10251a" strokeWidth="3" paintOrder="stroke">{player.name?.split(" ").slice(-1)[0] || "Player"}</text>
                                </g>
                            );
                        });
                    })}
                    {ballX !== null && ballY !== null && (
                        <g transform={`translate(${ballX}, ${ballY})`}>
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
