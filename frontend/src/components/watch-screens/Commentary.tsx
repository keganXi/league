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
                    (item, idx) => item?.manager_event ? (
                        <div key={idx} className="bg-g-dark-blue border border-emerald-500/40 rounded-xl overflow-hidden">
                            <div className="flex items-center">
                                {item.manager_event.manager_image ? (
                                    <img
                                        src={serverUrl.concat(item.manager_event.manager_image)}
                                        alt={item.manager_event.manager_name}
                                        className="h-[88px] w-[68px] object-cover"
                                    />
                                ) : null}
                                <div className="p-4 space-y-1">
                                    <div className="flex items-center space-x-3 text-xs text-emerald-300 font-semibold">
                                        <span>{item.min}'</span>
                                        <span>MANAGER INFLUENCE</span>
                                    </div>
                                    <p className="font-semibold">{item.manager_event.manager_name} · {item.manager_event.club}</p>
                                    <p className="text-sm">{item.manager_event.description}</p>
                                </div>
                            </div>
                        </div>
                    ) : (
                        <div key={idx} className="bg-g-dark-blue rounded-xl h-[73px]">
                            <div className="flex">
                                <img src={serverUrl.concat(item?.player?.image || "")} className="rounded-l-xl h-[73px] w-[58px]"/>
                                <div className="flex space-x-8 p-4 w-full">
                                    <p>{item?.min}'</p>
                                    <p className="w-full"> { item?.commentary }</p>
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
