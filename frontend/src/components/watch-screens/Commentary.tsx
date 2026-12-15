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
                    (item, idx) => item?.disciplinary_event ? (
                        <div key={idx} className="bg-g-dark-blue border border-amber-400/40 rounded-xl overflow-hidden">
                            <div className="flex items-center min-h-[73px]">
                                <img src={serverUrl.concat(item?.player?.image || "")} alt={item.disciplinary_event.player_name} className="rounded-l-xl h-[73px] w-[58px] object-cover"/>
                                <div className="flex items-center gap-4 p-4 w-full">
                                    <span className="text-sm shrink-0">{item.min}'</span>
                                    {item.disciplinary_event.card ? (
                                        <span className={`h-8 w-5 rounded-sm border border-white/30 ${item.disciplinary_event.card === "red" ? "bg-red-600" : "bg-yellow-400"}`} aria-label={`${item.disciplinary_event.card} card`}></span>
                                    ) : null}
                                    <div className="min-w-0">
                                        <p className="font-semibold text-sm">
                                            {item.disciplinary_event.card === "red" ? "RED CARD" : item.disciplinary_event.card === "yellow" ? "YELLOW CARD" : "FOUL"}
                                        </p>
                                        <p className="text-sm">{item.disciplinary_event.player_name} · {item.disciplinary_event.club}</p>
                                        <p className="text-xs opacity-75">{item.commentary}</p>
                                    </div>
                                </div>
                            </div>
                        </div>
                    ) : item?.manager_event ? (
                        <div key={idx} className={`bg-g-dark-blue border rounded-xl overflow-hidden ${item.manager_event.reason_type === "tactical" ? "border-violet-400/50" : "border-amber-400/50"}`}>
                            <div className="flex items-center">
                                {item.manager_event.manager_image ? (
                                    <img
                                        src={serverUrl.concat(item.manager_event.manager_image)}
                                        alt={item.manager_event.manager_name}
                                        className="h-[88px] w-[68px] object-cover"
                                    />
                                ) : null}
                                <div className="p-4 space-y-1">
                                    <div className={`flex items-center space-x-3 text-xs font-semibold ${item.manager_event.reason_type === "tactical" ? "text-violet-300" : "text-amber-300"}`}>
                                        <span>{item.min}'</span>
                                        <span>{item.manager_event.title || (item.manager_event.reason_type === "tactical" ? "TACTICAL CHANGE" : "FATIGUE SUBSTITUTION")}</span>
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
