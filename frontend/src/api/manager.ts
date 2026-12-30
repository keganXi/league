import type { PlayerStyleBadge } from "../store/player";
// utils
import { apiUrl } from "../utils/utils";

export interface CreatedManager {
  id: number;
  name: string;
  age: number;
  image: string;
  overall: number;
  attributes: Record<string, number>;
}

export interface CareerClub {
  id: number;
  name: string;
  league: string;
  image: string;
  influence: number;
  squad_quality: number;
  squad_size: number;
  objective: number | null;
  transfer_budget: number;
  available_transfer_budget: number;
  board_trust: number;
  budget_access_percentage: number;
}

export interface CareerStart {
  career_id: number;
  manager_id: number;
  manager_name: string;
  club_id: number;
  club_name: string;
  club_image: string;
  board_trust: number;
  budget_access_percentage: number;
  club_transfer_budget: number;
  available_transfer_budget: number;
  objective: number | null;
}

export const fetchManagers = async (club_id?: number, manager_id?: number) => {
  let apiExt = "";
  if (club_id !== undefined) apiExt = "/?club_id=" + club_id;
  else if (manager_id !== undefined) apiExt = "/?manager_id=" + manager_id;
  const res = await fetch(apiUrl.concat(`managers${apiExt}`));
  if (!res.ok) throw new Error("Unable to load managers.");
  return res.json();
};

