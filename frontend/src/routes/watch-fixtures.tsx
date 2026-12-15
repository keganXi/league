import React, { useState, useEffect } from "react";
import { Link } from "react-router-dom";

// zustand 
import useStore from "../store/store";

// api 
import { fetchGwFixtures } from "../api/clubs";

// assets
import MatchStadium from "../assets/images/match-stadium.jpg"
import ManCity from "../assets/images/man-city.png"
import ManUtd from "../assets/images/man-utd.png"

// components
import StadiumBackground from "../components/StadiumBackground";

// utils
import { baseScreenStyle, mediaUrl } from "../utils/utils";
import { Fixture } from "../store/fixture";



const WatchFixtures: React.FC = () => {
    const [ fixtureState, setFixtureState ] = useState<Fixture>();
    const [ paginateState, setPaginateState ] = useState<number>(0);
    const store = useStore();
    const seasonDate = `${store.fixture.at(0)?.start}/${store.fixture.at(0)?.end}`;


    useEffect(() => {
        fetchGwFixtures().then(data => {
            store.loadFixture(data);
        });

        setFixtureState(store.fixture.at(0));
    }, []);


    const onPaginateFixtures = (paginate: "NEXT" | "PREV" = "NEXT") => {
        if(paginate === "PREV") {
            setPaginateState(paginateState === 1? paginateState : paginateState-1);
            setFixtureState(store.fixture.at(paginateState));
        }else{
            setPaginateState(paginateState === 9? paginateState : paginateState+1);
            setFixtureState(store.fixture.at(paginateState));
        }
    }


    return(
        <div>
            <div className={baseScreenStyle}>

                <div className="mt-[9%] space-y-16">
                    <div className="text-center font-semibold text-g-lg space-y-6">
                        <h1>{fixtureState?.league}</h1>
                        <h1>{seasonDate}</h1>
                        <h1>GW {fixtureState?.gw}</h1>
                    </div>
                    
                    <div className="flex space-x-16 text-[55px] font-semibold w">
                        <div className="pt-10">
                            <h1>H</h1>
                        </div>

                        <div>
                            <img src={mediaUrl.concat(fixtureState?.home_image || "")} className="h-[160px] w-[125px]" />
                        </div>

                        <div className="pt-10">
                            <span>v</span>
                        </div>

                        <div>
                            <img src={mediaUrl.concat(fixtureState?.away_image || "")} className="h-[160px] w-[125px]" />
                        </div>

                        <div className="pt-10">
                            <h1>A</h1>
                        </div>
                    </div>

                    <div className="flex justify-center space-x-8">
                        <button className="py-3 px-6 bg-g-black rounded-lg text-lg hover:bg-white hover:text-g-black duration-200" onClick={() => onPaginateFixtures("PREV")}>Prev</button>

                        <Link to={`/watch-fixtures/${fixtureState?.watch_token.token}`}>
                            <button className="py-3 px-6 bg-g-black rounded-lg text-lg hover:bg-red-700 duration-200">Watch</button>
                        </Link>

                        <button className="py-3 px-6 bg-g-black rounded-lg text-lg hover:bg-white hover:text-g-black duration-200" onClick={() => onPaginateFixtures()}>Next</button>
                    </div>
                </div>
            </div>

            {/* Stadium Background */}
            <StadiumBackground />
        </div>
    )
}


export default WatchFixtures;
