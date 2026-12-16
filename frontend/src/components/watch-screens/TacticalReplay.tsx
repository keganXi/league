import React, { useEffect, useMemo, useState } from "react";
import { Match, TacticalSnapshot } from "../../store/match";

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
        }, 650);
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

    const teams = useMemo(() => {
        const clubs = [match?.stats.home.name || "Home", match?.stats.away.name || "Away"];
        return clubs.map((club, index) => {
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
                return { id: String(player.id), name: player.full_name, position: player.match_position, group, x, y };
            });
            // Never use the final post-match squad as a live fallback: it
            // already contains players who entered later as substitutes.
            // The backend records a kickoff snapshot at minute 0 for both teams.
            const rawPlayers = current?.players || (snapshots.length ? [] : fallbackPlayers);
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
                    player_count: uniquePlayers.length
                }
            };
        });
    }, [match, replayMinute, snapshots]);

    return (
        <div className="px-3 space-y-3 text-white">
            <div className="flex justify-between items-center text-xs">
                <div>
                    <p className="font-semibold text-sm">Tactical shape</p>
                    <p className="text-gray-400">Live tactical state · {replayMinute.toFixed(0)}'</p>
                </div>
                {minute >= 94 && (
                    <button
                        className="rounded-full bg-g-black px-3 py-1.5 hover:bg-white hover:text-g-black duration-200"
                        onClick={() => setIsPlaying(value => !value)}
                    >
                        {isPlaying ? "Pause replay" : "Play replay"}
                    </button>
                )}
            </div>

            <div className="relative w-full overflow-hidden rounded-lg border border-white/20"
                style={{ height: "clamp(210px, 29vh, 300px)", background: "linear-gradient(90deg, #17643d, #1c7546, #17643d)" }}>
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
                    const x = team.isHome ? shapedX : 100 - shapedX;
                    const substitutionJustHappened = latestSubstitution
                        && replayMinute - latestSubstitution.min <= 0.5
                        && latestSubstitution.manager_event?.player_on === player.name;
                    return (
                        <div
                            key={team.club + player.id}
                            title={player.name + " · " + player.position}
                            className={`absolute z-10 flex items-center justify-center rounded-full border-2 border-white shadow-lg text-[8px] font-bold text-white ${team.isHome ? "bg-emerald-700" : "bg-sky-700"} ${substitutionJustHappened ? "ring-4 ring-emerald-300 scale-125" : ""}`}
                            style={{
                                left: `calc(${x}% - 10px)`,
                                top: `calc(${player.y}% - 10px)`,
                                width: "20px",
                                height: "20px",
                                transition: "left 650ms ease, top 650ms ease, transform 250ms ease"
                            }}
                        >
                            {player.position || "•"}
                        </div>
                    );
                }))}
            </div>

            <div className="grid grid-cols-2 gap-2 text-[11px]">
                {teams.map(team => {
                    const formation = team.snapshot.formation;
                    const formationLabel = ({ "433": "4-3-3", "442": "4-4-2", "4231": "4-2-3-1" } as Record<string, string>)[formation] || formation || "—";
                    return (
                    <div key={team.club} className="rounded-md bg-g-dark-blue p-2">
                        <p className="font-semibold truncate">{team.club}</p>
                        <p className="text-gray-400 truncate">{team.snapshot.manager_name || "Manager"}</p>
                        <p className="text-gray-300">Formation: {formationLabel}</p>
                        <p className="text-gray-300 capitalize truncate">Approach: {(team.snapshot.instruction || "balanced").replaceAll("_", " ")}</p>
                        <p className={team.snapshot.player_count === 11 ? "text-emerald-300" : "text-amber-300"}>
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
