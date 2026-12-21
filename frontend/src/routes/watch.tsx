import React, { useEffect, useState } from "react";
import { useParams } from "react-router-dom";

// zustand
import useStore from "../store/store";
import { Fixture } from "../store/fixture";
import { GoalHighlight, Match as MatchType, Timeline as TimelineType } from "../store/match";

// components
import StadiumBackground from "../components/StadiumBackground";

// screens
import Timeline from "../components/watch-screens/Timeline";
import MatchReport from "../components/watch-screens/MatchReport";
import { GoalHighlightModal } from "../components/watch-screens/GoalHighlights";

// api
import { fetchFixture, fetchGameweekResults, playMatch, preMatch } from "../api/clubs";
import { potmAward } from "../api/player";

// utils
import { baseScreenStyle, mediaUrl, matchAudio } from "../utils/utils";

// storage
import { setWatchToken, getWatchToken } from "../storage/utils";
import { Link } from "react-router-dom";



class BritishCommentator {
    speak(commentary: string): void {
        const synth = window.speechSynthesis;
        const voice = new SpeechSynthesisUtterance(commentary);

        // Set the voice
        voice.lang = 'en-GB'; // British English

        // Optionally, you can specify the voiceURI to ensure it's a British voice
        // voice.voiceURI = 'Microsoft David Desktop - English (United Kingdom)';

        synth.speak(voice);
    }
}



type scoreboardType = {
    homeScore: number | 0,
    awayScore: number | 0
}


const Scoreboard: React.FC<{club : Fixture | undefined, scoreboard: scoreboardType}> = ({ club, scoreboard }) => {
    const logoDim: string = "h-[115px] w-[125px]"; // original watch screen logo dimensions.
    const scoreboardDim: string = "w-full flex space-x-8";
    const teamNameDim: string = "pt-8 w-full";

    return(
        <div className="flex space-x-8 text-[30px] font-semibold">
            <div className={`${scoreboardDim} text-right`}>
                <div className={teamNameDim}>
                    <h1>{ club?.home || ""}</h1>
                </div>

                <div>
                    <img src={mediaUrl.concat(club?.home_image || "")} className={logoDim} />
                </div>
            </div>

            <div className="flex space-x-6 pt-3 text-[55px]">
                <h1>{scoreboard.homeScore}</h1>
                <h1>-</h1>
                <h1>{scoreboard.awayScore}</h1>
            </div>

            <div className={`${scoreboardDim} text-left`}>
                <div>
                    <img src={mediaUrl.concat(club?.away_image || "")} className={logoDim} />
                </div>

                <div className={teamNameDim}>
                    <h1>{ club?.away || ""}</h1>
                </div>
            </div>
        </div>
    );
}



