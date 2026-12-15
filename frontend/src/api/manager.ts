// utils
import { apiUrl } from "../utils/utils";


export const fetchManagers = async (club_id?: number, manager_id?: number) => {
    let apiExt: string = "";
    if (club_id !== undefined){
        apiExt = "/?club_id=" + club_id;
    }else if (manager_id !== undefined) {
        apiExt = "/?manager_id=" + manager_id;
    }
    const res = await fetch(apiUrl.concat(`managers${apiExt}`));
    const data = res.json();
    return data;
}