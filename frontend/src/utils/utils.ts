// zustand.
import { Club } from "../store/club";

// sound audio
import StadiumAudio from "../assets/sound-effects/stadium-effect.mp3";
import GoalAudio from "../assets/sound-effects/goal-effect.mp3";

// base screen dimensions.
export const baseScreenStyle: string =
  "absolute w-full z-10 justify-center flex text-white";

export const serverUrl = "http://localhost:8000";

export const mediaUrl = serverUrl.concat("/media/");
export const apiUrl = serverUrl.concat("/api/");

export const findClub = (
  clubID: number,
  club: Array<Club>,
): Club | undefined => {
  const result = club.find((item) => item.id === clubID);
  return result;
};

export enum LeagueChoices {
  UCL = "UEFA Champions League",
  PREMIER_LEAGUE = "Premier League",
  LA_LIGA = "La Liga",
  LIGUE_1 = "Ligue 1",
  BUNDESLIGA = "Bundesliga",
  PRO_LEAGUE = "Belgian Pro League",
  SUPER_LIG = "Super Lig",
  SERIE_A = "Serie A",
  LIGA_PORTUGAL = "Liga Portugal",
  RUSSIAN_PREMIER_LEAGUE = "Russian Premier League",
  UKRAINIAN_PREMIER_LEAGUE = "Ukrainian Premier League",
  EREDIVISIE = "Eredivisie",
  AUSTRIAN_FOOTBALL_BUNDESLIGA = "Austrian Football Bundesliga",
  SUPERLIGA = "Superliga",
  SCOTTISH_PREMIERSHIP = "Scottish Premiership",
  CZECH_FIRST_LEAGUE = "Czech First League",
  CHAMPIONSHIP = "English Championship League",
}

export const LeagueChoicesList = [
  "Free Agents",
  LeagueChoices.UCL,
  LeagueChoices.PREMIER_LEAGUE,
  LeagueChoices.LA_LIGA,
  LeagueChoices.LIGUE_1,
  LeagueChoices.BUNDESLIGA,
  LeagueChoices.PRO_LEAGUE,
  LeagueChoices.SUPER_LIG,
  LeagueChoices.SERIE_A,
  LeagueChoices.LIGA_PORTUGAL,
  LeagueChoices.RUSSIAN_PREMIER_LEAGUE,
  LeagueChoices.UKRAINIAN_PREMIER_LEAGUE,
  LeagueChoices.EREDIVISIE,
  LeagueChoices.AUSTRIAN_FOOTBALL_BUNDESLIGA,
  LeagueChoices.SUPERLIGA,
  LeagueChoices.SCOTTISH_PREMIERSHIP,
  LeagueChoices.CZECH_FIRST_LEAGUE,
  LeagueChoices.CHAMPIONSHIP,
];

export const leagueSlugs = {
  UCL: LeagueChoices.UCL.replaceAll(" ", "-").toLowerCase(),
  PREMIER_LEAGUE: LeagueChoices.PREMIER_LEAGUE.replaceAll(
    " ",
    "-",
  ).toLowerCase(),
  CHAMPIONSHIP: LeagueChoices.CHAMPIONSHIP.replaceAll(" ", "-").toLowerCase(),
  LA_LIGA: LeagueChoices.LA_LIGA.replaceAll(" ", "-").toLowerCase(),
  SERIE_A: LeagueChoices.SERIE_A.replaceAll(" ", "-").toLowerCase(),
  LIGUE_1: LeagueChoices.LIGUE_1.replaceAll(" ", "-").toLowerCase(),
  BUNDESLIGA: LeagueChoices.BUNDESLIGA.replaceAll(" ", "-").toLowerCase(),
  EREDIVISIE: LeagueChoices.EREDIVISIE.replaceAll(" ", "-").toLowerCase(),
  SCOTTISH_PREMIERSHIP: LeagueChoices.SCOTTISH_PREMIERSHIP.replaceAll(
    " ",
    "-",
  ).toLowerCase(),
  SUPER_LIG: LeagueChoices.SUPER_LIG.replaceAll(" ", "-").toLowerCase(),
  LIGA_PORTUGAL: LeagueChoices.LIGA_PORTUGAL.replaceAll(" ", "-").toLowerCase(),
  RUSSIAN_PREMIER_LEAGUE: LeagueChoices.RUSSIAN_PREMIER_LEAGUE.replaceAll(
    " ",
    "-",
  ).toLowerCase(),
};

export type leagueSlugsTypes = typeof leagueSlugs;

export const transferBudget = (budget: number = 0): string => {
  switch (budget.toString().length) {
    case 9:
      const x9 = budget.toString().slice(0, 3);
      const y9 = budget.toString().slice(3, 6);
      const z9 = budget.toString().slice(6, 9);
      return `￡${x9},${y9},${z9}`;

    case 8:
      const x8 = budget.toString().slice(0, 2);
      const y8 = budget.toString().slice(2, 5);
      const z8 = budget.toString().slice(5, 8);
      return `￡${x8},${y8},${z8}`;

    case 6:
      const x7 = budget.toString().slice(0, 3);
      const y7 = budget.toString().slice(2, 5);
      return `￡${x7},${y7}`;

    default:
      return "";
  }
};

export const formColor = (form: "W" | "L" | "D"): string => {
  switch (form) {
    case "W":
      return "border-green-600 bg-green-600";

    case "D":
      return "border-gray-400 bg-gray-400";

    case "L":
      return "border-red-700 bg-red-700";
  }
};

export const matchAudio = (action: "GOAL" | "DEFAULT" = "DEFAULT"): void => {
  switch (action) {
    case "GOAL":
      // const audio = new Audio(GoalAudio);
      // audio.play();
      // if (audio.ended) {
      //     matchAudio("DEFAULT");
      // }
      break;

    default:
      // const stadiumAudio = new Audio(StadiumAudio);
      // stadiumAudio.volume = 0.2;
      // stadiumAudio.play()
      break;
  }
};