const ManagerMatchPreview: React.FC<{ match: MatchType }> = ({ match }) => {
    const [activeTab, setActiveTab] = useState<"tactics" | "manager" | "starting-xi">("starting-xi");
    const [isOpen, setIsOpen] = useState<boolean>(false);
    let clubName = "";
    try {
        const session = JSON.parse(localStorage.getItem("TOUCHLINE_MANAGER_SESSION") || "{}");
        clubName = session?.career?.club_name || "";
    } catch {
        clubName = "";
    }
    const team = match.stats.home.name === clubName ? match.stats.home
        : match.stats.away.name === clubName ? match.stats.away : null;
    if (!team) return null;

    const starters = [
        ...team.squad.goalkeeper,
        ...team.squad.defence,
        ...team.squad.midfield,
        ...team.squad.attack,
    ];
    const tactics = team.squad.tactics;

    return (
        <>
            <div className="flex justify-center">
                <button type="button" onClick={() => setIsOpen(true)} className="rounded-full border border-emerald-300/25 bg-emerald-300/[0.07] px-4 py-2 text-xs font-semibold text-emerald-100 transition hover:border-emerald-200/50 hover:bg-emerald-300/[0.13]">
                    Matchday details <span className="ml-1 text-emerald-200/60">· {starters.length}/11 selected</span>
                </button>
            </div>
            {isOpen && (
                <div className="fixed inset-0 z-[100] flex items-center justify-center bg-black/70 p-4 backdrop-blur-sm" onMouseDown={(event) => { if (event.target === event.currentTarget) setIsOpen(false); }}>
                    <section role="dialog" aria-modal="true" aria-label="Manager matchday details" className="flex max-h-[min(82vh,760px)] w-full max-w-2xl flex-col overflow-hidden rounded-2xl border border-emerald-300/20 bg-[#0c1713] text-white shadow-2xl">
                        <div className="overflow-y-auto p-4 sm:p-5">
                        <div className="flex flex-wrap items-center justify-between gap-3">
                            <div><p className="text-[10px] font-semibold uppercase tracking-[0.18em] text-emerald-200/65">Matchday details</p><h2 className="mt-1 text-base font-semibold">{clubName}</h2></div>
                            <button type="button" aria-label="Close matchday details" onClick={() => setIsOpen(false)} className="rounded-lg px-3 py-1.5 text-lg text-white/55 transition hover:bg-white/10 hover:text-white">×</button>
                        </div>
                        <div className="mt-4 flex items-center gap-1 rounded-lg bg-black/25 p-1" role="tablist" aria-label="Matchday information">
                            <button type="button" role="tab" aria-selected={activeTab === "tactics"} onClick={() => setActiveTab("tactics")} className={"flex-1 rounded-md px-3 py-2 text-xs font-medium transition " + (activeTab === "tactics" ? "bg-emerald-300/15 text-emerald-100" : "text-white/45 hover:text-white/75")}>Tactics</button>
                            <button type="button" role="tab" aria-selected={activeTab === "manager"} onClick={() => setActiveTab("manager")} className={"flex-1 rounded-md px-3 py-2 text-xs font-medium transition " + (activeTab === "manager" ? "bg-emerald-300/15 text-emerald-100" : "text-white/45 hover:text-white/75")}>Manager</button>
                            <button type="button" role="tab" aria-selected={activeTab === "starting-xi"} onClick={() => setActiveTab("starting-xi")} className={"flex-1 rounded-md px-3 py-2 text-xs font-medium transition " + (activeTab === "starting-xi" ? "bg-emerald-300/15 text-emerald-100" : "text-white/45 hover:text-white/75")}>Starting XI <span className="ml-1 text-emerald-200/70">{starters.length}/11</span></button>
                        </div>
                        {activeTab === "starting-xi" ? (
                            <div className="mt-3 grid max-h-[45vh] grid-cols-1 gap-1.5 overflow-y-auto pr-1 sm:grid-cols-2">
                                {starters.map((player) => <div key={player.id} className="flex min-w-0 items-center gap-2 rounded-lg border border-white/[0.06] bg-white/[0.025] px-2.5 py-2"><span className="w-9 shrink-0 text-[10px] font-semibold text-emerald-200/70">{player.match_position}</span><span className="truncate text-xs text-white/85">{player.full_name}</span></div>)}
                            </div>
                        ) : activeTab === "tactics" ? (
                            <div className="mt-4 grid grid-cols-2 gap-2">
                                {[[ "Mentality", (tactics?.identity || "balanced").replace(/_/g, " ") ], [ "Build-up", (tactics?.in_possession?.build_up || "mixed").replace(/_/g, " ") ], [ "Defensive line", tactics?.out_of_possession?.defensive_line || "standard" ], [ "Pressing", tactics?.out_of_possession?.pressing_intensity || "standard" ]].map(([label, value]) => <div key={label} className="rounded-lg border border-white/[0.07] bg-white/[0.03] p-3"><p className="text-[10px] text-white/40">{label}</p><p className="mt-1 text-sm font-medium capitalize text-white/85">{value}</p></div>)}
                            </div>
                        ) : (
                            <div className="mt-3"><p className="mb-2 text-xs text-white/45">Selected substitutes</p>{team.squad.subs.length > 0 ? <div className="grid max-h-[45vh] grid-cols-1 gap-1.5 overflow-y-auto sm:grid-cols-2">{team.squad.subs.map((player) => <div key={player.id} className="rounded-lg border border-white/[0.06] bg-white/[0.025] px-2.5 py-2 text-xs text-white/80">{player.full_name}</div>)}</div> : <p className="rounded-lg bg-white/[0.03] p-3 text-xs text-white/45">No substitutes selected.</p>}</div>
                        )}
                        </div>
                    </section>
                </div>
            )}
        </>
    );
};

