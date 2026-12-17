import React, { useEffect, useState } from "react";

// icons
import Timer from "../../assets/icons/timer.svg";
import { serverUrl } from "../../utils/utils";

// zustand
import { Match, Squad, Timeline as TimelineType, PlayerMatchStats} from "../../store/match";

// components
import Stats from "../watch-screens/Stats";
import TacticalReplay from "../watch-screens/TacticalReplay";
import TacticalSetup from "../watch-screens/TacticalSetup";
import GoalHighlights from "../watch-screens/GoalHighlights";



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
    title: "Commentary" | "Stats" | "Tactics" | "Manager" | "Highlights",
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



const Bench: React.FC<TimelineTypes> = (props) => {
    const positionAlign = (props.isHome? "left-44 text-sm": "right-44 text-sm")
    const formAlign = (props.isHome? "left-[420px] text-sm": "right-[420px] text-sm")


    return(
        <div className="space-y-4">
            { 
                props.squad?.subs.map((item) => (
                <p key={item.id}>
                    <span>{item.full_name}</span>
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
}



const Lineup: React.FC<TimelineTypes> = (props) => {
    const positionAlign = (props.isHome? "left-44 text-sm": "right-44 text-sm")
    const formAlign = (props.isHome? "left-[420px] text-sm": "right-[420px] text-sm")


    return(
        <div className="space-y-4">

            { 
                props.squad?.goalkeeper.map((item) => (
                <p key={item.id}>
                    <span>{item.full_name}</span>
                    <span className={`absolute ${positionAlign}`}>{item.match_position}</span>
                    <span className={`absolute ${formAlign}`}>
                    {props.minute == 94? item.form_stat : 6.0}
                    </span>

                    <div className={staminaBar(item.stamina, positionAlign, props.minute)} />
                </p>))
            }
            
            { 
                props.squad?.defence.map((item) => (
                <p key={item.id}>
                    <span>{item.full_name}</span>
                    <span className={`absolute ${positionAlign}`}>{item.match_position}</span>
                    <span className={`absolute ${formAlign}`}>
                    {props.minute == 94? item.form_stat : 6.0}
                    </span>

                    <div className={staminaBar(item.stamina, positionAlign, props.minute)} />
                </p>))
            }

            { 
                props.squad?.midfield.map((item) => (
                <p key={item.id}>
                    <span>{item.full_name}</span>
                    <span className={`absolute ${positionAlign}`}>{item.match_position}</span>
                    <span className={`absolute ${formAlign}`}>
                    {props.minute == 94? item.form_stat : 6.0}
                    </span>

                    <div className={staminaBar(item.stamina, positionAlign, props.minute)} />
                </p>))
            }

            { 
                props.squad?.attack.map((item) => (
                <div key={item.id}>
                    <span>{item.full_name}</span>
                    <span className={`absolute ${positionAlign}`}>{item.match_position}</span>
                    <span className={`absolute ${formAlign}`}>
                    {props.minute == 94? item.form_stat : 6.0}
                    </span>

                    <div className={staminaBar(item.stamina, positionAlign, props.minute)} />
                </div>))
            }
        </div>
    );
}



const Team: React.FC<TimelineTypes> = (props) => {
    const [ navigationState, setNavigationState ] = useState<TeamTypes["navigation"]>({
        lineup: true,
        bench: false,
    });

    const buttonStyle = "rounded-full bg-g-black w-[100px] py-2 hover:bg-white hover:text-g-black duration-200 text-sm";

    const onLineupStyle = (navigationState["lineup"]? "bg-white text-g-black" : "");
    const onBenchStyle = (navigationState["bench"]? "bg-white text-g-black" : "");

    const navigation = (navigation: TeamTypes["navigation"]) => {
        setNavigationState(navigation);
    }

    return(
        <div className="space-y-3">
            <div className="flex">
                <div className="w-full">
                    <button className={`${buttonStyle} ${onLineupStyle}`} onClick={() => 
                        navigation({lineup: true, bench: false })
                        }>Lineup</button>
                </div>

                <div className="w-full">
                    <button className={`${buttonStyle} ${onBenchStyle}`} onClick={() => 
                        navigation({lineup: false, bench: true})
                        }>Bench</button>
                </div>
            </div>

            { navigationState["lineup"]? <Lineup squad={props.squad} isHome={props.isHome} minute={props.minute}/> : <Bench squad={props.squad} isHome={props.isHome} minute={props.minute}/> }  

        </div>
    );
}



const Timeline: React.FC<TimelineTypes> = (props) => {
    const [ idState, setIDState ] = useState<number>(3);
    const [ toastVisible, setToastVisible ] = useState(false);
    const latestCommentary = props.timeline?.[0];

    useEffect(() => {
        if (!latestCommentary) return;
        setToastVisible(true);
        const text = latestCommentary.commentary || "";
        const isImportant = Boolean(
            latestCommentary.manager_event ||
            /goal|red card|sent off|injur|substitution|penalty/i.test(text)
        );
        const timeout = window.setTimeout(
            () => setToastVisible(false),
            isImportant ? 8500 : 5200
        );
        return () => window.clearTimeout(timeout);
    }, [latestCommentary]);
    const timelineNav: Array<TimelineNavTypes> = [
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
        {
            id: 4,
            title: "Manager",
            screen: <TacticalSetup match={props.match}/>
        },
        {
            id: 5,
            title: "Highlights",
            screen: <GoalHighlights
                match={props.match}
                highlights={(props.match?.timeline || [])
                    .filter(item => item.goal_highlight)
                    .map(item => item.goal_highlight!)}
            />
        },
    ];


    return(
        <div className="relative flex h-[400px]">

            {toastVisible && latestCommentary && (
                <div
                    role="status"
                    aria-live="polite"
                    className="fixed right-6 top-6 z-[100] flex w-[min(360px,calc(100vw-2rem))] items-center gap-3 overflow-hidden rounded-xl border border-violet-300/30 bg-[#171426]/95 p-3 text-left text-white shadow-2xl shadow-black/40 backdrop-blur-md animate-commentary-toast"
                >
                    {latestCommentary.manager_event?.manager_image ? (
                        <img
                            src={serverUrl.concat(latestCommentary.manager_event.manager_image)}
                            alt={latestCommentary.manager_event.manager_name || "Manager"}
                            className="h-12 w-10 shrink-0 rounded-md object-cover"
                        />
                    ) : latestCommentary.player?.image ? (
                        <img
                            src={serverUrl.concat(latestCommentary.player.image)}
                            alt=""
                            className="h-12 w-10 shrink-0 rounded-md object-cover"
                        />
                    ) : (
                        <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-violet-400/15 text-lg text-violet-200">◉</span>
                    )}
                    <div className="min-w-0 flex-1">
                        <div className="mb-1 flex items-center gap-2 text-[10px] font-bold uppercase tracking-wider text-violet-200">
                            <span>{latestCommentary.min}'</span>
                            <span>{latestCommentary.manager_event?.title || "Match commentary"}</span>
                        </div>
                        {latestCommentary.manager_event && (
                            <p className="mb-0.5 truncate text-[11px] font-semibold text-white">
                                {latestCommentary.manager_event.manager_name} · {latestCommentary.manager_event.club}
                            </p>
                        )}
                        <p className="line-clamp-2 text-xs leading-relaxed text-gray-200">
                            {latestCommentary.manager_event?.description || latestCommentary.commentary}
                        </p>
                    </div>
                    <button
                        type="button"
                        onClick={() => setToastVisible(false)}
                        aria-label="Dismiss commentary notification"
                        className="self-start rounded-md px-1.5 text-lg leading-none text-gray-400 hover:bg-white/10 hover:text-white"
                    >
                        ×
                    </button>
                </div>
            )}

            {/* home team */}
            <div className="w-1/2 text-left">
                <Team squad={props.match?.stats.home.squad} isHome={true} minute={props.minute}/>
            </div>
            

            {/* timeline */}
            <div className="w-full bg-gradient-to-b from-g-dark-blue py-4 space-y-5">

                {/* timeline navigation */}
                <div className="justify-center flex text-sm space-x-2">
                    {timelineNav
                        .filter(item => (item.id !== 2 && item.id !== 5) || props.minute === 94)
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