export const createManager = async (profile: {
  name: string;
  age: number;
  image: File | null;
}): Promise<CreatedManager> => {
  const body = new FormData();
  body.append("name", profile.name);
  body.append("age", String(profile.age));
  if (profile.image) body.append("image", profile.image);
  const res = await fetch(apiUrl.concat("managers/create/"), {
    method: "POST",
    body,
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.message || "Unable to create your manager.");
  return data as CreatedManager;
};

export const fetchCareerClubOptions = async (managerId: number): Promise<{
  manager: { id: number; name: string; overall: number; influence: number };
  clubs: CareerClub[];
  message: string;
}> => {
  const res = await fetch(apiUrl.concat(`managers/career/clubs/?manager_id=${managerId}`));
  const data = await res.json();
  if (!res.ok) throw new Error(data.message || "Unable to load available clubs.");
  return data;
};


export interface CareerCupOption {
  id: number;
  name: string;
  prize_pool: number;
  format: string;
  entrants: { id: number; name: string; league: string; image: string }[];
  prize_breakdown: { stage: string; amount: number }[];
  selected_club_entered: boolean;
}

export const fetchCareerCupOptions = async (clubId: number): Promise<{ cups: CareerCupOption[] }> => {
  const res = await fetch(apiUrl.concat(`managers/career/cups/?club_id=${clubId}`));
  const data = await res.json();
  if (!res.ok) throw new Error(data.message || "Unable to load pre-season cups.");
  return data as { cups: CareerCupOption[] };
};

export const startCareer = async (managerId: number, clubId: number, cupIds: number[] = []): Promise<CareerStart> => {
  const res = await fetch(apiUrl.concat("managers/career/start/"), {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ manager_id: managerId, club_id: clubId, cup_ids: cupIds }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.message || "Unable to start this career.");
  return data as CareerStart;
};


export interface CareerSave {
  career_id: number;
  manager_id: number;
  manager_name: string;
  manager_age: number;
  manager_image: string;
  manager_overall: number;
  club_id: number;
  club_name: string;
  club_image: string;
  league: string;
  board_trust: number;
  budget_access_percentage: number;
  club_transfer_budget: number;
  available_transfer_budget: number;
  objective: number | null;
  created_at: string;
}

export interface CareerNextFixture {
  id: number;
  watch_token: string;
  gw: number;
  league: string;
  cup_name?: string;
  cup_round?: string;
  is_pre_season_cup?: boolean;
  date: string;
  can_prepare: boolean;
  start: number;
  end: number;
  home: string;
  away: string;
  home_image: string;
  away_image: string;
  is_home: boolean;
}

export const fetchCareerNextFixture = async (careerId: number): Promise<CareerNextFixture | null> => {
  const res = await fetch(apiUrl.concat(`managers/career/next-fixture/?career_id=${careerId}`));
  const data = await res.json();
  if (!res.ok) throw new Error(data.message || "Unable to load your next fixture.");
  return data.fixture as CareerNextFixture | null;
};

export interface CareerPlayer {
  id: number;
  name: string;
  image: string;
  age: number;
  market_value: number;
  position: string;
  overall: number;
  squad_status: string;
  morale: string;
  strong_foot: string;
  height: number;
  fitness: number;
  form_rating: number;
  attributes: Record<string, number>;
  baseline_attributes: Record<string, number>;
  traits: string[];
  alternate_positions: string[];
  position_change_suggestions: {
    position: string;
    score: number;
    projected_overall: number | null;
    appearances: number;
    required_appearances: number;
    eligible: boolean;
  }[];
  season_stats: {
    appearances: number;
    goals: number;
    assists: number;
    shots: number;
    tackles: number;
    interceptions: number;
    passes_complete: number;
    chance_creation: number;
  };
}

export const fetchCareerSaves = async (): Promise<CareerSave[]> => {
  const res = await fetch(apiUrl.concat("managers/career/saves/"));
  const data = await res.json();
  if (!res.ok) throw new Error(data.message || "Unable to load career saves.");
  return data.careers as CareerSave[];
};

export const deleteCareerSave = async (careerId: number): Promise<void> => {
  const res = await fetch(apiUrl.concat(`managers/career/saves/${careerId}/`), {
    method: "DELETE",
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.message || "Unable to delete this career save.");
};

export const fetchCareerSquad = async (careerId: number): Promise<CareerPlayer[]> => {
  const res = await fetch(apiUrl.concat(`managers/career/squad/?career_id=${careerId}`), { cache: "no-store" });
  const data = await res.json();
  if (!res.ok) throw new Error(data.message || "Unable to load the squad.");
  return data.players as CareerPlayer[];
};

export const changeCareerPlayerPosition = async (
  careerId: number, playerId: number, position: string,
): Promise<{ message: string; player_id: number; position: string; alternate_positions: string[] }> => {
  const res = await fetch(apiUrl.concat("managers/career/squad/"), {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ career_id: careerId, player_id: playerId, position }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.message || "Unable to change this player's position.");
  return data;
};


export interface CareerTacticsSlot {
  key: string;
  label: string;
  position: string;
  player_id: number | null;
  role: string;
  instructions?: {
    pressing?: string;
    attacking_movement?: string;
    defensive_duty?: string;
  };
}

export interface CareerTacticsDraft {
  formation: string;
  starting_xi: CareerTacticsSlot[];
  substitutes: number[];
  tactics: {
    identity: string;
    in_possession: Record<string, string>;
    out_of_possession: Record<string, string | boolean>;
    transitions: Record<string, string>;
    set_pieces?: { corner_taker_id: number | null };
  };
  updated_at?: string;
  slot_key?: "A" | "B";
  slots?: Record<string, Omit<CareerTacticsDraft, "slots" | "slot_key">>;
}

export const fetchCareerTactics = async (careerId: number): Promise<CareerTacticsDraft> => {
  const res = await fetch(apiUrl.concat(`managers/career/tactics/?career_id=${careerId}`));
  const data = await res.json();
  if (!res.ok) throw new Error(data.message || "Unable to load your tactical draft.");
  return data as CareerTacticsDraft;
};

export const saveCareerTactics = async (careerId: number, draft: CareerTacticsDraft, slotKey: "A" | "B" = "A"): Promise<CareerTacticsDraft> => {
  const res = await fetch(apiUrl.concat("managers/career/tactics/"), {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ career_id: careerId, ...draft, slot_key: slotKey }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.message || "Unable to save your tactical draft.");
  return data as CareerTacticsDraft;
};


export interface CareerLeagueStanding {
  club_id: number;
  club: string;
  image: string;
  position: number;
  gp: number;
  wins: number;
  draws: number;
  loses: number;
  gf: number;
  ga: number;
  gd: number;
  pts: number;
}

export interface CareerDashboardFixture {
  id: number;
  watch_token: string;
  gw: number;
  home: string;
  away: string;
  home_image: string;
  away_image: string;
  home_score: number;
  away_score: number;
  played: boolean;
  is_career_club_home: boolean;
  is_career_club_away: boolean;
}

export interface CareerOpponentFixtureCount {
  club_id: number;
  club: string;
  fixtures_remaining: number;
}

export interface CareerLeaguePlayer {
  player_id: number;
  name: string;
  image: string;
  club: string;
  club_image: string;
  position: string;
  goals: number;
  assists: number;
  appearances: number;
  form_rating: number | null;
}

export interface CareerLeagueLeaderboards {
  top_scorers: CareerLeaguePlayer[];
  top_assists: CareerLeaguePlayer[];
  best_form: CareerLeaguePlayer[];
  midfield_form: CareerLeaguePlayer[];
}

export interface CompetitionStatRow {
  [key: string]: string | number | undefined;
  player_id?: number;
  club_id?: number;
  name?: string;
  club?: string;
  image?: string;
  club_image?: string;
  position?: string;
  goals: number;
  assists: number;
  xg: number;
  xa: number;
  shots: number;
  shots_on_target: number;
  passes: number;
  passes_complete: number;
  pass_accuracy: number;
  chance_creation: number;
  tackles: number;
  interceptions: number;
  shot_accuracy: number;
  defensive_contributions: number;
  saves: number;
  progressive_passes: number;
  progressive_carries: number;
  dribbles_complete: number;
  form_rating?: number;
  appearances: number;
  possession?: number;
}

export interface CareerCompetitionOption {
  value: string;
  label: string;
  kind: "league" | "cup";
}

export interface CareerCompetitionStats {
  name: string;
  played_fixtures: number;
  teams: CompetitionStatRow[];
  team_leaderboards: Record<string, CompetitionStatRow[]>;
  player_leaderboards: Record<string, CompetitionStatRow[]>;
}

export interface CareerDashboardData {
  league: string;
  career_league: string;
  available_leagues: string[];
  club_id: number;
  club_transfer_budget: number;
  available_transfer_budget: number;
  budget_access_percentage: number;
  table: CareerLeagueStanding[];
  upcoming_fixtures: CareerDashboardFixture[];
  career_fixtures: CareerDashboardFixture[];
  remaining_by_opponent: CareerOpponentFixtureCount[];
  recent_results: CareerDashboardFixture[];
  career_recent_results: CareerDashboardFixture[];
  leaderboards: CareerLeagueLeaderboards;
  competition_options: CareerCompetitionOption[];
  selected_competition: string;
  competition_stats: CareerCompetitionStats;
}

export const fetchCareerDashboardData = async (careerId: number, league?: string, competition?: string): Promise<CareerDashboardData> => {
  const leagueParam = league ? `&league=${encodeURIComponent(league)}` : "";
  const competitionParam = competition ? `&competition=${encodeURIComponent(competition)}` : "";
  const res = await fetch(apiUrl.concat(`managers/career/dashboard-data/?career_id=${careerId}${leagueParam}${competitionParam}`));
  const data = await res.json();
  if (!res.ok) throw new Error(data.message || "Unable to load league information.");
  return data as CareerDashboardData;
};


export interface CareerLoanRecommendation {
  player_id: number;
  name: string;
  image: string;
  position: string;
  age: number;
  overall: number;
  appearances: number;
  expected_playing_time: string;
  reason: string;
}

export interface CareerLoanOffer {
  id: number;
  listing_id: number;
  player_id: number;
  player_name: string;
  borrower_club: string;
  parent_club?: string;
  status: "pending" | "buyer_countered" | "agreed" | "accepted" | "rejected";
  duration_gameweeks: number;
  playing_time: string;
  wage_contribution_percent: number;
  recall_terms: string;
  negotiation_rounds: number;
  loan_fee: number;
  approach_type: "listed" | "unsolicited" | "manager";
  created_at: string;
}

export interface CareerLoanListing {
  id: number;
  player_id: number;
  player_name: string;
  image: string;
  position: string;
  duration_gameweeks: number;
  playing_time: string;
  wage_contribution_percent: number;
  recall_terms: string;
  status: "listed" | "loaned" | "completed" | "withdrawn";
  offers: { id: number; borrower_club: string; status: string; created_at: string }[];
  borrower_club?: string;
  start_gameweek?: number;
  end_gameweek?: number;
  agreement_status?: string;
  loan_fee?: number;
  can_recall?: boolean;
}

export interface CareerLoanMarket {
  club: string;
  club_id: number;
  window: {
    current_gameweek: number;
    window: "SUMMER" | "JANUARY" | null;
    is_open: boolean;
    label: string;
  };
  recommendations: CareerLoanRecommendation[];
  listings: CareerLoanListing[];
  incoming_offers: CareerLoanOffer[];
  active_loans: CareerLoanListing[];
}

export const fetchCareerLoans = async (careerId: number): Promise<CareerLoanMarket> => {
  const res = await fetch(apiUrl.concat(`managers/career/loans/?career_id=${careerId}`));
  const data = await res.json();
  if (!res.ok) throw new Error(data.message || "Unable to load loan activity.");
  return data as CareerLoanMarket;
};

export const manageCareerLoan = async (
  careerId: number,
  action: "offer" | "approach" | "withdraw" | "accept" | "reject" | "counter" | "recall",
  details: {
    player_id?: number;
    ai_listing_id?: number;
    listing_id?: number;
    offer_id?: number;
    duration_gameweeks?: number;
    playing_time?: string;
    wage_contribution_percent?: number;
    recall_terms?: string;
    loan_fee?: number;
  } = {},
): Promise<{ message: string; data: CareerLoanMarket }> => {
  const res = await fetch(apiUrl.concat("managers/career/loans/"), {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ career_id: careerId, action, ...details }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.message || "Unable to complete this loan action.");
  return data as { message: string; data: CareerLoanMarket };
};


export interface ScoutingPlayer {
  player_id: number;
  name: string;
  image: string;
  club_id: number;
  age: number;
  birth_year: number;
  position: string;
  overall: number;
  club: string;
  club_image: string;
  league: string;
  value: number; // Backwards-compatible alias of the calculated market value.
  market_value: number;
  value_change_amount: number;
  value_change_percent: number;
  form_rating: number;
  transfer_status: string;
  can_approach_loan: boolean;
  style_badges: PlayerStyleBadge[];
  traits: string[];
}

export interface ScoutingSearchResult {
  league: string;
  available_leagues: string[];
  available_positions: string[];
  available_clubs: { id: number; name: string }[];
  selected_club_id: number | "";

}

export const searchScoutingPlayers = async (careerId: number, filters: {
  league?: string;
  position?: string;
  search?: string;
  min_age?: number;
  max_age?: number;
  min_overall?: number;
  club_id?: number;
}): Promise<ScoutingSearchResult> => {
  const params = new URLSearchParams({ career_id: String(careerId) });
  Object.entries(filters).forEach(([key, value]) => {
    if (value !== undefined && value !== null && String(value).trim() !== "") params.set(key, String(value));
  });
  const res = await fetch(apiUrl.concat(`managers/career/scouting/?${params.toString()}`));
  const data = await res.json();
  if (!res.ok) throw new Error(data.message || "Unable to search players.");
  return data as ScoutingSearchResult;
};


export interface CareerShortlistRecommendation {
  id: number;
  target_position: string;
  window: "JANUARY" | "SUMMER";
  priority: "CRITICAL" | "HIGH" | "MEDIUM" | "LOW";
  fit_score: number;
  current_overall: number;
  projected_ceiling: number;
  market_value: number;
  estimated_upfront: number;
  reason: string;
  player: {
    id: number;
    full_name: string;
    image: string;
    position: string;
    club_name?: string;
  };
}

export interface CareerShortlist {
  id: number;
  club: number;
  club_name: string;
  recommendations: CareerShortlistRecommendation[];
}

export const fetchCareerShortlist = async (clubId: number): Promise<CareerShortlist[]> => {
  const res = await fetch(apiUrl.concat(`players/shortlist/?club_id=${clubId}`));
  const data = await res.json();
  if (!res.ok) throw new Error(data.message || "Unable to load the club shortlist.");
  return data as CareerShortlist[];
};




export interface CareerSaleOffer {
  id: number;
  buyer_club: string;
  buyer_club_id: number;
  asking_price: number;
  market_value: number;
  approach_type: "listed" | "unsolicited";
  offer_amount: number;
  upfront_amount: number;
  instalment_amount: number;
  instalment_due_season: number;
  status: "pending" | "buyer_countered" | "agreed" | "accepted" | "rejected";
  counter_amount: number | null;
  buyer_counter_amount: number | null;
  negotiation_rounds: number;
  created_at: string;
}

export interface CareerSalePlayer {
  id: number;
  name: string;
  image: string;
  position: string;
  age: number;
  value: number;
  market_value: number;
  transfer_status: string;
  offers: CareerSaleOffer[];
}

export interface CareerPlayerSales {
  club: string;
  club_id: number;
  transfer_budget: number;
  players: CareerSalePlayer[];
}

export const fetchCareerPlayerSales = async (careerId: number): Promise<CareerPlayerSales> => {
  const res = await fetch(apiUrl.concat(`managers/career/player-sales/?career_id=${careerId}`));
  const data = await res.json();
  if (!res.ok) throw new Error(data.message || "Unable to load transfer activity.");
  return data as CareerPlayerSales;
};

export const manageCareerPlayerSale = async (
  careerId: number,
  action: "list" | "delist" | "accept" | "reject" | "counter",
  playerId?: number,
  askingPrice?: number,
  offerId?: number,
  counterAmount?: number,
): Promise<{ message: string; data: CareerPlayerSales }> => {
  const res = await fetch(apiUrl.concat("managers/career/player-sales/"), {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      career_id: careerId, action, player_id: playerId,
      asking_price: askingPrice, offer_id: offerId, counter_amount: counterAmount,
    }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.message || "Unable to update the transfer listing.");
  return data;
};

export interface ResetWorldResult {
  message: string;
  counts: {
    clubs: number;
    players: number;
    managers: number;
    fixtures: number;
    news: number;
    scouting_runs: number;
  };
}

export const resetFootballWorld = async (): Promise<ResetWorldResult> => {
  const csrfCookie = document.cookie
    .split("; ")
    .find((cookie) => cookie.startsWith("csrftoken="));
  const csrfToken = csrfCookie ? decodeURIComponent(csrfCookie.split("=")[1]) : "";

  const res = await fetch(apiUrl.concat("clubs/world/reset/"), {
    method: "POST",
    credentials: "include",
    headers: {
      "Content-Type": "application/json",
      ...(csrfToken ? { "X-CSRFToken": csrfToken } : {}),
    },
    body: JSON.stringify({ confirmation: "RESET WORLD" }),
  });
  const data = await res.json();
  if (!res.ok) {
    throw new Error(data.message || (res.status === 403
      ? "A Django staff account is required to reset the football world."
      : "Unable to reset the football world."));
  }
  return data as ResetWorldResult;
};

export interface ManagerFeedEvent {
  id: string;
  type: "manager_move" | "player_of_month" | "manager_of_month";
  title?: string;
  club: string;
  club_image: string;
  season: string;
  created_at: string;
  month?: string;
  appointed_manager?: string;
  appointed_manager_image?: string;
  previous_manager?: string;
  previous_manager_image?: string;
  player?: string;
  player_image?: string;
  manager?: string;
  manager_image?: string;
  league?: string;
  goals?: number;
  assists?: number;
  average_rating?: number | null;
  wins?: number;
  draws?: number;
  losses?: number;
  points?: number;
}

export interface ManagerFeedResponse {
  events: ManagerFeedEvent[];
  leagues: string[];
}

export const fetchManagerMoves = async (league = "All leagues"): Promise<ManagerFeedResponse> => {
  const query = league === "All leagues" ? "" : `?league=${encodeURIComponent(league)}`;
  const res = await fetch(apiUrl.concat(`managers/career/manager-moves/${query}`));
  const data = await res.json();
  if (!res.ok) throw new Error(data.message || "Unable to load career updates.");
  return {
    events: (data.events || []) as ManagerFeedEvent[],
    leagues: (data.leagues || []) as string[],
  };
};


export interface CareerTransferHubClub {
  club_id: number;
  club: string;
  image: string;
  incoming_count: number;
  outgoing_count: number;
  transfer_spend: number;
  transfer_income: number;
  net_spend: number;
}

export interface CareerTransferHubTransfer {
  id: number;
  player: string;
  player_image: string;
  position: string;
  from_club: string;
  from_club_id: number;
  from_club_image: string;
  to_club: string;
  to_club_id: number;
  to_club_image: string;
  fee: number;
  upfront_paid: number;
  outstanding_amount: number;
  instalment_due_season: number | null;
  instalment_paid_at: string | null;
  type: "Permanent" | "Loan";
  date: string;
}

export interface CareerTransferHubData {
  season_start: number;
  league: string;
  available_leagues: string[];
  summary: {
    total_spend: number;
    total_income: number;
    net_spend: number;
    completed_transfers: number;
  };
  financial_rules: {
    baseline_budget: number;
    transfer_spend: number;
    transfer_income: number;
    net_spend: number;
    gross_allowance: number;
    net_allowance: number;
    gross_hard_limit: number;
    net_hard_limit: number;
    points_deduction_next_season: number;
    assessed: boolean;
  };
  clubs: CareerTransferHubClub[];
  transfers: CareerTransferHubTransfer[];
  available_players: {
    id: number;
    player: string;
    player_image: string;
    position: string;
    age: number;
    club: string;
    club_id: number;
    club_image: string;
    asking_price: number;
    listed_gameweek: number;
  }[];
  loan_diagnostics: {
    ai_clubs: number;
    listed: number;
    active: number;
    completed: number;
    withdrawn: number;
    processed_gameweeks: number[];
  };
  loans: {
    id: number;
    player: string;
    player_image: string;
    position: string;
    age: number;
    parent_club: string;
    parent_club_id: number;
    borrower_club: string;
    status: "listed" | "active" | "completed";
    playing_time: string;
    loan_fee: number;
    duration_gameweeks: number;
    wage_contribution_percent: number;
    recall_terms: string;
    listed_gameweek: number;
    start_gameweek: number | null;
    end_gameweek: number | null;
  }[];

}

export interface CareerLoanListingBackfillResult {
  listed: number;
  league: string;
  season_start: number;
  source_gameweek: number;
  message: string;
}

export const backfillCareerLoanListings = async (
  careerId: number,
  league: string,
): Promise<CareerLoanListingBackfillResult> => {
  const res = await fetch(apiUrl.concat("managers/career/transfer-hub/backfill-loans/"), {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ career_id: careerId, league }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.message || "Unable to backfill AI loan listings.");
  return data as CareerLoanListingBackfillResult;
};

export const fetchCareerTransferHub = async (
  careerId: number,
  league?: string,
): Promise<CareerTransferHubData> => {
  const leagueParam = league ? `&league=${encodeURIComponent(league)}` : "";
  const res = await fetch(apiUrl.concat(`managers/career/transfer-hub/?career_id=${careerId}${leagueParam}`));
  const data = await res.json();
  if (!res.ok) throw new Error(data.message || "Unable to load league transfer activity.");
  return data as CareerTransferHubData;
};

export interface CareerRecruitmentTarget { player_id: number; name: string; image: string; position: string; club: string; club_id: number; age: number; overall: number; market_value: number; }
export interface CareerRecruitmentOffer { id: number; player_id: number; player: string; image: string; position: string; seller_club: string; offer_amount: number; upfront_amount: number; instalment_amount: number; instalment_due_season: number; seller_counter: number | null; status: string; completion_block_reason?: string; negotiation_rounds: number; created_at: string; }
export interface CareerRecruitmentData { shortlist: CareerRecruitmentTarget[]; offers: CareerRecruitmentOffer[]; available_transfer_budget: number; club_transfer_budget: number; }
export const fetchCareerRecruitment = async (careerId: number): Promise<CareerRecruitmentData> => {
  const res = await fetch(apiUrl.concat(`managers/career/recruitment/?career_id=${careerId}`));
  const data = await res.json(); if (!res.ok) throw new Error(data.message || "Unable to load recruitment data."); return data as CareerRecruitmentData;
};
export const careerRecruitmentAction = async (careerId: number, action: "shortlist" | "unshortlist" | "offer" | "counter" | "accept" | "reject", details: { player_id?: number; offer_id?: number; offer_amount?: number } = {}): Promise<{ message: string; data: CareerRecruitmentData }> => {
  const res = await fetch(apiUrl.concat("managers/career/recruitment/"), { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ career_id: careerId, action, ...details }) });
  const data = await res.json(); if (!res.ok) throw new Error(data.message || "Unable to complete recruitment action."); return data as { message: string; data: CareerRecruitmentData };
};

