import React, { useState } from "react";

// assets
import MatchStadium from "../assets/images/match-stadium.jpg";
import UCLStadium from "../assets/images/ucl-stadium.jpeg";


interface StadiumBackgroundTypes {
    bgImg?: "default" | "ucl"
}


const StadiumBackground: React.FC<StadiumBackgroundTypes> = ({ bgImg = "default"}) => {

    const opacity = (bgImg === "default"? "bg-opacity-80" : "bg-opacity-60");
    const img = (bgImg === "default"? MatchStadium : UCLStadium);

    return(
        <div>
            <img src={img} alt="background stadium" className="w-full h-screen" />
            <div className={`absolute bg-g-dark-blue ${opacity} w-full top-0 bottom-0`}></div>
        </div>
    );
}


export default StadiumBackground;
