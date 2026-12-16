import { Player } from "./player";

export type ScoutingWindow = "JANUARY" | "SUMMER";

export interface ShortlistRecommendation {
  id: number;
  player: Player;
  target_position: string;
  window: ScoutingWindow;
  season_start: number;
  priority: "CRITICAL" | "HIGH" | "MEDIUM" | "LOW";
  fit_score: number;
  current_overall: number;
  projected_ceiling: number;
  estimated_fee: number;
  estimated_upfront: number;
  market_value: number;
  value_change_amount: number;
  value_change_percent: number;
  reason: string;
}

export interface ClubShortlist {
  id: number;
  club: number;
  club_name: string;
  recommendations: ShortlistRecommendation[];
}
