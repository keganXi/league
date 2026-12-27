import { Form, Player, PlayerStyleBadge } from "./player"



interface TotalAndCompletion {
    total: number ,
    completion: number
}



export interface PlayerMatchStats{
    id: number,
    slug: string,
    full_name: string,
    image: string,
    age: number,
    dob: number
    height: number,
    strong_foot: string,
    morale: string,
    position: string,
    xg: number,
    career_goals: number,
    career_assists: number,
    career_apps: number,
    squad_status: string,
    gk: number,
    passing: number,
    vision: number,
    positioning: number,
    stamina: number,
    dribbling: number,
    shooting: number,
    finishing: number,
    interceptions: number,
    tackling: number,
    speed: number,
    crossing: number,
    physicality: number,
    value: number,
    transfer_status: string,
    awards: [],
    form: Array<Form>,
    form_stat: number,
    saves_stat: number,
    match_position: string,
    shots_stat: number,
    shots_on_target_stat: number,
    xg_stat: number,
    xa_stat: number,
    dribbles_stat: number,
    dribble_completion: number,
    progressive_carries_stat: number,
    progressive_passes_stat: number,
    interceptions_stat: number,
    tackles_stat: number,
    goals_stat: number, 
    assists_stat: number,
    crosses_stat: number, 
    cross_completion: number, 
    passes_stat: number,
    pass_completion: number, 
    chance_creation: number, 
    chance_creation_completion: number, 
    sub: boolean,
    minutes_played: number,
    style_badges?: PlayerStyleBadge[],
}



export interface SubChanges {
    on: string,
    off: string,
    minute: number
}



export type SpecialistRole =
    | "none"
    | "ball_playing_defender"
    | "no_nonsense_centre_back"
    | "deep_lying_playmaker"
    | "box_to_box_midfielder"
    | "inside_forward"
    | "target_forward"
    | "sweeper_keeper"
    | "attacking_fullback"
    | "underlapping_fullback"
    | "inverted_fullback"
    | "defensive_fullback";

export interface PlayerTacticalInstructions {
    role: SpecialistRole;
    pressing: "standard" | "press_more" | "hold_position";
    attacking_movement: "balanced" | "stay_wide" | "cut_inside" | "get_forward" | "roam";
    defensive_duty: "balanced" | "stay_back" | "join_attack" | "mark_tighter";
}

export interface TeamTactics {
    identity: "balanced" | "gegenpress" | "possession" | "counter_attack" | "explosive_counter" | "park_the_bus" | "positional_play" | "direct_play";
    in_possession: {
        passing_directness: "short" | "mixed" | "direct";
        tempo: "slow" | "standard" | "fast";
        attacking_width: "narrow" | "balanced" | "wide";
        build_up: "play_out" | "mixed" | "long_kick";
        chance_creation: "work_ball_into_box" | "mixed" | "early_crosses" | "shoot_on_sight";
        wide_support: "overlap" | "underlap" | "balanced" | "none";
    };
    out_of_possession: {
        pressing_intensity: "low" | "standard" | "high" | "maximum";
        defensive_line: "deep" | "standard" | "high";
        defensive_width: "narrow" | "balanced" | "wide";
        pressing_trigger: "standard" | "back_pass" | "poor_touch" | "wide_area" | "goalkeeper";
        marking: "zonal" | "man_to_man";
        defensive_compactness: "narrow" | "standard" | "wide";
        offside_trap: boolean;
        block: "low" | "mid" | "high";
    };
    transitions: {
        after_possession_lost: "counter_press" | "regroup";
        after_possession_won: "counter" | "explosive_counter" | "hold_shape";
        goalkeeper_distribution: "short" | "mixed" | "long";
    };
    player_instructions: Record<string, PlayerTacticalInstructions>;
}

export interface Squad {
    attack: Array<PlayerMatchStats>,
    midfield: Array<PlayerMatchStats>, 
    defence: Array<PlayerMatchStats>,
    goalkeeper: Array<PlayerMatchStats>,
    subs: Array<PlayerMatchStats>,
    sub_changes: Array<SubChanges>,
    tactics?: TeamTactics
}



export interface Stats {
    name: string,
    image: string,
    squad: Squad,
    passes: TotalAndCompletion,
    crosses: TotalAndCompletion,
    chance_creation: TotalAndCompletion,
    shots: number,
    corners?: number,
    corners_against?: number,
    xg: number,
    xa: number,
    assists: [],
    scorers: []
}



export interface HomeAndAway {
    home: Stats,
    away: Stats,
}



export interface TacticalPlayerSnapshot {
    id: string,
    name: string,
    position: string,
    group: string,
    role?: string,
    x: number,
    y: number
}

