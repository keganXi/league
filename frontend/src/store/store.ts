import { create } from "zustand";

// stores.
import { Club } from "./club";
import { Fixture } from "./fixture";
import { Match } from "./match";
import { Table } from "./table";
import { News } from "./news";
import { Player, PlayerPopUpStats } from "./player";
import { Manager } from "./manager";


// zustand implementation.
export type Store = {
    news: Array<News>;
    loadNews: (news: Array<News>) => void;

    clubs: Array<Club>;
    loadClubs: (clubs: Array<Club>) => void;

    homeClub: Array<Club>;
    loadHomeClub: (homeClub: Array<Club>) => void;

    table: Array<Table>;
    loadTable: (table: Array<Table>) => void;

    playerPopUpStats: Array<PlayerPopUpStats>;
    loadPlayerPopUpStats: (playerPopUpStats: Array<PlayerPopUpStats>) => void;

    player: Array<Player>;
    loadPlayer: (player: Array<Player>) => void;

    awayClub: Array<Club>;
    loadAwayClub: (awayClub: Array<Club>) => void;

    fixture: Array<Fixture>;
    loadFixture: (fixture: Array<Fixture>) => void;

    match: Array<Match>;
    loadMatch: (match: Array<Match>) => void;

    manager: Array<Manager>;
    loadManager: (manager: Array<Manager>) => void;
};


const useStore = create<Store>((set) => ({
    news: [],
    loadNews(news: Array<News>) {
      set((state) => ({
        ...state,
        news
      }))
    },

    clubs: [],
    loadClubs(clubs: Array<Club>){
        set((state) => ({
            ...state,
            clubs,
        }))
    },

    homeClub: [],
    loadHomeClub(homeClub: Array<Club>){
        set((state) => ({
            ...state,
            homeClub,
        }))
    },

    player: [],
    loadPlayer(player: Array<Player>){
        set((state) => ({
            ...state,
            player,
        }))
    },

    table: [],
    loadTable(table: Array<Table>){
        set((state) => ({
            ...state,
            table,
        }))
    },

    playerPopUpStats: [],
    loadPlayerPopUpStats(playerPopUpStats: Array<PlayerPopUpStats>) {
        set((state) => ({
            ...state,
            playerPopUpStats,
        }));
    },


    awayClub: [],
    loadAwayClub(awayClub: Array<Club>){
        set((state) => ({
            ...state,
            awayClub,
        }));
    },

    fixture: [],
    loadFixture(fixture: Array<Fixture>){
        set((state) => ({
            ...state,
            fixture,
        }));
    },

    match: [],
    loadMatch(match: Array<Match>){
        set((state) => ({
            ...state,
            match,
        }));
    },

    manager: [],
    loadManager(manager: Array<Manager>){
        set((state) => ({
            ...state,
            manager,
        }));
    },
}));

export default useStore;
