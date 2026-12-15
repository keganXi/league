// utils
import { apiUrl, LeagueChoices } from "../utils/utils";

export const fetchPlayerTable = async (
  option: "scorers" | "assists" | "form" | "shot-conversion" | "midfield-form" | "dribble-success-rate" | "yellow-cards" | "red-cards",
  league: LeagueChoices | string,
) => {
  const leagueFormat = league.toLowerCase().replaceAll(" ", "-");
  const res = await fetch(
    apiUrl.concat(`players/table/${option}/${leagueFormat}/`),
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
