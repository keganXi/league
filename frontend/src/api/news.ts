import { apiUrl } from "../utils/utils";

export const fetchNews = async () => {
  const res = await fetch(apiUrl.concat("news/all/"));
  if (!res.ok) throw new Error("Unable to fetch news");
  return res.json();
};

export interface ShortlistedPlayer {
  id: number;
  full_name: string;
  position: string;
  age: number;
  value: number;
  transfer_status: string;
  club: string | null;
  club_name: string | null;
  image: string;
  overall: number;
}

export interface ClubShortlist {
  id: number;
  club: number;
  club_name: string;
  players: ShortlistedPlayer[];
}

export const fetchShortlists = async (): Promise<ClubShortlist[]> => {
  const res = await fetch(apiUrl.concat("players/shortlist/"));
  if (!res.ok) throw new Error("Unable to fetch club shortlists");
  return res.json();
};
