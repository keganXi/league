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

        {
            id: 7,
            title: "Yellow Cards",
        },

        {
            id: 8,
            title: "Red Cards",
        },
    ];


    return(
        <select className="bg-stone-800 rounded-xl px-2 py-1 text-sm" onChange={e => setState(e.currentTarget.value)}>
            { tablesState.map((item) => <option key={item.id}>{item.title}</option>)}
        </select>
    );
}
