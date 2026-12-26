// utils
import { Match } from "../store/match";
import { Fixture } from "../store/fixture";
import { apiUrl, LeagueChoices } from "../utils/utils";

export const fetchClubs = async (
  league: string | undefined = undefined,
  clubID: number | undefined | string = undefined,
) => {
  let api_ext: string = "clubs/";

  if (league !== undefined && clubID !== undefined) {
    api_ext += `?club_league=${league}`;
    api_ext += `&club_id=${clubID}`;
  } else if (clubID !== undefined) {
    api_ext += `?club_id=${clubID}`;
  } else if (league !== undefined) {
    api_ext += `?club_league=${league}`;
  }
  const res = await fetch(apiUrl.concat(api_ext));
  const data = res.json();
  return data;
};

export const fetchFixture = async (watchToken: string) => {
  const res = await fetch(
    apiUrl.concat(`clubs/fixtures/?watch_token=${watchToken}`),
  );
  const data = res.json();
  return data;
};

export const createFixture = async (homeID: number, awayID: number) => {
  const res = await fetch(
    apiUrl.concat(`clubs/fixtures/create/?home_id=${homeID}&away_id=${awayID}`),
  );
  const data = res.json();
  return data;
};

export const createNewSeason = async () => {
  const res = await fetch(apiUrl.concat("clubs/fixtures/create/all/"));
  const data = res.json();
  return data;
};

export const preMatch = async (watchToken: string, careerId?: number | null) => {
  const careerQuery = careerId ? `&career_id=${careerId}` : "";
  const res = await fetch(
    apiUrl.concat(`clubs/fixtures/lineup/?watch_token=${watchToken}${careerQuery}`),
  );
  const data = await res.json();
  if (!res.ok) throw new Error(data.message || "Unable to prepare the match.");
  return data;
};

export const fetchProcessCpuUsage = async (): Promise<{ process_cpu_seconds: number; logical_cpu_count: number }> => {
  const res = await fetch(apiUrl.concat("clubs/fixtures/cpu-usage/"));
  const data = await res.json();
  if (!res.ok) throw new Error(data.message || "Unable to read server CPU usage.");
  return data as { process_cpu_seconds: number; logical_cpu_count: number };
};

export const playMatch = async (
  preMatchData: Match | undefined,
  watchToken: string | undefined = undefined,
  liveSession = false,
  careerId?: string | null,
  gameweekOnly = false,
) => {
  const res = await fetch(apiUrl.concat("clubs/fixtures/play/"), {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      pre_match: liveSession && preMatchData?.simulation_status === "paused"
        ? undefined
        : preMatchData,
      watch_token: watchToken,
      live_session: liveSession,
      gameweek_only: gameweekOnly,
      career_id: careerId,
    }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.message || "Unable to advance the match.");
  return data as Match;
};

export const manageLiveMatch = async (
  watchToken: string,
  careerId: string,
  action: Record<string, unknown>,
) => {
  const res = await fetch(apiUrl.concat("clubs/fixtures/live/manage/"), {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ watch_token: watchToken, career_id: careerId, ...action }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.message || "Unable to apply the manager change.");
  return data as { match: Match; applies_from_minute: number };
};

export const fetchGameweekResults = async (watchToken: string): Promise<Fixture[]> => {
  const res = await fetch(
    apiUrl.concat(`clubs/fixtures/results/?watch_token=${encodeURIComponent(watchToken)}`),
  );
  const data = await res.json();
  if (!res.ok) {
    throw new Error(data.message || "Unable to load gameweek results.");
  }
  return data as Fixture[];
};

export const fetchAllFixtures = async (
  gw: number,
  league: LeagueChoices | string,
  fixtureType: "league" | "cup" = "league",
  cupName: string = "all",
) => {
  const formatLeague = league.toLowerCase().replaceAll(" ", "-");
  const res = await fetch(
    apiUrl.concat(`clubs/fixtures/all/?gw=${gw}&league=${formatLeague}&fixture_type=${fixtureType}&cup_name=${encodeURIComponent(cupName)}`),
  );
  const data = res.json();
  return data;
};

export const skipSimulationRound = async (throughGW: number, wholeSeason = false) => {
  const res = await fetch(apiUrl.concat("clubs/fixtures/skip/"), {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ through_gw: throughGW, whole_season: wholeSeason }),
  });
  const data = await res.json();
  if (!res.ok) {
    throw new Error(data.message || "Unable to skip fixtures.");
  }
  return data as {
    completed: boolean;
    simulated_gw?: number;
    through_gw?: number;
    total_rounds: number;
  };
};

export const fetchGwFixtures = async (league: string) => {
  const res = await fetch(
    apiUrl.concat(`clubs/fixtures/gw/?league=${encodeURIComponent(league)}`),
  );
  const data = res.json();
  return data;
};

export const promoteClubs = async () => {
  const res = await fetch(apiUrl.concat("clubs/promotion/"));
  const data = res.json();
  return data;
};

export const fetchTable = async (league: string | undefined = undefined) => {
  const res = await fetch(apiUrl.concat(`clubs/table/?club_league=${league}`));
  const data = res.json();
  return data;
};

export const fetchForm = async (clubID: number | string) => {
  const res = await fetch(apiUrl.concat(`clubs/form/${clubID}/`));
  const data = res.json();
  return data;
};
