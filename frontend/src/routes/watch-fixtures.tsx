import React, { useState, useEffect } from "react";
import { Link } from "react-router-dom";

// zustand
import useStore from "../store/store";

// api
import { fetchClubs, fetchGwFixtures, fetchTable } from "../api/clubs";

// components
import StadiumBackground from "../components/StadiumBackground";

// utils
import { baseScreenStyle, mediaUrl, LeagueChoices } from "../utils/utils";
import { Fixture } from "../store/fixture";

const WATCHABLE_LEAGUES = [
    LeagueChoices.PREMIER_LEAGUE,
    LeagueChoices.CHAMPIONSHIP,
    LeagueChoices.LA_LIGA,
];

const WatchFixtures: React.FC = () => {
    const [fixtureState, setFixtureState] = useState<Fixture>();
    const [paginateState, setPaginateState] = useState<number>(0);
    const [leagueState, setLeagueState] = useState<string>(LeagueChoices.PREMIER_LEAGUE);
    const [loadingState, setLoadingState] = useState<boolean>(true);
    const [leaguePositions, setLeaguePositions] = useState<Record<string, number>>({});
    const store = useStore();

    useEffect(() => {
        let active = true;

        setLoadingState(true);
        setFixtureState(undefined);
        setPaginateState(0);
        store.loadFixture([]);

        Promise.all([fetchGwFixtures(leagueState), fetchTable(leagueState), fetchClubs(leagueState.toLowerCase().replaceAll(" ", "-"))])
            .then(([fixtureData, tableData, clubData]) => {
                if (!active) return;

                const fixtures: Fixture[] = Array.isArray(fixtureData) ? fixtureData : [];
                const clubNamesBySlug = Array.isArray(clubData)
                    ? clubData.reduce((result: Record<string, string>, club: { name: string; slug: string }) => {
                        result[club.slug] = club.name;
                        return result;
                    }, {})
                    : {};
                const positions = Array.isArray(tableData)
                    ? tableData.reduce((result: Record<string, number>, row: { club: string }, index: number) => {
                        const slug = Object.keys(clubNamesBySlug).find(
                            (clubSlug) => clubNamesBySlug[clubSlug] === row.club,
                        );
                        if (slug) result[slug] = index + 1;
                        return result;
                    }, {})
                    : {};
                setLeaguePositions(positions);
                store.loadFixture(fixtures);
                setFixtureState(fixtures[0]);
            })
            .catch((error) => {
                console.error("Unable to load league fixtures:", error);
                if (active) {
                    store.loadFixture([]);
                    setLeaguePositions({});
                }
            })
            .finally(() => {
                if (active) setLoadingState(false);
            });

        return () => {
            active = false;
        };
    }, [leagueState]);

    const onPaginateFixtures = (direction: "NEXT" | "PREV") => {
        const fixtures = store.fixture;
        if (fixtures.length === 0) return;

        const nextIndex = direction === "PREV"
            ? Math.max(0, paginateState - 1)
            : Math.min(fixtures.length - 1, paginateState + 1);

        setPaginateState(nextIndex);
        setFixtureState(fixtures[nextIndex]);
    };

    const seasonDate = fixtureState
        ? `${fixtureState.start}/${fixtureState.end}`
        : "";

    return (
        <div>
            <div className={baseScreenStyle}>
                <div className="mt-[5%] space-y-10">
                    <div className="flex justify-center items-center space-x-4">
                        <label htmlFor="watch-league" className="text-lg font-semibold">
                            Competition
                        </label>
                        <select
                            id="watch-league"
                            value={leagueState}
                            onChange={(event) => setLeagueState(event.target.value)}
                            className="bg-g-black text-white rounded-lg px-4 py-3 border border-white/20 focus:outline-none focus:ring-2 focus:ring-white"
                        >
                            {WATCHABLE_LEAGUES.map((league) => (
                                <option key={league} value={league}>{league}</option>
                            ))}
                        </select>
                    </div>

                    {loadingState ? (
                        <div className="text-center text-lg">Loading fixtures...</div>
                    ) : fixtureState ? (
                        <>
                            <div className="text-center font-semibold text-g-lg space-y-4">
                                <h1>{fixtureState.league}</h1>
                                <h1>{seasonDate}</h1>
                                <h1>GW {fixtureState.gw}</h1>
                                <p className="text-sm font-normal">
                                    Match {paginateState + 1} of {store.fixture.length}
                                </p>
                            </div>

                            <div className="flex justify-center items-center space-x-10 text-[55px] font-semibold">
                                <div className="pt-10"><h1>H</h1></div>
                                <div>
                                    <img
                                        src={mediaUrl.concat(fixtureState.home_image || "")}
                                        alt={fixtureState.home}
                                        className="h-[160px] w-[125px] object-contain"
                                    />
                                    <p className="mt-2 text-center text-sm font-semibold text-white">
                                        {leaguePositions[fixtureState.home] ? `${leaguePositions[fixtureState.home]}${leaguePositions[fixtureState.home] === 1 ? "st" : leaguePositions[fixtureState.home] === 2 ? "nd" : leaguePositions[fixtureState.home] === 3 ? "rd" : "th"} in league` : "Position unavailable"}
                                    </p>
                                </div>
                                <div className="pt-10"><span>v</span></div>
                                <div>
                                    <img
                                        src={mediaUrl.concat(fixtureState.away_image || "")}
                                        alt={fixtureState.away}
                                        className="h-[160px] w-[125px] object-contain"
                                    />
                                    <p className="mt-2 text-center text-sm font-semibold text-white">
                                        {leaguePositions[fixtureState.away] ? `${leaguePositions[fixtureState.away]}${leaguePositions[fixtureState.away] === 1 ? "st" : leaguePositions[fixtureState.away] === 2 ? "nd" : leaguePositions[fixtureState.away] === 3 ? "rd" : "th"} in league` : "Position unavailable"}
                                    </p>
                                </div>
                                <div className="pt-10"><h1>A</h1></div>
                            </div>

                            <div className="flex justify-center space-x-8">
                                <button
                                    className="py-3 px-6 bg-g-black rounded-lg text-lg hover:bg-white hover:text-g-black duration-200 disabled:opacity-40"
                                    onClick={() => onPaginateFixtures("PREV")}
                                    disabled={paginateState === 0}
                                >
                                    Prev
                                </button>

                                <Link to={`/watch-fixtures/${fixtureState.watch_token.token}`}>
                                    <button className="py-3 px-6 bg-g-black rounded-lg text-lg hover:bg-red-700 duration-200">
                                        Watch
                                    </button>
                                </Link>

                                <button
                                    className="py-3 px-6 bg-g-black rounded-lg text-lg hover:bg-white hover:text-g-black duration-200 disabled:opacity-40"
                                    onClick={() => onPaginateFixtures("NEXT")}
                                    disabled={paginateState >= store.fixture.length - 1}
                                >
                                    Next
                                </button>
                            </div>
                        </>
                    ) : (
                        <div className="text-center space-y-3">
                            <h1 className="text-xl font-semibold">{leagueState}</h1>
                            <p>No unplayed fixtures are currently available for this competition.</p>
                        </div>
                    )}
                </div>
            </div>

            <StadiumBackground />
        </div>
    );
};

export default WatchFixtures;
