import * as React from "react";

// zustand 
import { Timeline } from "../../store/match";
import { serverUrl } from "../../utils/utils";



const Commentary: React.FC<{timeline: Array<Timeline | undefined> | undefined}> = (props) => {
    return(
        <div className="space-y-5">
            <div className="text-center font-semibold">
                <h3>Commentary</h3>
            </div>

            <div className="px-6 space-y-5 text-timeline">
                { props.timeline?.map(
                    (item, idx) => (
                        <div className="bg-g-dark-blue rounded-xl h-[73px]">
                            <div className="flex">
                                <img src={serverUrl.concat(item?.player.image || "")} className="rounded-l-xl h-[73px] w-[58px]"/>
                                <div className="flex space-x-8 p-4 w-full">
                                    <p>{item?.min}'</p>
                                    <p key={idx} className="w-full"> { item?.commentary }</p>
                                </div>
                            </div>
                        </div>
                    )
                )}
            </div>
        </div>
    );
}


export default Commentary;
