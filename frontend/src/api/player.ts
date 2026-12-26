// utils
import { apiUrl, LeagueChoices } from "../utils/utils";

export const fetchPlayerTable = async (
  option: "scorers" | "assists" | "form" | "shot-conversion" | "midfield-form" | "dribble-success-rate" | "tackles" | "chance-creation" | "highest-xga" | "defensive-contributions" | "progressive-pass-success-rate" | "progressive-carry-success-rate",
  league: LeagueChoices | string,
) => {
  const isCup = league === "The FA Cup" || league === "Carabao Cup";
  const leagueFormat = league.toLowerCase().replaceAll(" ", "-");
  const query = isCup ? `?cup=${encodeURIComponent(league)}` : "";
  const res = await fetch(
    apiUrl.concat(`players/table/${option}/${leagueFormat}/${query}`),
  );
  const data = res.json();
  console.log(data);
  return data;
};

export const potmAward = async (gw: string) => {
  const res = await fetch(
    apiUrl.concat(`players/awards/potm/${parseInt(gw)}/`),
  );
  const data = res.json();
  console.log(data);
  return data;
};

export const updatePlayers = async () => {
  const res = await fetch(apiUrl.concat(`players/update/`));
  const data = res.json();
  return data;
};


export const fetchShortlists = async (
  league: string,
  window: "JANUARY" | "SUMMER",
) => {
  const params = new URLSearchParams({ league, window });
  const res = await fetch(apiUrl.concat(`players/shortlist/?${params.toString()}`));
  if (!res.ok) {
    throw new Error("Unable to load club shortlists");
  }
  return res.json();
};
