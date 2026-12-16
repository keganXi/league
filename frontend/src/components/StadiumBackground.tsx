import React from "react";
import MatchStadium from "../assets/images/match-stadium.jpg";
import UCLStadium from "../assets/images/ucl-stadium.jpeg";

interface StadiumBackgroundTypes {
    bgImg?: "default" | "ucl";
}

const StadiumBackground: React.FC<StadiumBackgroundTypes> = ({ bgImg = "default" }) => {
    const opacity = bgImg === "default" ? "bg-opacity-80" : "bg-opacity-60";
    const img = bgImg === "default" ? MatchStadium : UCLStadium;

    return (
        <div className="pointer-events-none fixed inset-0 z-0">
            <img src={img} alt="background stadium" className="h-full w-full object-cover" />
            <div className={`absolute inset-0 bg-g-dark-blue ${opacity}`} />
        </div>
    );
};

export default StadiumBackground;