export interface CareerInboxMessage {
  id: number; category: string; sender: string; subject: string;
  body: string; is_read: boolean; created_at: string;
}
export interface CareerInboxData { messages: CareerInboxMessage[]; unread_count: number; }
export const fetchCareerInbox = async (careerId: number): Promise<CareerInboxData> => {
  const res = await fetch(apiUrl.concat(`managers/career/inbox/?career_id=${careerId}`));
  const data = await res.json();
  if (!res.ok) throw new Error(data.message || "Unable to load your inbox.");
  return data as CareerInboxData;
};
export const updateCareerInbox = async (careerId: number, action: "mark_read" | "mark_all_read", messageId?: number): Promise<void> => {
  const res = await fetch(apiUrl.concat("managers/career/inbox/"), {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ career_id: careerId, action, message_id: messageId }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.message || "Unable to update your inbox.");
};


export interface CareerAcademyProspect {
  id: number;
  name: string;
  image: string;
  age: number;
  birth_year: number;
  position: string;
  overall: number;
  potential: number;
  attributes: Record<string, number>;
  strong_foot: string;
  height: number;
  can_promote: boolean;
}

export interface CareerAcademyData {
  club: string;
  club_id: number;
  age_groups: number[];
  prospects: CareerAcademyProspect[];
}