const Watch: React.FC = () => {
    const [ playState, setPlayState ] = useState<boolean>(false)
    const [ isGeneratingMatch, setIsGeneratingMatch ] = useState<boolean>(false);
    const [ playError, setPlayError ] = useState<string>("");
    const [ matchSetupError, setMatchSetupError ] = useState<string>("");
    const [ otherMatchResults, setOtherMatchResults ] = useState<Fixture[]>([]);
    const [ showAroundGrounds, setShowAroundGrounds ] = useState<boolean>(true);
    const [ showMatchReport, setShowMatchReport ] = useState<boolean>(false);
    const [ activeGoalHighlight, setActiveGoalHighlight ] = useState<GoalHighlight | null>(null);
    const [ minuteState, setMinuteState] = useState<number>(0);
    const [ timelineState, setTimelineState ] = useState<Array<TimelineType | undefined>>();
    const [ scoreboardState, setScoreboardState ] = useState<scoreboardType>(
        {
            homeScore: 0,
            awayScore: 0
        }
    );
    const fullTime = 94;

    useEffect(() => {
        if (minuteState >= fullTime && playState) setShowMatchReport(true);
    }, [minuteState, playState]);
    const params = useParams(); // router
    const store = useStore(); // zustand store

    useEffect(() => {
        if (!isGeneratingMatch || !params.watchToken) return;

        let active = true;
        const loadResults = async () => {
            try {
                const results = await fetchGameweekResults(params.watchToken || "");
                if (active) setOtherMatchResults(results);
            } catch (error) {
                console.warn("Unable to refresh other match results:", error);
            }
        };

        loadResults();
        const interval = window.setInterval(loadResults, 1200);

        return () => {
            active = false;
            window.clearInterval(interval);
        };
    }, [isGeneratingMatch, params.watchToken]);



    useEffect(() => {
        const watchToken = params.watchToken;
        const careerId = new URLSearchParams(window.location.search).get("career_id");
        setMatchSetupError("");
        store.loadMatch([]);
        fetchFixture(watchToken || "").then(data => {
            store.loadFixture([data]);
        });
        preMatch(watchToken || "", careerId ? Number(careerId) : null).then(data => {
            if (!careerId && watchToken === getWatchToken() && localStorage.getItem("PRE_MATCH")) {
                const getPreMatch = JSON.parse(localStorage.getItem("PRE_MATCH") || "{}");
                store.loadMatch([getPreMatch]);
            } else {
                store.loadMatch([data]);
                localStorage.setItem("PRE_MATCH", JSON.stringify(data));
                setWatchToken(watchToken || "");
            }
        }).catch((error: Error) => {
            setMatchSetupError(error.message || "Unable to prepare this match.");
        });
    }, []);



    useEffect(() => {
        if (!playState || minuteState >= fullTime) return;

        const timeout = window.setTimeout(() => {
            const nextMinute = parseFloat((minuteState + 0.1).toFixed(1));
            const currentTimeline = store.match.at(0)?.timeline.find(
                item => parseFloat(Number(item.min).toFixed(1)) === minuteState
            );
            const commentary = currentTimeline?.commentary || "";

            setMinuteState(nextMinute);

            if (currentTimeline?.goal_highlight) {
                setActiveGoalHighlight(currentTimeline.goal_highlight);
                setPlayState(false);
            }

            if (currentTimeline && (
                currentTimeline.manager_event ||
                ["GOAL!!!", "EXQUISITE", "SENSATIONAL", "get's away", "fails to get", "dribbles", "shot away", "Quick", "Wonderful", "ball through", "Sub", "SAVED", "CUT BACK", "EARLY CROSS"].some(event => commentary.includes(event))
            )) {
                setTimelineState(previous => [currentTimeline, ...(previous || [])]);

                const awayScore = currentTimeline.away_score || 0;
                const homeScore = currentTimeline.home_score || 0;
                setScoreboardState(previous => ({
                    homeScore: Math.max(previous.homeScore, homeScore),
                    awayScore: Math.max(previous.awayScore, awayScore),
                }));

                if (commentary.includes("GOAL!!!")) matchAudio("GOAL");
            }
        }, 200);

        return () => window.clearTimeout(timeout);
    }, [playState, minuteState, store.match]);




    const onPlay = async (simulateImmediately = false): Promise<void> => {
        if (isGeneratingMatch) return;

        setIsGeneratingMatch(true);
        setOtherMatchResults([]);
        setPlayError("");

        try {
            const data = await playMatch(store.match.at(0), params.watchToken);
            store.loadMatch([data]);
            if (simulateImmediately) {
                setMinuteState(fullTime);
                setScoreboardState({
                    homeScore: data.scoreboard.home_score,
                    awayScore: data.scoreboard.away_score,
                });
                setPlayState(false);
                setShowMatchReport(true);
            } else {
                setPlayState(true);
                matchAudio("DEFAULT");
            }

            const gw = store.fixture.at(0)?.gw.toString() || "";
            potmAward(gw);
        } catch (error) {
            console.error("Unable to generate match:", error);
            setPlayError("The match could not be generated. Please try again.");
        } finally {
            setIsGeneratingMatch(false);
        }
    }


    const liveIndicator = playState && minuteState < 94? "text-red-600 border-red-600" : "text-white border-white";
    const liveIndicatorBall = playState && minuteState < 94? "bg-red-600" : "bg-white";


    return(
        <div>
            <style>{`
                @keyframes watch-match-loading {
                    0% { transform: translateX(-110%); }
                    100% { transform: translateX(310%); }
                }
                .watch-match-loading {
                    animation: watch-match-loading 1.4s ease-in-out infinite;
                }
            `}</style>
            <div className={`absolute z-20 italic right-[568px] top-[47px] text-center text-sm rounded-md py-0.5 h-fit w-[55px] border-2 font-semibold ${liveIndicator}`}>
                <div className="justify-center flex space-x-1">
                    <span>Live</span>
                    <span className={`h-[5px] w-[5px] rounded-full mt-2 ${liveIndicatorBall}`}></span>
                </div>
            </div>


            <div className={baseScreenStyle}>


                <div className="w-g-full mt-[3%] space-y-6">

                    <h1 className="text-center text-g-lg font-semibold">{ store.fixture.at(0)?.league}</h1>

                    {new URLSearchParams(window.location.search).has("career_id") && store.match.at(0) && (
                        <ManagerMatchPreview match={store.match.at(0)!} />
                    )}

                    {/* Scoreboard */}
                    <Scoreboard club={store.fixture.at(0)} scoreboard={scoreboardState}/>

                    <Timeline match={store.match.at(0)} minute={minuteState} timeline={timelineState}/>

                    {minuteState > 0 && minuteState < fullTime && (
                        <div className="mx-auto flex w-full max-w-md flex-wrap items-center justify-center gap-3 pt-2">
                            <button
                                type="button"
                                onClick={() => setPlayState(current => !current)}
                                aria-label={playState ? "Pause match" : "Resume match"}
                                className={playState
                                    ? "inline-flex min-w-36 items-center justify-center gap-2 rounded-full border border-white/20 bg-white/[0.06] px-5 py-2.5 text-sm font-semibold text-white transition hover:border-white/40 hover:bg-white/10"
                                    : "inline-flex min-w-36 items-center justify-center gap-2 rounded-full bg-emerald-300 px-5 py-2.5 text-sm font-semibold text-[#07110d] shadow-lg shadow-emerald-950/20 transition hover:bg-emerald-200"}
                            >
                                <span aria-hidden="true">{playState ? "Ⅱ" : "▶"}</span>
                                {playState ? "Pause match" : "Resume match"}
                            </button>
                            {new URLSearchParams(window.location.search).has("career_id") && (
                                <span className="rounded-full border border-emerald-300/20 bg-emerald-300/[0.06] px-3 py-2 text-xs font-medium text-emerald-100/80">
                                    {playState ? "Live match" : "Match paused"} · {Math.floor(minuteState)}′
                                </span>
                            )}
                        </div>
                    )}

                    <div className="text-center pt-6">
                        {minuteState === 0 ? (
                            <div className="mx-auto w-full max-w-sm space-y-3">
                                {isGeneratingMatch && (
                                    <div className="space-y-2" role="status" aria-live="polite">
                                        <p className="text-sm text-white/80">Generating match… the match engine is working.</p>
                                        <div
                                            className="h-2 w-full overflow-hidden rounded-full bg-white/15"
                                            aria-label="Generating match"
                                        >
                                            <div className="watch-match-loading h-full w-1/3 rounded-full bg-white" />
                                        </div>
                                    </div>
                                )}
                                {isGeneratingMatch && showAroundGrounds && (
                                    <div className="fixed bottom-6 right-6 z-50 w-[min(390px,calc(100vw-2rem))] rounded-xl border border-white/20 bg-[#111318]/95 p-4 text-left shadow-2xl backdrop-blur-md">
                                        <div className="mb-3 flex items-start justify-between gap-3">
                                            <div>
                                                <p className="text-sm font-semibold">Around the grounds</p>
                                                <p className="text-xs text-white/60">
                                                    {store.fixture.at(0)?.league} · GW {store.fixture.at(0)?.gw}
                                                </p>
                                            </div>
                                            <div className="flex items-center gap-2">
                                                <span className="rounded-full bg-white/10 px-2.5 py-1 text-xs text-white/80">
                                                    {otherMatchResults.length} {otherMatchResults.length === 1 ? "final" : "finals"}
                                                </span>
                                                <button
                                                    type="button"
                                                    aria-label="Close Around the grounds"
                                                    className="rounded-md px-2 py-1 text-white/60 hover:bg-white/10 hover:text-white"
                                                    onClick={() => setShowAroundGrounds(false)}
                                                >
                                                    ×
                                                </button>
                                            </div>
                                        </div>
                                        {otherMatchResults.length > 0 ? (
                                            <div className="max-h-56 space-y-2 overflow-y-auto pr-1">
                                                {otherMatchResults.map((result) => (
                                                    <div
                                                        key={result.id}
                                                        className="flex items-center justify-between gap-3 rounded-lg bg-white/5 px-3 py-2 text-xs"
                                                    >
                                                        <span className="min-w-0 flex-1 truncate text-right">{result.home}</span>
                                                        <span className="shrink-0 rounded-md bg-white/10 px-2 py-1 font-semibold tabular-nums">
                                                            {result.home_score} - {result.away_score}
                                                        </span>
                                                        <span className="min-w-0 flex-1 truncate text-left">{result.away}</span>
                                                        <span className="shrink-0 text-[10px] uppercase tracking-wide text-white/50">FT</span>
                                                    </div>
                                                ))}
                                            </div>
                                        ) : (
                                            <p className="py-3 text-center text-xs text-white/55">
                                                Waiting for the other matches to finish…
                                            </p>
                                        )}
                                    </div>
                                )}
                                {isGeneratingMatch && !showAroundGrounds && (
                                    <button
                                        type="button"
                                        className="fixed bottom-6 right-6 z-50 rounded-full border border-white/20 bg-[#111318]/95 px-4 py-2 text-xs font-semibold text-white shadow-xl backdrop-blur-md hover:bg-white/10"
                                        onClick={() => setShowAroundGrounds(true)}
                                    >
                                        Around the grounds · {otherMatchResults.length}
                                    </button>
                                )}
                                {matchSetupError && (
                                    <div role="alert" className="space-y-2">
                                        <p className="text-sm text-red-400">{matchSetupError}</p>
                                        {new URLSearchParams(window.location.search).has("career_id") && (
                                            <Link to="/" className="inline-flex text-xs text-emerald-200 hover:text-emerald-100">Return to headquarters and edit your tactics →</Link>
                                        )}
                                    </div>
                                )}
                                {playError && <p className="text-sm text-red-400">{playError}</p>}
                                <div className="flex flex-wrap justify-center gap-3">
                                    <button
                                        className="rounded-full bg-emerald-300 px-5 py-2 text-sm font-semibold text-[#07110d] transition hover:bg-emerald-200 disabled:cursor-wait disabled:opacity-60"
                                        onClick={() => onPlay(false)}
                                        disabled={isGeneratingMatch || !!matchSetupError || !store.match.at(0)}
                                    >
                                        {isGeneratingMatch ? "Preparing…" : "Watch Live"}
                                    </button>
                                    <button
                                        className="rounded-full border border-white/20 px-5 py-2 text-sm text-white/75 transition hover:border-white/40 hover:bg-white/10 disabled:cursor-wait disabled:opacity-40"
                                        onClick={() => onPlay(true)}
                                        disabled={isGeneratingMatch || !!matchSetupError || !store.match.at(0)}
                                    >
                                        Simulate
                                    </button>
                                </div>
                            </div>
                        ) : null}

                        {minuteState === 94?
                         <button className="mr-3 rounded-full border border-white/20 px-5 py-2 text-sm hover:bg-white hover:text-g-black duration-200" onClick={() => setShowMatchReport(true)}>Match report</button> : null}

                        {minuteState === 94?
                         <Link to="/">
                             <button className="py-2 w-[100px] bg-g-black rounded-full text-sm hover:bg-white hover:text-g-black duration-200">Done</button>
                         </Link> : null}

                    </div>

                </div>
            </div>

            {showMatchReport && minuteState >= fullTime && store.match.at(0) && (
                <MatchReport
                    match={store.match.at(0)!}
                    homeImage={store.fixture.at(0)?.home_image}
                    awayImage={store.fixture.at(0)?.away_image}
                    onClose={() => setShowMatchReport(false)}
                />
            )}

            {activeGoalHighlight && (
                <GoalHighlightModal
                    highlight={activeGoalHighlight}
                    match={store.match.at(0)}
                    onClose={() => {
                        setActiveGoalHighlight(null);
                        if (minuteState < fullTime) setPlayState(true);
                    }}
                />
            )}

            {/* Stadium Background */}
            <StadiumBackground />
        </div>
    );
}


export default Watch;
