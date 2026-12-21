import { LeagueTrophy } from "./club";


type Rating = {
    id: number,
    rating: number,
    improved: number
}


export interface Manager {
    id: number,
    slug: string,
    full_name: string, 
    image: string,
    formation: number,
    club: string

    // attribute ratings
    game_management: Rating,
    man_management: Rating,
    player_development: Rating,
    tactical_awareness: Rating,
    influence: Rating,
    recruitment: Rating,
    
    // attribute overall
    game_management_overall: number,
    man_management_overall: number,
    player_development_overall: number,
    tactical_awareness_overall: number,
    recruitment_overall: number,

    // overall
    overall: number,
    league_trophies: Array<LeagueTrophy>,
}