export const fetchCareerAcademy = async (careerId: number): Promise<CareerAcademyData> => {
  const res = await fetch(apiUrl.concat(`managers/career/academy/?career_id=${careerId}`));
  const data = await res.json();
  if (!res.ok) throw new Error(data.message || "Unable to load the academy.");
  return data as CareerAcademyData;
};

export const promoteCareerAcademyProspect = async (careerId: number, prospectId: number): Promise<{ message: string; player_id: number; player_name: string; position: string }> => {
  const res = await fetch(apiUrl.concat("managers/career/academy/"), {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ career_id: careerId, prospect_id: prospectId }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.message || "Unable to promote this prospect.");
  return data;
};


export interface CareerCalendarEvent {
  id: string;
  type: "fixture" | "transfer" | "negotiation" | "deadline";
  date: string;
  title: string;
  subtitle: string;
  league: string;
  played: boolean;
  is_career_match: boolean;
  is_cup?: boolean;
  is_pre_season_cup?: boolean;
  cup_round?: string;
  watch_token: string;
  can_prepare?: boolean;
  home: string;
  away: string;
  home_image: string;
  away_image: string;
  home_score: number;
  away_score: number;
}

export interface CareerCalendarData {
  current_date: string;
  display_month?: string;
  season_start: number;
  club: string;
  can_advance: boolean;
  transfer_window_open?: boolean;
  events: CareerCalendarEvent[];
  next_playable_fixture?: string;
  blocked_by_fixture?: { watch_token: string; home: string; away: string; date: string };
}

