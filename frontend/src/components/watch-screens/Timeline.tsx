import React, { useEffect, useState } from "react";

// icons
import Timer from "../../assets/icons/timer.svg";

// zustand
import { Match, Squad, Timeline as TimelineType, PlayerMatchStats, TacticalSnapshot } from "../../store/match";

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



const getTeamPlayers = (squad?: Squad): PlayerMatchStats[] => {
    if (!squad) return [];
    const allPlayers = [
        ...(squad.goalkeeper || []),
        ...(squad.defence || []),
        ...(squad.midfield || []),
        ...(squad.attack || []),
        ...(squad.subs || [])
    ];
    return Array.from(new Map(allPlayers.map(player => [String(player.id), player])).values());
};

const getSnapshotAtMinute = (
    match: Match | undefined,
    club: string | undefined,
    minute: number
): TacticalSnapshot | undefined => {
    if (!match || !club) return undefined;
    const snapshots = [
        ...(match.tactical_snapshots || []),
        ...(match.timeline || [])
            .filter(item => Boolean(item.manager_event?.tactical_snapshot))
            .map(item => ({
                ...item.manager_event!.tactical_snapshot!,
                minute: item.manager_event!.tactical_snapshot!.minute ?? item.min
            }))
    ].filter(snapshot => snapshot.club === club && (snapshot.minute ?? 0) <= minute);
    return snapshots.sort((a, b) => (a.minute ?? 0) - (b.minute ?? 0)).at(-1);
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

const Team: React.FC<TimelineTypes & { match?: Match, club?: string }> = (props) => {
    const [ navigationState, setNavigationState ] = useState<TeamTypes["navigation"]>({
        lineup: true,
        bench: false,
    });

    const buttonStyle = "rounded-full bg-g-black w-[100px] py-2 hover:bg-white hover:text-g-black duration-200 text-sm";
    const onLineupStyle = (navigationState["lineup"]? "bg-white text-g-black" : "");
    const onBenchStyle = (navigationState["bench"]? "bg-white text-g-black" : "");
    const allPlayers = getTeamPlayers(props.squad);
    const snapshot = getSnapshotAtMinute(props.match, props.club, props.minute || 0);
    const playersById = new Map(allPlayers.map(player => [String(player.id), player]));
    const activePlayers = snapshot
        ? snapshot.players.map(snapshotPlayer => {
            const player = playersById.get(String(snapshotPlayer.id));
            return player ? { ...player, match_position: snapshotPlayer.position } : undefined;
        }).filter((player): player is PlayerMatchStats => Boolean(player))
        : [
            ...(props.squad?.goalkeeper || []),
            ...(props.squad?.defence || []),
            ...(props.squad?.midfield || []),
            ...(props.squad?.attack || [])
        ].filter(player => !player.sub);
    const activeIds = new Set(activePlayers.map(player => String(player.id)));
    const substitutionLabels = new Map<string, string>();
    (props.match?.timeline || [])
        .filter(item => item.min <= (props.minute || 0) && item.manager_event?.event_type === "SUBSTITUTION")
        .sort((a, b) => a.min - b.min)
        .forEach(item => {
            const event = item.manager_event;
            if (event?.player_on) substitutionLabels.set(event.player_on, `${Math.round(item.min)}' SUB`);
            if (event?.player_off) substitutionLabels.set(event.player_off, `${Math.round(item.min)}' OFF`);
        });
    const lineupPlayers = activePlayers.map(player => ({
        ...player,
        match_change_label: substitutionLabels.get(player.full_name)
    }));
    const benchPlayers = allPlayers
        .filter(player => !activeIds.has(String(player.id)))
        .map(player => ({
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
                : <Bench players={benchPlayers} isHome={props.isHome} minute={props.minute}/>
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
                <Team squad={props.match?.stats.home.squad} match={props.match} club={props.match?.stats.home.name} isHome={true} minute={props.minute}/>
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
                <Team squad={props.match?.stats.away.squad} match={props.match} club={props.match?.stats.away.name} isHome={false} minute={props.minute}/>
            </div>

        </div>
    );
}


export default Timeline;
