import React from "react";
import {
    Match,
    PlayerMatchStats,
    PlayerTacticalInstructions,
    Squad,
    TeamTactics,
} from "../../store/match";

interface Props {
    match?: Match;
    onChange: (match: Match) => void;
}

const DEFAULT_TACTICS: TeamTactics = {
    identity: "balanced",
    in_possession: {
        passing_directness: "mixed",
        tempo: "standard",
        attacking_width: "balanced",
        build_up: "mixed",
        chance_creation: "mixed",
        wide_support: "balanced",
    },
    out_of_possession: {
        pressing_intensity: "standard",
        defensive_line: "standard",
        defensive_width: "balanced",
        pressing_trigger: "standard",
        marking: "zonal",
        defensive_compactness: "standard",
        offside_trap: false,
        block: "mid",
    },
    transitions: {
        after_possession_lost: "regroup",
        after_possession_won: "hold_shape",
        goalkeeper_distribution: "mixed",
    },
    player_instructions: {},
};

const DEFAULT_PLAYER_INSTRUCTIONS: PlayerTacticalInstructions = {
    role: "none",
    pressing: "standard",
    attacking_movement: "balanced",
    defensive_duty: "balanced",
};

const roleOptions = (player: PlayerMatchStats): Array<[PlayerTacticalInstructions["role"], string]> => {
    const position = (player.match_position || player.position || "").toUpperCase();
    if (position === "GK") return [["none", "Standard Goalkeeper"], ["sweeper_keeper", "Sweeper Keeper"]];
    if (["CB", "LCB", "RCB"].includes(position)) {
        return [["none", "Standard Centre-Back"], ["ball_playing_defender", "Ball-Playing Defender"], ["no_nonsense_centre_back", "No-Nonsense Centre-Back"]];
    }
    if (["CM", "LCM", "RCM", "CDM", "LCDM", "RCDM", "CAM"].includes(position)) {
        return [["none", "Standard Midfielder"], ["deep_lying_playmaker", "Deep-Lying Playmaker"], ["box_to_box_midfielder", "Box-to-Box Midfielder"]];
    }
    if (["LW", "RW", "LM", "RM", "LAM", "RAM"].includes(position)) {
        return [["none", "Standard Wide Player"], ["inside_forward", "Inside Forward"]];
    }
    if (["ST", "LS", "RS"].includes(position)) {
        return [["none", "Standard Forward"], ["target_forward", "Target Forward"]];
    }
    return [["none", "Standard Role"]];
};

const activePlayers = (squad?: Squad): PlayerMatchStats[] => [
    ...(squad?.goalkeeper || []),
    ...(squad?.defence || []),
    ...(squad?.midfield || []),
    ...(squad?.attack || []),
].filter(player => !player.sub);

const SelectField: React.FC<{
    label: string;
    value: string;
    options: Array<[string, string]>;
    onChange: (value: string) => void;
}> = ({ label, value, options, onChange }) => (
    <label className="flex min-w-0 flex-col gap-1 text-[10px] text-gray-400">
        <span>{label}</span>
        <select
            value={value}
            onChange={event => onChange(event.target.value)}
            className="w-full rounded-md border border-white/15 bg-[#101820] px-2 py-1.5 text-[11px] text-white outline-none focus:border-emerald-400"
        >
            {options.map(([optionValue, optionLabel]) => (
                <option key={optionValue} value={optionValue}>{optionLabel}</option>
            ))}
        </select>
    </label>
);

