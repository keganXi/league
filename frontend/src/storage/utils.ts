
const watchTokenKey = "WATCH_TOKEN";
export const setWatchToken = (watchToken: string): void => {
    localStorage.setItem(watchTokenKey, watchToken);
}


export const getWatchToken = (): string | undefined => {
    return localStorage.getItem(watchTokenKey)?.toString();
}