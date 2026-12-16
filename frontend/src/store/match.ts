import { Form, Player } from "./player"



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
    dribbles_stat: number,
    dribble_completion: number,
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
}



export interface SubChanges {
    on: string,
    off: string,
    minute: number
}



export interface Squad {
    attack: Array<PlayerMatchStats>,
    midfield: Array<PlayerMatchStats>, 
    defence: Array<PlayerMatchStats>,
    goalkeeper: Array<PlayerMatchStats>,
    subs: Array<PlayerMatchStats>,
    sub_changes: Array<SubChanges>
}



export interface Stats {
    name: string,
    image: string,
    squad: Squad,
    passes: TotalAndCompletion,
    crosses: TotalAndCompletion,
    chance_creation: TotalAndCompletion,
    shots: number,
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

export interface Timeline {
    commentary: string ,
    min: number,
    home_score: number,
    away_score: number,
    player: PlayerMatchStats,
    manager_event?: ManagerEvent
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
    transition?: string | null,
    ball_to?: string | null,
    ball?: { x: number, y: number },
    ball_path?: {
        start: { x: number, y: number },
        end: { x: number, y: number },
        receiver_id?: string,
        passer_id?: string,
        pass_type?: string,
        intercepted?: boolean
    } | null,
    teams: Array<SpatialTeamSnapshot>
}

export interface Match {
    timeline: Array<Timeline>,
    scoreboard: Scoreboard,
    stats: HomeAndAway,
    tactical_snapshots?: Array<TacticalSnapshot>,
    spatial_snapshots?: Array<SpatialSnapshot>
}

