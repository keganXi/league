import * as React from "react";

// zustand
import { HomeAndAway } from "../../store/match";



const Stats: React.FC<{stats: HomeAndAway | undefined }> = (props) => {
    const homeTotalPasses = props.stats?.home.passes.total || 0;
    const awayTotalPasses = props.stats?.away.passes.total || 0
    const totalPasses = homeTotalPasses + awayTotalPasses;

    const homePossession = Math.round((homeTotalPasses / totalPasses) * 100);
    const awayPossession = Math.round((awayTotalPasses / totalPasses) * 100);

    return(
        <div className="space-y-5">
            <div className="text-center font-semibold">
                <h3>Stats</h3>
            </div>

            <div className="flex text-center text-sm">
                <div className="w-full">
                    <span>{ homePossession }%</span>
                </div>
                <div className="w-full">
                    <span>Possession</span>
                </div>
                <div className="w-full">
                    <span>{ awayPossession }%</span>
                </div>
            </div>

            <div className="flex text-center text-sm">
                <div className="w-full">
                    <span>{ props.stats?.home.shots }</span>
                </div>
                <div className="w-full">
                    <span>Shots</span>
                </div>
                <div className="w-full">
                    <span>{ props.stats?.away.shots }</span>
                </div>
            </div>
            <div className="flex text-center text-sm">
                <div className="w-full">
                    <span>{ props.stats?.home.corners || 0 }</span>
                </div>
                <div className="w-full">
                    <span>Corners for</span>
                </div>
                <div className="w-full">
                    <span>{ props.stats?.away.corners || 0 }</span>
                </div>
            </div>

            <div className="flex text-center text-sm">
                <div className="w-full">
                    <span>{ props.stats?.home.corners_against || 0 }</span>
                </div>
                <div className="w-full">
                    <span>Corners against</span>
                </div>
                <div className="w-full">
                    <span>{ props.stats?.away.corners_against || 0 }</span>
                </div>
            </div>

            <div className="flex text-center text-sm">
                <div className="w-full">
                    <span>{ (props.stats?.home.xg || 0).toFixed(2) }</span>
                </div>
                <div className="w-full">
                    <span>Expected Goals (xG)</span>
                </div>
                <div className="w-full">
                    <span>{ (props.stats?.away.xg || 0).toFixed(2) }</span>
                </div>
            </div>

            <div className="flex text-center text-sm">
                <div className="w-full">
                    <span>{ (props.stats?.home.xa || 0).toFixed(2) }</span>
                </div>
                <div className="w-full">
                    <span>Expected Assists (xA)</span>
                </div>
                <div className="w-full">
                    <span>{ (props.stats?.away.xa || 0).toFixed(2) }</span>
                </div>
            </div>

            <div className="flex text-center text-sm">
                <div className="w-full">
                    <span>{ homeTotalPasses }</span>
                </div>
                <div className="w-full">
                    <span>Passes</span>
                </div>
                <div className="w-full">
                    <span>{ awayTotalPasses }</span>
                </div>
            </div>

            <div className="flex text-center text-sm">
                <div className="w-full">
                    <span>{ props.stats?.home.passes.completion }</span>
                </div>
                <div className="w-full">
                    <span>Pass Completion</span>
                </div>
                <div className="w-full">
                    <span>{ props.stats?.away.passes.completion }</span>
                </div>
            </div>

            <div className="flex text-center text-sm">
                <div className="w-full">
                    <span>{ props.stats?.home.crosses.total }</span>
                </div>
                <div className="w-full">
                    <span>Crosses</span>
                </div>
                <div className="w-full">
                    <span>{ props.stats?.away.crosses.total }</span>
                </div>
            </div>

            <div className="flex text-center text-sm">
                <div className="w-full">
                    <span>{ props.stats?.home.crosses.completion }</span>
                </div>
                <div className="w-full">
                    <span>Cross Completion</span>
                </div>
                <div className="w-full">
                    <span>{ props.stats?.away.crosses.completion }</span>
                </div>
            </div>

            <div className="flex text-center text-sm">
                <div className="w-full">
                    <span>{ props.stats?.home.chance_creation.total }</span>
                </div>
                <div className="w-full">
                    <span>Total Chances Created</span>
                </div>
                <div className="w-full">
                    <span>{ props.stats?.away.chance_creation.total }</span>
                </div>
            </div>

            <div className="flex text-center text-sm">
                <div className="w-full">
                    <span>{ props.stats?.home.chance_creation.completion }</span>
                </div>
                <div className="w-full">
                    <span>Completed Chances Created</span>
                </div>
                <div className="w-full">
                    <span>{ props.stats?.away.chance_creation.completion }</span>
                </div>
            </div>

            <div className="flex text-center text-sm">
                <div className="w-full">
                    { props.stats?.home.assists.map((item) => <p>{item}</p>) }
                </div>
                <div className="w-full">
                    <span>Assists</span>
                </div>
                <div className="w-full">
                    { props.stats?.away.assists.map((item) => <p>{item}</p>) }
                </div>
            </div>

            <div className="flex text-center text-sm">
                <div className="w-full">
                    { props.stats?.home.scorers.map((item) => <p>{item}</p>) }
                </div>
                <div className="w-full">
                    <span>Scorers</span>
                </div>
                <div className="w-full">
                    { props.stats?.away.scorers.map((item) => <p>{item}</p>) }
                </div>
            </div>

            <div className="flex text-center text-sm">
                <div className="w-full space-y-3">
                    { props.stats?.home.squad.sub_changes.map((item) => (
                        <div>
                            <p className="text-white">{item.on}</p>
                            <p className="text-slate-400">{item.off}</p>
                        </div>
                    )) }
                </div>
                <div className="w-full">
                    <span>Substitution</span>
                </div>
                <div className="w-full space-y-3">
                    { props.stats?.away.squad.sub_changes.map((item) => (
                        <div>
                            <p className="text-white">{item.on}</p>
                            <p className="text-slate-400">{item.off}</p>
                        </div>
                    )) }
                </div>
            </div>
        </div>
    );
}


export default Stats
