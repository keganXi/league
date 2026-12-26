export interface PlayerStyleBadge {
  name: "Carrier" | "Dribbler" | "Playmaker" | "Ball Winner" | "Destroyer" | "Ball Playing CB";
  rating: number;
  attributes: string[];
}

export interface Form {
  form: number;
}

export interface PlayerPotmAward {
  id: number; month: string | null; gameweek: number | null; start: number; end: number;
}

export interface Player {
  id: number;
  slug: string;
  image: string;
  full_name: string;
  club: string;
  club_name?: string | null;
  age: number;
  dob: number;
  height: number;
  strong_foot: string;
  morale: string;
  position: string;
  xg: number;
  shots: number;
  shot_conversion: number;
  dribbles: number;
  dribbles_complete: number;
  dribble_completion_perc: number;
  goals: number;
  assists: number;
  apps: number;
  tackles?: number;
  interceptions?: number;
  defensive_contributions?: number;
  chance_creation?: number;
  xg_xa?: number;
  progressive_passes?: number;
  progressive_pass_attempts?: number;
  progressive_pass_success_rate?: number;
  progressive_carries?: number;
  progressive_carry_attempts?: number;
  progressive_carry_success_rate?: number;
  squad_status: string;

  gk_improved: number;
  control_improved: number;
  passing_improved: number;
  vision_improved: number;
  positioning_improved: number;
  dribbling_improved: number;
  shooting_improved: number;
  finishing_improved: number;
  heading_improved: number;
  interceptions_improved: number;
  tackling_improved: number;
  speed_improved: number;
  crossing_improved: number;
  physicality_improved: number;
  stamina_improved: number;
  fitness_improved: number;

  gk_overall: number;
  control_overall: number;
  passing_overall: number;
  vision_overall: number;
  positioning_overall: number;
  dribbling_overall: number;
  shooting_overall: number;
  finishing_overall: number;
  heading_overall: number;
  interceptions_overall: number;
  tackling_overall: number;
  speed_overall: number;
  crossing_overall: number;
  physicality_overall: number;
  stamina_overall: number;
  fitness_overall: number;
  value: number;
  market_value?: number;
  value_change_amount?: number;
  value_change_percent?: number;
  transfer_status: string;
  awards: [];
  form: Array<Form>;
  potm_awards: number;
  potm_award_history?: PlayerPotmAward[];
  form_rating: number;
  overall: number;
  style_badges?: PlayerStyleBadge[];
}

export interface PlayerPopUpStats {
  open: boolean;
  player?: Player;
}
