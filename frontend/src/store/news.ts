export interface NewsDialogueLine {
  pundit: string;
  text: string;
}

export interface LeagueAnalysisArticle {
  id: string;
  news_type: string;
  category: "TITLE_RACE" | "DARK_HORSE" | "RELEGATION" | "PLAYER_OF_THE_MONTH";
  league: string;
  season: string;
  gameweek: number;
  title: string;
  content: string;
  award_month?: string;
  assessment_gameweeks?: number[];
  potm_winner?: {
    name: string;
    club: string;
    position: string;
    form_rating: number;
  };
  potm_contenders?: Array<{
    name: string;
    club: string;
    position: string;
    form_rating: number;
  }>;
  dialogue: NewsDialogueLine[];
  table_snapshot: Array<{
    club: string;
    position: number;
    points: number;
    played: number;
    goal_difference: number;
    form: string[];
    objective: number | null;
    objective_label: string;
    key_players: Array<{
      name: string;
      position: string;
      goals: number;
      assists: number;
      appearances: number;
      form_rating: number;
    }>;
  }>;
  upcoming_fixtures: Array<{
    gameweek: number;
    home: string;
    away: string;
  }>;
}

export interface News {
  id: number;
  title: string;
  content: string;
  news_type: string;
  season: string;
  created_at?: string;
}
