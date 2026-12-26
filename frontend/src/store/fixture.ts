import { Club } from "./club";


interface WatchToken {
    token: string,
    expired: boolean
}


export interface Fixture {
    id: number,
    gw: number,
    home: string,
    away: string,
    home_image: string,
    away_image: string,
    watch_token: WatchToken,
    start: number,
    end: number,
    slug: string,
    home_score: number,
    away_score: number,
    played: boolean
    league: string,
    cup_round?: string,
    cup_name?: string | null,
}