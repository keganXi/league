import React, { useEffect, useLayoutEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

// zustand
import useStore from "../../store/store";
import { Club } from "../../store/club";

// api's
import { fetchClubs, createFixture } from "../../api/clubs";

// utils
import { mediaUrl, serverUrl } from "../../utils/utils";
import { LeagueChoicesList, leagueSlugs } from "../../utils/utils";


const Exhibition: React.FC = () => {
    const store = useStore(); // zustand store
    let navigate = useNavigate(); // router 
    const [ selectLeagueState, setSelectLeagueState ] = useState<"HOME" | "AWAY">();
    const [ homeLeagueState, setHomeLeagueState ] = useState<string>(leagueSlugs.PREMIER_LEAGUE);
    const [ awayLeagueState, setAwayLeagueState ] = useState<string>(leagueSlugs.PREMIER_LEAGUE);
    const [ homeClubState, setHomeClubState ] = useState<Club>(); 
    const [ awayClubState, setAwayClubState ] = useState<Club>(); 


    useEffect(() => {
        switch (selectLeagueState) {
            case "HOME":
                fetchClubs(homeLeagueState).then(data => {
                    store.loadHomeClub(data);
                });
                break
            case "AWAY":
                fetchClubs(awayLeagueState).then(data => {
                    store.loadAwayClub(data);
                });
                break
            default:
                fetchClubs().then(data => {
                    store.loadHomeClub(data);
                    setHomeClubState(data[0])
                });
                fetchClubs().then(data => {
                    store.loadAwayClub(data);
                    setAwayClubState(data[1])
                });
                break;
        }
    },[ , ]);


    const onWatch = (e: React.MouseEvent<HTMLButtonElement, MouseEvent>) => {
        e.preventDefault();
        // create fixture and return watch token.
        createFixture(homeClubState?.id || 0, awayClubState?.id || 0).then(data => {
             navigate(`/watch-fixtures/${data.watch_token.token}`);
        });
    }


    const onChangeLeague = (e: React.ChangeEvent<HTMLSelectElement>, isHome: boolean) => {
        // change league.
        const league = e.currentTarget.value.replaceAll(" ", "-").toLowerCase();
        if (isHome){ 
            setHomeLeagueState(league);
            setSelectLeagueState("HOME");
        }else{
            setAwayLeagueState(league);
            setSelectLeagueState("AWAY");
        }
    }


    const onChangeClub = (e: React.ChangeEvent<HTMLSelectElement>, isHome: boolean) => {
        // change club.
        e.preventDefault();
        const clubID = parseInt(e.currentTarget.value);
        if (isHome){
            const club = store.homeClub.find(item => item.id === clubID);
            setHomeClubState(club);
        }else{
            const club = store.awayClub.find(item => item.id === clubID);
            setAwayClubState(club);
        }
    }


    return(
        <div>
            <div className="text-center font-semibold text-g-lg">
                <h2>Friendly</h2>
            </div>

            <div className="flex justify-center space-x-16 font-semibold mt-24">

                <div className="space-y-6">
                    <div className="flex space-x-16 text-[30px] justify-center">
                        <div className="pt-14">
                            <h1>H</h1>
                        </div>

                        <div>
                            <img src={mediaUrl.concat(homeClubState?.image || "")} className="h-[148px] w-[115px]" />
                        </div>
                    </div>

                    <div className="space-y-3">
                        <select className="bg-stone-800 p-2 text-sm rounded-sm w-full" onChange={e => onChangeClub(e, true)}>
                            { store.homeClub.map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}
                        </select><br></br>
                        <select className="bg-stone-800 p-2 text-sm rounded-sm" onChange={e => onChangeLeague(e, true)}>
                            { LeagueChoicesList.map((item, idx) => <option key={idx} value={item.replaceAll(" ", "-").toLowerCase()}>{item}</option>)}
                        </select>
                    </div>

                </div>
            

                <div className="pt-14 text-[30px]">
                    <span>vs</span>
                </div>


                <div className="space-y-6">
                    <div className="flex space-x-16 text-[30px] justify-center">
                        <div>
                            <img src={mediaUrl.concat(awayClubState?.image || "")} className="h-[148px] w-[115px]" />
                        </div>

                        <div className="pt-14">
                            <h1>A</h1>
                        </div>
                    </div>

                    <div className="space-y-3">
                        <select className="bg-stone-800 p-2 text-sm rounded-sm w-full" onChange={e => onChangeClub(e, false)}>
                            { store.awayClub.map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}
                        </select><br></br>
                        <select className="bg-stone-800 p-2 text-sm rounded-sm" onChange={e => onChangeLeague(e, false)}>
                            { LeagueChoicesList.map((item, idx) => <option key={idx} value={item.replaceAll(" ", "-").toLowerCase()}>{item}</option>)}
                        </select>
                    </div>
                </div>
                
            </div>

            <div className="text-center mt-16">
                {
                    (awayClubState === undefined) || (homeClubState === undefined)? "" :
                    <button className="py-3 px-6 bg-g-black rounded-lg text-lg hover:bg-red-700 duration-200" onClick={e => onWatch(e)}>Watch</button> 
                }
            </div>
        </div>
    );
}


export default Exhibition;