export interface TacticalSnapshot {
    minute?: number,
    club: string,
    manager_name: string,
    formation: string,
    instruction: string,
    defensive_shape: string,
    players: Array<TacticalPlayerSnapshot>
}

export interface ManagerEvent {
    manager_name: string,
    manager_image: string,
    club: string,
    title: string,
    description: string,
    reason_type: "fatigue" | "tactical",
    event_type?: "TACTICAL_INSTRUCTION" | "SUBSTITUTION" | "POSITION_CHANGE" | "DEFENSIVE_SHAPE" | "FORMATION_CHANGE",
    player_on?: string,
    player_off?: string,
    instruction?: "attacking" | "creative" | "protect_lead" | "central_play" | "wide_play" | "balanced" | "high_press_and_high_line" | "compact_low_block" | "more_aggressive_pressing" | "balanced_defensive_block"
    tactical_snapshot?: TacticalSnapshot
}

export interface GoalHighlightPlayer {
    id: string;
    full_name: string;
    image?: string;
    club: string;
    position?: string;
}

export interface GoalHighlightAction {
    minute: number;
    commentary: string;
    player: GoalHighlightPlayer;
}

export interface GoalHighlight {
    minute: number;
    scorer: GoalHighlightPlayer;
    assist?: GoalHighlightPlayer | null;
    actions: GoalHighlightAction[];
    spatial_replay?: { start_index: number; end_index: number } | null;
}

export interface Timeline {
    commentary: string ,
    min: number,
    home_score: number,
    away_score: number,
    player?: PlayerMatchStats | null,
    manager_event?: ManagerEvent,
    goal_highlight?: GoalHighlight
}



export interface Scoreboard {
    home_score: number,
    away_score: number
}



export interface SpatialPlayerSnapshot {
    id: string,
    name: string,
    position: string,
    group: string,
    role?: string,
    x: number,
    y: number,
    movement?: string,
    interceptions?: number
}

export interface SpatialTeamSnapshot {
    club: string,
    attacks_right?: boolean,
    tactical_instruction?: string,
    transition?: string | null,
    goalkeeper_distribution?: string,
    defensive_shape?: {
        marking?: string,
        compactness?: string,
        offside_trap?: boolean
    },
    players: Array<SpatialPlayerSnapshot>
}

export interface SpatialSnapshot {
    minute: number,
    possession_club?: string | null,
    pending_restart?: { type: "corner" | "goal_kick" | "throw_in"; club: string; side?: "left" | "right" | null; x: number; y: number } | null,
    transition?: string | null,
    ball_to?: string | null,
    ball?: { x: number, y: number },
    ball_state?: { x: number, y: number, vx?: number, vy?: number, mode?: string, carrier_id?: string | null },
    ball_path?: {
        start: { x: number, y: number },
        end: { x: number, y: number },
        receiver_id?: string,
        passer_id?: string,
        pass_type?: string,
        intercepted?: boolean,
        completed?: boolean
    } | null,
    shot_events?: Array<{
        player_id: string;
        player_name?: string;
        minute: number;
        x: number;
        y: number;
        goal_x: number;
        goal_y: number;
        outcome: string;
        on_target: boolean;
    }>,
    last_action?: {
        type: "pass_completed" | "pass_intercepted" | string,
        player_id?: string,
        player_name?: string,
        target_player_id?: string,
        target_player_name?: string,
        minute?: number
    } | null,
    teams: Array<SpatialTeamSnapshot>
}

export interface ManagerImpactEstimate {
    manager_name: string,
    rating: number,
    output_change_pct: number
}

export interface ManagerImpact {
    home: ManagerImpactEstimate,
    away: ManagerImpactEstimate
}

export interface WinProbability {
    home_win: number,
    draw: number,
    away_win: number
}

export interface Match {
    timeline: Array<Timeline>,
    scoreboard: Scoreboard,
    stats: HomeAndAway,
    tactical_snapshots?: Array<TacticalSnapshot>,
    spatial_snapshots?: Array<SpatialSnapshot>,
    spatial_state?: SpatialSnapshot,
    manager_impact?: ManagerImpact,
    win_probability?: WinProbability
    engine_state?: {
        minute: number;
        team_a_is_home: boolean;
        ball_to?: string;
        through_ball?: boolean;
        through_ball_by_id?: string | null;
        target_player_id?: string | null;
        pass_from_player_id?: string | null;
        pass_type?: string | null;
    } | null;
    simulation_minute?: number;
    simulation_limit?: number | null;
    simulation_status?: "ready" | "paused" | "completed";
}

