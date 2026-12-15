import { Player } from "./player";

export interface Club {
  id: number;
  player_club: Array<Player>;
  slug: string;
  name: string;
  image: string;
  stadium: string;
  country: string;
  league: string;
  influence: number;
  transfer_budget: number;
  form_rating: number;
  league_objective: number;
}

interface GWForm {
  gw: number;
  form: "W" | "D" | "L";
}

export interface ClubForm {
  form: Array<GWForm>;
  home_form: Array<GWForm>;
  away_form: Array<GWForm>;
}
