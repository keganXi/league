// utils
import { apiUrl } from "../utils/utils";

export const fetchNews = async () => {
  const res = await fetch(apiUrl.concat("news/all/"));
  if (!res.ok) throw new Error("Unable to load Sky News.");
  return res.json();
};

export const fetchLeagueAnalysis = async () => {
  const res = await fetch(apiUrl.concat("news/league-analysis/"));
  if (!res.ok) throw new Error("Unable to load league analysis.");
  return res.json();
};
