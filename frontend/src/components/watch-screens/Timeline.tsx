import React, { useEffect, useState } from "react";

// icons
import Timer from "../../assets/icons/timer.svg";

// zustand
import { Match, Squad, Timeline as TimelineType, PlayerMatchStats } from "../../store/match";

// components
import Commentary from "../watch-screens/Commentary";
import Stats from "../watch-screens/Stats";
import TacticalReplay from "../watch-screens/TacticalReplay";



interface TimelineTypes {
    match?: Match | undefined,
    timeline?: Array<TimelineType| undefined> | undefined
    squad?: Squad | undefined,
    isHome?: boolean,
    minute?: number
}


interface TeamTypes {
    navigation: {
        lineup: boolean,
        bench: boolean,
    },
}



interface TimelineNavTypes {
    id: number,
    title: "Commentary" | "Stats" | "Tactics",
    screen: JSX.Element
}



const staminaBar = (stamina: number, positionAlign: string, minute: number = 0): string => {
    let staminaStyle = `mt-1 h-[0.5px] absolute ${positionAlign}`;
    if (minute === 94 || minute === 0) {
        if(stamina >= 8.0) {
            return `${staminaStyle} w-[180px] bg-green-500`;

        } else if(stamina >= 6.0) {
            return `${staminaStyle} w-[120px] bg-green-500`;

        } else if(stamina >= 4.0) {
            return `${staminaStyle} w-[80px] bg-yellow-500`;

        } else if(stamina >= 2.0) {
            return `${staminaStyle} w-[40px] bg-orange-500`;

        }
        return `${staminaStyle} w-[20px] bg-red-500`;

    } else{
        return `w-[180px] bg-green-500 ${staminaStyle}`;
    }
};



const Bench: React.FC<TimelineTypes & { players: (PlayerMatchStats & { match_change_label?: string })[] }> = (props) => {
    const positionAlign = (props.isHome? "left-44 text-sm": "right-44 text-sm")
    const formAlign = (props.isHome? "left-[420px] text-sm": "right-[420px] text-sm")

    return(
        <div className="space-y-4">
            {
                props.players.map((item) => (
                <p key={item.id}>
                    <span>{item.full_name}</span>
                    {item.match_change_label && <span className="ml-2 text-[10px] font-semibold text-amber-300">{item.match_change_label}</span>}
                    <span className={`absolute ${positionAlign}`}>{item.position}</span>
                    <span className={`absolute ${formAlign}`}>
                    {props.minute == 94? item.form_stat : 6.0}
                    </span>
                    <div className={staminaBar(item.stamina, positionAlign, props.minute)} />
                </p>
                ))
            }
        </div>
    );
};

const Lineup: React.FC<TimelineTypes & { players: (PlayerMatchStats & { match_change_label?: string })[] }> = (props) => {
    const positionAlign = (props.isHome? "left-44 text-sm": "right-44 text-sm")
    const formAlign = (props.isHome? "left-[420px] text-sm": "right-[420px] text-sm")

    return(
        <div className="space-y-4">
            {
                props.players.map((item) => (
                <p key={item.id}>
                    <span>{item.full_name}</span>
                    {item.match_change_label && <span className="ml-2 text-[10px] font-semibold text-emerald-300">{item.match_change_label}</span>}
                    <span className={`absolute ${positionAlign}`}>{item.match_position}</span>
                    <span className={`absolute ${formAlign}`}>
                    {props.minute == 94? item.form_stat : 6.0}
                    </span>
                    <div className={staminaBar(item.stamina, positionAlign, props.minute)} />
                </p>
                ))
            }
        </div>
    );
};

