// utils
import { apiUrl } from "../utils/utils";

export const fetchNews = async () => {
  const res = await fetch(
    apiUrl.concat("news/all/"),
  );
  const data = res.json();
  console.log(data);
  return data;
};
