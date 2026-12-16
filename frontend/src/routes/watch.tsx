import React, { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import useStore from "../store/store";
import { Fixture } from "../store/fixture";
import { Match, Timeline as TimelineType } from "../store/match";
import StadiumBackground from "../components/StadiumBackground";
import Timeline from "../components/watch-screens/Timeline";
import { fetchFixture, playMatch, preMatch } from "../api/clubs";
import { potmAward } from "../api/player";
import { mediaUrl, matchAudio } from "../utils/utils";
import { setWatchToken, getWatchToken } from "../storage/utils";

type ScoreboardType = {
    homeScore: number;
    awayScore: number;
};

const Scoreboard: React.FC<{
    club: Fixture | undefined;
    scoreboard: ScoreboardType;
    minute: number;
    isLive: boolean;
}> = ({ club, scoreboard, minute, isLive }) => (
    <section className="rounded-2xl border border-white/10 bg-[#111827]/90 px-4 py-3 shadow-xl">
        <div className="mb-2 flex items-center justify-between gap-3">
            <p className="truncate text-[10px] font-semibold uppercase tracking-[0.2em] text-slate-400">
                {club?.league || "Match centre"}
            </p>
            <span className={`flex shrink-0 items-center gap-2 rounded-full border px-2.5 py-1 text-[9px] font-bold uppercase tracking-wider ${isLive ? "border-rose-400/40 bg-rose-500/10 text-rose-300" : "border-white/10 text-slate-400"}`}>
                <span className={`h-1.5 w-1.5 rounded-full ${isLive ? "animate-pulse bg-rose-400" : "bg-slate-500"}`} />
                {isLive ? "Live" : minute >= 94 ? "Full time" : "Ready"}
            </span>
        </div>
        <div className="grid grid-cols-[1fr_auto_1fr] items-center gap-3 sm:gap-6">
            <div className="flex min-w-0 items-center justify-end gap-2 sm:gap-3">
                <h1 className="truncate text-right text-xs font-bold text-white sm:text-base">{club?.home || "Home"}</h1>
                <img src={mediaUrl.concat(club?.home_image || "")} alt={club?.home || "Home"} className="h-10 w-10 object-contain sm:h-12 sm:w-12" />
            </div>
            <div className="flex items-center gap-2 rounded-xl bg-black/30 px-3 py-2 sm:gap-4 sm:px-5">
                <span className="min-w-[18px] text-center text-2xl font-black tabular-nums text-white sm:text-3xl">{scoreboard.homeScore}</span>
                <span className="text-lg text-slate-500">:</span>
                <span className="min-w-[18px] text-center text-2xl font-black tabular-nums text-white sm:text-3xl">{scoreboard.awayScore}</span>
            </div>
            <div className="flex min-w-0 items-center justify-start gap-2 sm:gap-3">
                <img src={mediaUrl.concat(club?.away_image || "")} alt={club?.away || "Away"} className="h-10 w-10 object-contain sm:h-12 sm:w-12" />
                <h1 className="truncate text-xs font-bold text-white sm:text-base">{club?.away || "Away"}</h1>
            </div>
        </div>
        <div className="mt-2 text-center text-[10px] font-semibold tabular-nums text-slate-400">
            {minute.toFixed(0)}' {minute >= 94 ? "· Match complete" : isLive ? "· Match in progress" : "· Awaiting kick-off"}
        </div>
    </section>
);

const Watch: React.FC = () => {
    const [playState, setPlayState] = useState<boolean>(false);
    const [minuteState, setMinuteState] = useState<number>(0);
    const [timelineState, setTimelineState] = useState<Array<TimelineType | undefined>>();
    const [scoreboardState, setScoreboardState] = useState<ScoreboardType>({
        homeScore: 0,
        awayScore: 0
    });
    const fullTime = 94;
    const params = useParams();
    const store = useStore();

    useEffect(() => {
        const watchToken = params.watchToken;
        fetchFixture(watchToken || "").then(data => {
            store.loadFixture([data]);
        });
        preMatch(watchToken || "").then(data => {
            if (watchToken === getWatchToken() || "") {
                const getPreMatch = JSON.parse(localStorage.getItem("PRE_MATCH") || "");
                store.loadMatch([getPreMatch]);
            } else {
                store.loadMatch([data]);
                localStorage.setItem("PRE_MATCH", JSON.stringify(data));
                setWatchToken(watchToken || "");
            }
        });
    }, []);

    useEffect(() => {
        if (playState === true) {
            while (minuteState < fullTime) {
                setTimeout(() => {
                    setMinuteState(state => parseFloat(Math.fround(state + 0.1).toFixed(1)));
                    const currentTimeline = store.match.at(0)?.timeline.find(
                        item => parseFloat(Math.fround(item.min).toFixed(1)) === minuteState
                    );
                    const commentary = currentTimeline?.commentary || "";

                    if (commentary.includes("GOAL") || commentary.includes("beautifuly")) {
                        alert(commentary);
                    }

                    if (currentTimeline?.manager_event || commentary.includes("GOAL!!!") || commentary.includes("EXQUISITE") || commentary.includes("SENSATIONAL") || commentary.includes("get's away") || commentary.includes("fails to get") || commentary.includes("dribbles") || commentary.includes("shot away") || commentary.includes("Quick") || commentary.includes("Wonderful") || commentary.includes("ball through") || commentary.includes("Sub") || commentary.includes("SAVED") || commentary.includes("CUT BACK") || commentary.includes("EARLY CROSS")) {
                        setTimelineState([currentTimeline || undefined, ...timelineState || []]);

                        const awayScore = currentTimeline?.away_score || 0;
                        const homeScore = currentTimeline?.home_score || 0;
                        const currentHomeScore = scoreboardState.homeScore >= homeScore ? scoreboardState.homeScore : scoreboardState.homeScore + 1;
                        const currentAwayScore = scoreboardState.awayScore >= awayScore ? scoreboardState.awayScore : scoreboardState.awayScore + 1;

                        setScoreboardState({
                            homeScore: currentHomeScore,
                            awayScore: currentAwayScore
                        });

                        if (commentary.includes("GOAL!!!")) matchAudio("GOAL");
                    }
                }, 60);
                break;
            }
        }
    }, [playState, minuteState, scoreboardState]);

    const onPlay = (): void => {
        playMatch(store.match.at(0), params.watchToken).then(data => {
            store.loadMatch([data]);
            setPlayState(true);
            matchAudio("DEFAULT");
        });
        const gw = store.fixture.at(0)?.gw.toString() || "";
        potmAward(gw);
    };

    const isLive = playState && minuteState < fullTime;

    return (
        <div className="relative h-screen min-h-[680px] overflow-hidden bg-[#080d16] text-white">
            <StadiumBackground />
            <div className="relative z-10 mx-auto flex h-full w-full max-w-[1800px] flex-col gap-3 px-3 py-3 sm:px-5 sm:py-4">
                <Scoreboard
                    club={store.fixture.at(0)}
                    scoreboard={scoreboardState}
                    minute={minuteState}
                    isLive={isLive}
                />

                <Timeline
                    match={store.match.at(0)}
                    minute={minuteState}
                    timeline={timelineState}
                />

                <div className="flex shrink-0 justify-center">
                    {minuteState === 0 && (
                        <button
                            className="rounded-full bg-emerald-400 px-8 py-2 text-xs font-bold text-slate-950 shadow-lg transition hover:bg-emerald-300"
                            onClick={onPlay}
                        >
                            Kick off
                        </button>
                    )}
                    {minuteState >= 94 && (
                        <Link to="/">
                            <button className="rounded-full bg-white px-8 py-2 text-xs font-bold text-slate-950 transition hover:bg-emerald-300">
                                Full-time · Done
                            </button>
                        </Link>
                    )}
                </div>
            </div>
        </div>
    );
};

export default Watch;