const Team: React.FC<TimelineTypes> = (props) => {
    const [ navigationState, setNavigationState ] = useState<TeamTypes["navigation"]>({
        lineup: true,
        bench: false,
    });

    const buttonStyle = "rounded-full bg-g-black w-[100px] py-2 hover:bg-white hover:text-g-black duration-200 text-sm";
    const onLineupStyle = (navigationState["lineup"]? "bg-white text-g-black" : "");
    const onBenchStyle = (navigationState["bench"]? "bg-white text-g-black" : "");

    // The squad returned by the match API is the final match-day squad:
    // substitutes have already been swapped into the active position groups.
    // Rewind only substitutions that occur after the currently displayed minute
    // to reconstruct who was actually on the pitch at that point in the match.
    const currentOnPitch = [
        ...(props.squad?.goalkeeper || []),
        ...(props.squad?.defence || []),
        ...(props.squad?.midfield || []),
        ...(props.squad?.attack || [])
    ];
    const roster = [
        ...currentOnPitch,
        ...(props.squad?.subs || [])
    ];
    const playersByName = new Map(roster.map(player => [player.full_name, player]));
    const activeNames = new Set(currentOnPitch.map(player => player.full_name));
    const displayedMinute = props.minute ?? 0;
    const changes = [...(props.squad?.sub_changes || [])]
        .sort((a, b) => b.minute - a.minute);

    changes.forEach(change => {
        if (change.minute > displayedMinute) {
            activeNames.delete(change.on);
            activeNames.add(change.off);
        }
    });

    const activePlayers = roster.filter(player => activeNames.has(player.full_name));
    const activeIds = new Set(activePlayers.map(player => player.id));
    const benchPlayers = roster.filter(player => !activeIds.has(player.id));

    const substitutionLabels = new Map<string, string>();
    changes
        .filter(change => change.minute <= displayedMinute)
        .forEach(change => {
            substitutionLabels.set(change.on, `${Math.round(change.minute)}' SUB`);
            substitutionLabels.set(change.off, `${Math.round(change.minute)}' OFF`);
        });

    const lineupPlayers = activePlayers.map(player => ({
        ...player,
        match_change_label: substitutionLabels.get(player.full_name)
    }));
    const displayedBenchPlayers = benchPlayers.map(player => ({
        ...player,
        match_change_label: substitutionLabels.get(player.full_name)
    }));

    const navigation = (navigation: TeamTypes["navigation"]) => setNavigationState(navigation);

    return(
        <div className="space-y-3">
            <div className="flex">
                <div className="w-full">
                    <button className={`${buttonStyle} ${onLineupStyle}`} onClick={() =>
                        navigation({lineup: true, bench: false})
                    }>Lineup</button>
                </div>
                <div className="w-full">
                    <button className={`${buttonStyle} ${onBenchStyle}`} onClick={() =>
                        navigation({lineup: false, bench: true})
                    }>Bench</button>
                </div>
            </div>
            {navigationState["lineup"]
                ? <Lineup players={lineupPlayers} isHome={props.isHome} minute={props.minute}/>
                : <Bench players={displayedBenchPlayers} isHome={props.isHome} minute={props.minute}/>
            }
        </div>
    );
};



const Timeline: React.FC<TimelineTypes> = (props) => {
    const [ idState, setIDState ] = useState<number>(3);
    const timelineNav: Array<TimelineNavTypes> = [
        {
            id: 1,
            title: "Commentary",
            screen: <Commentary timeline={props.timeline} />
        },
        {
            id: 2,
            title: "Stats",
            screen: <Stats stats={props.match?.stats}/>
        },
        {
            id: 3,
            title: "Tactics",
            screen: <TacticalReplay match={props.match} minute={props.minute}/>
        },
    ];


    return(
        <div className="flex h-[400px]">

            {/* home team */}
            <div className="w-1/2 text-left">
                <Team squad={props.match?.stats.home.squad} isHome={true} minute={props.minute}/>
            </div>
            

            {/* timeline */}
            <div className="w-full bg-gradient-to-b from-g-dark-blue py-4 space-y-5">

                {/* timeline navigation */}
                <div className="justify-center flex text-sm space-x-2">
                    {timelineNav
                        .filter(item => item.id !== 2 || props.minute === 94)
                        .map(item => (
                            <button
                                className={`py-2 px-4 rounded-full duration-200 ${idState === item.id ? "bg-white text-g-black" : "bg-g-black hover:bg-white hover:text-g-black"}`}
                                key={item.id}
                                onClick={() => setIDState(item.id)}
                            >
                                {item.title}
                            </button>
                        ))}
                </div>


                <div className="font-semibold text-center justify-center flex">
                    <p className="flex space-x-2">
                        <img src={Timer} /><span>'{props.minute}</span>
                    </p>
                </div>

                <div className="h-[310px] overflow-y-auto">
                    { timelineNav.find(item => item.id === idState)?.screen}
                </div>
               

            </div>


            {/* away team */}
            <div className="w-1/2 text-right">
                <Team squad={props.match?.stats.away.squad} isHome={false} minute={props.minute}/>
            </div>

        </div>
    );
}


export default Timeline;
