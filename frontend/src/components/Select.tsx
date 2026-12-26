import React from "react";


interface SelectPlayerStatsTypes {
    id: number,
    title: string,
}


export const SelectPlayerStats: React.FC<{setState: any}> = ({setState}) => {
    const tablesState: Array<SelectPlayerStatsTypes> = [
        {
            id: 1,
            title: "Top Scorers",
        },

        {
            id: 2,
            title: "Top Assists",
        },

        {
            id: 3,
            title: "Top Form",
        },

        {
            id: 4,
            title: "Shot Conversion",
        },

        {
            id: 5,
            title: "Midfield Form",
        },

        {
            id: 6,
            title: "Dribble Success Rate",
        },
        { id: 7, title: "Most Tackles" },
        { id: 8, title: "Most Chance Creation" },
        { id: 9, title: "Highest xG + xA" },
        { id: 10, title: "Defensive Contributions" },
        { id: 11, title: "Progressive Pass Success Rate" },
        { id: 12, title: "Progressive Carry Success Rate" },
    ];


    return(
        <select
            id="player-statistics"
            aria-label="Player statistics"
            defaultValue=""
            className="bg-stone-800 rounded-xl px-3 py-2 text-sm text-white"
            onChange={e => setState(e.currentTarget.value)}
        >
            <option value="" disabled>Choose a statistic...</option>
            {tablesState.map((item) => <option key={item.id} value={item.title}>{item.title}</option>)}
        </select>
    );
}
