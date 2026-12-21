import { apiUrl } from "../utils/utils";

const getCookie = (name: string): string | undefined => {
  const cookie = document.cookie
    .split("; ")
    .find((entry) => entry.startsWith(`${name}=`));
  return cookie ? decodeURIComponent(cookie.split("=").slice(1).join("=")) : undefined;
};

export type WorldResetResult = {
  message: string;
  counts: {
    clubs: number;
    players: number;
    managers: number;
    fixtures: number;
    news: number;
    scouting_runs: number;
  };
};

export const resetWorld = async (): Promise<WorldResetResult> => {
  const csrfToken = getCookie("csrftoken");
  const response = await fetch(apiUrl.concat("clubs/world/reset/"), {
    method: "POST",
    credentials: "include",
    headers: {
      "Content-Type": "application/json",
      ...(csrfToken ? { "X-CSRFToken": csrfToken } : {}),
    },
    body: JSON.stringify({ confirmation: "RESET WORLD" }),
  });

  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    if (response.status === 403) {
      throw new Error(
        "Staff access is required. Sign in to the Django admin first, then try again.",
      );
    }
    throw new Error(data.message || "Unable to reset the football world.");
  }
  return data as WorldResetResult;
};