export const fetchCareerCalendar = async (careerId: number, month?: string): Promise<CareerCalendarData> => {
  const monthParam = month ? `&month=${encodeURIComponent(month)}` : "";
  const res = await fetch(apiUrl.concat(`managers/career/calendar/?career_id=${careerId}${monthParam}`));
  const data = await res.json();
  if (!res.ok) throw new Error(data.message || "Unable to load the calendar.");
  return data as CareerCalendarData;
};

export interface CareerChampionsLeagueStanding {
  club_id: number;
  club: string;
  image: string;
  played: number;
  wins: number;
  draws: number;
  losses: number;
  gf: number;
  ga: number;
  gd: number;
  points: number;
  position: number;
  qualified: boolean;
}

export interface CareerChampionsLeagueFixture {
  id: number;
  date: string;
  gameweek: number;
  stage: string;
  home: string;
  away: string;
  home_image: string;
  away_image: string;
  home_score: number;
  away_score: number;
  played: boolean;
  watch_token: string;
  is_career_match: boolean;
}

export interface CareerChampionsLeagueData {
  competition: string;
  season_start: number;
  season_end: number;
  current_stage: string;
  league_phase_complete: boolean;
  career_club_position: number | null;
  standings: CareerChampionsLeagueStanding[];
  fixtures: CareerChampionsLeagueFixture[];
}

export const fetchCareerChampionsLeague = async (careerId: number): Promise<CareerChampionsLeagueData> => {
  const res = await fetch(apiUrl.concat(`managers/career/champions-league/?career_id=${careerId}`));
  const data = await res.json();
  if (!res.ok) throw new Error(data.message || "Unable to load Champions League information.");
  return data as CareerChampionsLeagueData;
};

export const advanceCareerCalendar = async (careerId: number): Promise<CareerCalendarData> => {
  const res = await fetch(apiUrl.concat("managers/career/calendar/"), {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ career_id: careerId }),
  });
  const data = await res.json();
  if (!res.ok && res.status !== 409) throw new Error(data.message || "Unable to advance the calendar.");
  if (!res.ok) return { ...data, blocked_by_fixture: data.blocked_by_fixture } as CareerCalendarData;
  return data as CareerCalendarData;
};