const TeamEditor: React.FC<{
    club: string;
    squad: Squad;
    onInstructionChange: (playerId: string, next: PlayerTacticalInstructions) => void;
}> = ({ club, squad, onInstructionChange }) => {
    const tactics = squad.tactics || DEFAULT_TACTICS;
    const players = activePlayers(squad);

    return (
        <details className="rounded-lg border border-white/10 bg-black/20">
            <summary className="cursor-pointer list-none px-3 py-3 text-sm font-semibold text-white hover:text-emerald-300">
                {club} <span className="ml-2 text-[10px] font-normal text-gray-400">Individual player roles · {players.length} players</span>
            </summary>
            <div className="space-y-3 border-t border-white/10 p-3">
                {players.map(player => {
                    const playerId = String(player.id);
                    const instruction = {
                        ...DEFAULT_PLAYER_INSTRUCTIONS,
                        ...(tactics.player_instructions?.[playerId] || {}),
                    };
                    return (
                        <div key={playerId} className="grid grid-cols-1 gap-2 border-b border-white/10 pb-3 last:border-0 sm:grid-cols-[minmax(130px,1.2fr)_repeat(4,minmax(105px,1fr))] sm:items-end">
                            <div className="min-w-0">
                                <p className="truncate text-xs font-semibold text-white">{player.full_name}</p>
                                <p className="text-[10px] text-gray-500">{player.match_position || player.position}</p>
                            </div>
                            <SelectField
                                label="Specialist role"
                                value={instruction.role}
                                options={roleOptions(player)}
                                onChange={value => onInstructionChange(playerId, { ...instruction, role: value as PlayerTacticalInstructions["role"] })}
                            />
                            <SelectField
                                label="Pressing"
                                value={instruction.pressing}
                                options={[["standard", "Standard"], ["press_more", "Press More"], ["hold_position", "Hold Position"]]}
                                onChange={value => onInstructionChange(playerId, { ...instruction, pressing: value as PlayerTacticalInstructions["pressing"] })}
                            />
                            <SelectField
                                label="Attacking movement"
                                value={instruction.attacking_movement}
                                options={[["balanced", "Balanced"], ["stay_wide", "Stay Wide"], ["cut_inside", "Cut Inside"], ["get_forward", "Get Forward"], ["roam", "Roam"]]}
                                onChange={value => onInstructionChange(playerId, { ...instruction, attacking_movement: value as PlayerTacticalInstructions["attacking_movement"] })}
                            />
                            <SelectField
                                label="Defensive duty"
                                value={instruction.defensive_duty}
                                options={[["balanced", "Balanced"], ["stay_back", "Stay Back"], ["join_attack", "Join Attack"], ["mark_tighter", "Mark Tighter"]]}
                                onChange={value => onInstructionChange(playerId, { ...instruction, defensive_duty: value as PlayerTacticalInstructions["defensive_duty"] })}
                            />
                        </div>
                    );
                })}
            </div>
        </details>
    );
};

const TacticalSetup: React.FC<Props> = ({ match, onChange }) => {
    if (!match) return null;

    const updatePlayerInstruction = (
        side: "home" | "away",
        playerId: string,
        instruction: PlayerTacticalInstructions,
    ) => {
        const nextMatch: Match = {
            ...match,
            stats: {
                ...match.stats,
                [side]: {
                    ...match.stats[side],
                    squad: {
                        ...match.stats[side].squad,
                        tactics: {
                            ...DEFAULT_TACTICS,
                            ...(match.stats[side].squad.tactics || {}),
                            player_instructions: {
                                ...(match.stats[side].squad.tactics?.player_instructions || {}),
                                [playerId]: instruction,
                            },
                        },
                    },
                },
            },
        };
        onChange(nextMatch);
    };

    return (
        <details className="rounded-lg border border-emerald-400/20 bg-[#101820]/95 text-left">
            <summary className="flex cursor-pointer list-none items-center justify-between px-4 py-3 text-sm font-semibold text-white hover:text-emerald-300">
                <span>Pre-match tactical setup</span>
                <span className="text-[10px] font-normal text-gray-400">Assign player roles & instructions</span>
            </summary>
            <div className="space-y-3 border-t border-white/10 p-3">
                <p className="text-[11px] text-gray-400">
                    Changes are applied to this match only. Choose a player role and individual instructions before kickoff.
                </p>
                <TeamEditor
                    club={match.stats.home.name}
                    squad={match.stats.home.squad}
                    onInstructionChange={(id, instruction) => updatePlayerInstruction("home", id, instruction)}
                />
                <TeamEditor
                    club={match.stats.away.name}
                    squad={match.stats.away.squad}
                    onInstructionChange={(id, instruction) => updatePlayerInstruction("away", id, instruction)}
                />
            </div>
        </details>
    );
};

export default TacticalSetup;
