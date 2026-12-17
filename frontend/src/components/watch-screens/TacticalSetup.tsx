import React from "react";
import { Match, Squad } from "../../store/match";

interface Props {
    match?: Match;
}

const ROLE_LABELS: Record<string, string> = {
    ball_playing_defender: "Ball-Playing Defender",
    no_nonsense_centre_back: "No-Nonsense Centre-Back",
    deep_lying_playmaker: "Deep-Lying Playmaker",
    box_to_box_midfielder: "Box-to-Box Midfielder",
    inside_forward: "Inside Forward",
    target_forward: "Target Forward",
    sweeper_keeper: "Sweeper Keeper",
    attacking_fullback: "Attacking / Overlapping Fullback",
    underlapping_fullback: "Underlapping Fullback",
    inverted_fullback: "Inverted Fullback",
    defensive_fullback: "Defensive Fullback",
};

const ROLE_REASONS: Record<string, string> = {
    ball_playing_defender: "Passing, vision and ball control help start attacks from defence.",
    no_nonsense_centre_back: "Defensive positioning, tackling and physical strength suit a defensive-first role.",
    deep_lying_playmaker: "Passing range, vision and control make them a natural deep distributor.",
    box_to_box_midfielder: "Stamina, work rate and all-round ability support both boxes.",
    inside_forward: "Dribbling, pace and finishing make them dangerous when cutting inside.",
    target_forward: "Strength, heading and finishing provide a focal point in attack.",
    sweeper_keeper: "Goalkeeping ability combined with distribution and speed supports a higher defensive line.",
    attacking_fullback: "Pace, stamina and crossing make them the primary overlapping outlet on the flank.",
    underlapping_fullback: "Dribbling, passing and movement help them attack the inside channel beyond the winger.",
    inverted_fullback: "Passing, vision and control suit stepping into midfield to help secure possession.",
    defensive_fullback: "Defensive positioning, tackling and interceptions make them the balancing fullback who protects the back line.",
};

const TeamRoles: React.FC<{ club: string; squad: Squad }> = ({ club, squad }) => {
    const players = [
        ...(squad.goalkeeper || []), ...(squad.defence || []),
        ...(squad.midfield || []), ...(squad.attack || []),
    ].filter(player => !player.sub);
    const assigned = players.map(player => {
        const instructions = squad.tactics?.player_instructions?.[String(player.id)];
        return {
            player,
            role: instructions?.role || "none",
            inPosition: instructions?.in_possession_position || player.match_position || player.position,
            outPosition: instructions?.out_of_possession_position || player.match_position || player.position,
        };
    });

    return (
        <details className="rounded-lg border border-white/10 bg-black/20">
            <summary className="cursor-pointer list-none px-3 py-3 text-sm font-semibold text-white hover:text-emerald-300">
                {club}
                <span className="ml-2 text-[10px] font-normal text-gray-400">
                    {assigned.filter(item => item.role !== "none").length} specialist roles · phase-specific positioning
                </span>
            </summary>
            <div className="space-y-2 border-t border-white/10 p-3">
                {assigned.length ? assigned.map(({ player, role, inPosition, outPosition }) => (
                    <div key={player.id} className="flex items-start justify-between gap-3 border-b border-white/5 pb-2 last:border-0">
                        <div className="min-w-0">
                            <p className="truncate text-xs font-semibold text-white">{player.full_name}</p>
                            <p className="text-[10px] text-gray-500">Starting slot: {player.match_position || player.position}</p>
                            <div className="mt-1 flex flex-wrap gap-x-3 gap-y-1 text-[10px]">
                                <span className="text-emerald-200">In possession: {inPosition}</span>
                                <span className="text-violet-200">Out of possession: {outPosition}</span>
                            </div>
                            <p className="mt-1 text-[10px] text-gray-400">{ROLE_REASONS[role] || "Standard positional responsibility."}</p>
                        </div>
                        <span className="shrink-0 rounded-md border border-emerald-400/20 bg-emerald-400/10 px-2 py-1 text-[10px] text-emerald-200">
                            {ROLE_LABELS[role] || "Standard"}
                        </span>
                    </div>
                )) : (
                    <p className="text-[11px] text-gray-400">
                        The manager has kept the starting XI in standard roles. Specialist roles are only assigned when the players' attributes justify them.
                    </p>
                )}
            </div>
        </details>
    );
};

const TacticalSetup: React.FC<Props> = ({ match }) => {
    if (!match) return null;
    return (
        <section className="rounded-lg border border-emerald-400/20 bg-[#101820]/95 p-3 text-left">
            <div className="mb-3">
                <h2 className="text-sm font-semibold text-white">Manager's pre-match decisions</h2>
                <p className="mt-1 text-[11px] text-gray-400">
                    Roles are selected automatically from manager expertise, player attributes and tactical suitability. No manual assignments.
                </p>
            </div>
            <div className="space-y-2">
                <TeamRoles club={match.stats.home.name} squad={match.stats.home.squad} />
                <TeamRoles club={match.stats.away.name} squad={match.stats.away.squad} />
            </div>
        </section>
    );
};

export default TacticalSetup;
