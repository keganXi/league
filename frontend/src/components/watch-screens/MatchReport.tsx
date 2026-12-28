import React from "react";
import { Match, PlayerMatchStats, Stats } from "../../store/match";
import { mediaUrl } from "../../utils/utils";

interface Props {
    match: Match;
    homeImage?: string;
    awayImage?: string;
    onClose: () => void;
}

type Award = {
    label: string;
    value: number;
    player: PlayerMatchStats;
    detail: string;
};

const playersFor = (team: Stats): PlayerMatchStats[] => {
    const squad = team.squad;
    const all = [
        ...(squad.goalkeeper || []),
        ...(squad.defence || []),
        ...(squad.midfield || []),
        ...(squad.attack || []),
        ...(squad.subs || []),
    ];
    return all.filter((player, index) =>
        all.findIndex(candidate => candidate.id === player.id) === index
    );
};

const bestAward = (
    players: PlayerMatchStats[],
    label: string,
    detail: string,
    score: (player: PlayerMatchStats) => number
): Award | null => {
    const ranked = players
        .map(player => ({ player, value: score(player) || 0 }))
        .filter(item => item.value > 0)
        .sort((a, b) => b.value - a.value);
    return ranked.length ? { label, detail, player: ranked[0].player, value: ranked[0].value } : null;
};

const rating = (player: PlayerMatchStats) => Number(player.form_stat || 0);

const MatchAward: React.FC<{ award: Award }> = ({ award }) => (
    <div className="flex min-w-0 items-center gap-3 rounded-xl border border-white/10 bg-white/[0.04] p-3">
        <img
            src={"http://localhost:8000".concat(award.player.image || "")}
            alt={award.player.full_name}
            className="h-14 w-14 shrink-0 rounded-lg bg-black/30 object-cover"
        />
        <div className="min-w-0 flex-1">
            <p className="text-[10px] uppercase tracking-[0.16em] text-emerald-300">{award.label}</p>
            <p className="truncate text-sm font-semibold text-white">{award.player.full_name}</p>
            <p className="text-[10px] text-gray-400">{award.detail}</p>
        </div>
        <span className="rounded-lg bg-black/40 px-2 py-1 text-sm font-bold tabular-nums text-white">{award.value}</span>
    </div>
);

const buildAnalysis = (match: Match, home: Stats, away: Stats, homeScore: number, awayScore: number) => {
    const homePasses = home.passes?.total || 0;
    const awayPasses = away.passes?.total || 0;
    const totalPasses = homePasses + awayPasses;
    const homePossession = totalPasses ? Math.round(homePasses / totalPasses * 100) : 50;
    const awayPossession = 100 - homePossession;
    const homeChances = home.chance_creation?.total || 0;
    const awayChances = away.chance_creation?.total || 0;
    const homeShots = home.shots || 0;
    const awayShots = away.shots || 0;
    const homeXg = Number(home.xg || 0);
    const awayXg = Number(away.xg || 0);
    const xgLine = homeXg === awayXg ? "The expected-goals figures were level" : homeXg > awayXg ? home.name + " generated the higher-quality shot opportunities (" + homeXg.toFixed(2) + " xG to " + awayXg.toFixed(2) + ")" : away.name + " generated the higher-quality shot opportunities (" + awayXg.toFixed(2) + " xG to " + homeXg.toFixed(2) + ")";
    const winner = homeScore === awayScore ? "The points were shared" : homeScore > awayScore ? home.name + " took the result" : away.name + " took the result";
    const dominant = homePossession === awayPossession ? "Possession was evenly split" : homePossession > awayPossession ? home.name + " had more of the ball (" + homePossession + "%)" : away.name + " had more of the ball (" + awayPossession + "%)";
    const threat = homeChances === awayChances ? "Both sides created a similar number of recorded openings" : homeChances > awayChances ? home.name + " created more recorded openings (" + homeChances + " to " + awayChances + ")" : away.name + " created more recorded openings (" + awayChances + " to " + homeChances + ")";
    const shotLine = homeShots === awayShots ? "The shot count finished level" : homeShots > awayShots ? home.name + " registered more shots (" + homeShots + " to " + awayShots + ")" : away.name + " registered more shots (" + awayShots + " to " + homeShots + ")";
    const goals = match.timeline.filter(item => (item.commentary || "").toLowerCase().includes("goal"));
    const lateGoals = goals.filter(item => item.min >= 75);
    const managerEvents = match.timeline.filter(item => item.manager_event);
    const homeHasBallButLessThreat = homePossession > awayPossession && homeChances < awayChances;
    const awayHasBallButLessThreat = awayPossession > homePossession && awayChances < homeChances;
    let analyst = "The matchday panel";
    let tacticalTake = "The contest was decided by the balance between territory, chance quality and execution.";
    if (homeShots !== awayShots && Math.abs(homeShots - awayShots) >= 3) {
        analyst = "The former striker";
        const attackingSide = homeShots > awayShots ? home.name : away.name;
        tacticalTake = attackingSide + " found more routes to goal. The difference was how often those attacks ended with an attempt rather than harmless possession.";
    } else if (homeHasBallButLessThreat || awayHasBallButLessThreat) {
        analyst = "The tactical analyst";
        const possessionSide = homeHasBallButLessThreat ? home.name : away.name;
        tacticalTake = possessionSide + " controlled more of the ball, but control did not automatically translate into the better openings. The opposition were able to make their moments count.";
    } else if (managerEvents.length > 0) {
        analyst = "The former midfielder";
        tacticalTake = "The managers' interventions mattered. Changes to roles, shape and personnel helped alter the rhythm as the match developed.";
    }
    const turningPoint = lateGoals.length
        ? "A goal after the 75th minute changed the pressure of the closing stages."
        : goals.length
            ? "The decisive moments came in front of goal; the side that converted its opportunities had the edge."
            : "With no goals to separate the teams, defensive concentration and missed opportunities defined the contest.";
    const tacticalLine = managerEvents.length
        ? "There were " + managerEvents.length + " recorded managerial intervention" + (managerEvents.length === 1 ? "" : "s") + " during the match."
        : "There were no recorded major managerial interventions, so the original plans largely shaped the contest.";
    return {
        analyst,
        headline: winner + ".",
        paragraphs: [dominant + ". " + threat + ". " + xgLine + ".", shotLine + ". " + tacticalTake, turningPoint + " " + tacticalLine],
    };
};

const MatchReport: React.FC<Props> = ({ match, homeImage, awayImage, onClose }) => {
    const [activeTab, setActiveTab] = React.useState<"report" | "stats">("report");
    const home = match.stats.home;
    const away = match.stats.away;
    const homeScore = match.scoreboard?.home_score ?? 0;
    const awayScore = match.scoreboard?.away_score ?? 0;
    const homePlayers = playersFor(home);
    const awayPlayers = playersFor(away);
    const allPlayers = [...homePlayers, ...awayPlayers];
    const appearedAsSub = new Set([
        ...(home.squad.sub_changes || []).map(change => change.on),
        ...(away.squad.sub_changes || []).map(change => change.on),
    ]);
    const manOfTheMatch = allPlayers
        .filter(player => !player.sub || appearedAsSub.has(player.full_name))
        .sort((a, b) => rating(b) - rating(a))[0] || allPlayers[0];
    const awards = [
        bestAward(allPlayers, "Progressive carries", "Successful dribble actions (carry proxy)", player => player.progressive_carries_stat || 0),
        bestAward(allPlayers, "Progressive passes", "Completed through balls", player => player.progressive_passes_stat || 0),
        bestAward(allPlayers, "Dribbles", "Successful take-ons", player => player.dribble_completion || 0),
        bestAward(allPlayers, "Tackles", "Successful one-on-one defensive stops", player => player.tackles_stat || 0),
        bestAward(allPlayers, "Chances created", "Recorded key passes", player => player.chance_creation || 0),
        bestAward(allPlayers, "Most xG created", "Expected assists (xA)", player => player.xa_stat || 0),
    ].filter((award): award is Award => Boolean(award));
    const analysis = buildAnalysis(match, home, away, homeScore, awayScore);
    const analyst = analysis.analyst;

    return (
        <div className="fixed inset-0 z-[100] flex items-center justify-center bg-black/80 p-4 backdrop-blur-sm">
            <section className="max-h-[92vh] w-full max-w-5xl overflow-y-auto rounded-2xl border border-white/10 bg-[#0b1420] text-white shadow-2xl">
                <header className="relative overflow-hidden border-b border-white/10 bg-gradient-to-br from-[#142b35] via-[#101c2a] to-[#0b1420] p-6 md:p-8">
                    <div className="absolute -right-12 -top-20 h-64 w-64 rounded-full bg-emerald-400/10 blur-3xl" />
                    <div className="relative flex items-start justify-between gap-4">
                        <div>
                            <p className="text-[10px] font-bold uppercase tracking-[0.24em] text-emerald-300">Full-time • Match report</p>
                            <h2 className="mt-2 text-2xl font-bold md:text-3xl">The final word</h2>
                            <p className="mt-1 text-xs text-slate-400">Performance awards and post-match analysis</p>
                        </div>
                        <button onClick={onClose} className="rounded-full border border-white/15 px-3 py-1.5 text-xs text-slate-300 transition hover:bg-white/10">Close</button>
                    </div>
                    <div className="relative mt-7 grid grid-cols-[1fr_auto_1fr] items-center gap-3">
                        <div className="flex items-center justify-end gap-3 text-right">
                            <div><p className="text-xs font-semibold md:text-base">{home.name}</p><p className="mt-1 text-[10px] text-slate-400">Home</p></div>
                            {homeImage && <img src={mediaUrl.concat(homeImage)} alt="" className="h-12 w-12 object-contain md:h-16 md:w-16" />}
                        </div>
                        <div className="rounded-xl border border-white/10 bg-black/30 px-4 py-2 text-3xl font-black tabular-nums md:px-6 md:text-4xl">{homeScore}<span className="px-2 text-slate-500">:</span>{awayScore}</div>
                        <div className="flex items-center gap-3">
                            {awayImage && <img src={mediaUrl.concat(awayImage)} alt="" className="h-12 w-12 object-contain md:h-16 md:w-16" />}
                            <div><p className="text-xs font-semibold md:text-base">{away.name}</p><p className="mt-1 text-[10px] text-slate-400">Away</p></div>
                        </div>
                    </div>
                </header>

                <nav className="flex gap-2 border-b border-white/10 px-5 pt-4 md:px-7" aria-label="Post-match sections">
                    <button type="button" role="tab" aria-selected={activeTab === "report"} onClick={() => setActiveTab("report")} className={"rounded-t-lg border-b-2 px-4 py-2 text-xs font-semibold transition " + (activeTab === "report" ? "border-emerald-300 text-emerald-200" : "border-transparent text-slate-400 hover:text-white")}>Report</button>
                    <button type="button" role="tab" aria-selected={activeTab === "stats"} onClick={() => setActiveTab("stats")} className={"rounded-t-lg border-b-2 px-4 py-2 text-xs font-semibold transition " + (activeTab === "stats" ? "border-emerald-300 text-emerald-200" : "border-transparent text-slate-400 hover:text-white")}>Stats</button>
                </nav>

                {activeTab === "report" ? (
                <div className="grid gap-6 p-5 md:grid-cols-[0.9fr_1.1fr] md:p-7">
                    <div className="space-y-5">
                        <div className="rounded-xl border border-amber-300/20 bg-gradient-to-br from-amber-300/10 to-transparent p-4">
                            <p className="text-[10px] font-bold uppercase tracking-[0.2em] text-amber-200">Man of the Match</p>
                            {manOfTheMatch ? (
                                <div className="mt-3 flex items-center gap-4">
                                    <img src={"http://localhost:8000".concat(manOfTheMatch.image || "")} alt={manOfTheMatch.full_name} className="h-24 w-20 rounded-lg bg-black/30 object-cover" />
                                    <div className="min-w-0">
                                        <p className="text-lg font-bold">{manOfTheMatch.full_name}</p>
                                        <p className="text-xs text-slate-400">{manOfTheMatch.match_position || manOfTheMatch.position}</p>
                                        <p className="mt-2 text-2xl font-black text-amber-200">{rating(manOfTheMatch).toFixed(1)} <span className="text-[10px] font-medium text-slate-400">MATCH RATING</span></p>
                                    </div>
                                </div>
                            ) : <p className="mt-3 text-sm text-slate-400">No player rating available.</p>}
                        </div>
                        <div>
                            <div className="mb-3 flex items-center justify-between"><h3 className="text-sm font-bold">Performance leaders</h3><span className="text-[10px] text-slate-500">Match awards</span></div>
                            <div className="space-y-2">
                                {awards.length ? awards.map(award => <MatchAward key={award.label} award={award} />) : <p className="rounded-lg bg-white/5 p-4 text-xs text-slate-400">No individual performance events were recorded for these categories.</p>}
                            </div>
                        </div>
                    </div>

                    <div className="space-y-4">
                        {match.manager_impact?.home && match.manager_impact?.away && (
                            <div className="rounded-xl border border-emerald-300/20 bg-emerald-300/[0.045] p-4 md:p-5">
                                <div className="flex items-center justify-between gap-2">
                                    <p className="text-[10px] font-bold uppercase tracking-[0.2em] text-emerald-300">Manager influence</p>
                                    <span className="text-[9px] text-slate-500">Estimated team output impact</span>
                                </div>
                                <p className="mt-2 text-xs leading-5 text-slate-400">Estimated difference against an average 5/10 manager, based on tactical awareness, game management, man management and influence.</p>
                                <div className="mt-4 grid grid-cols-2 gap-3">
                                    {[
                                        { name: home.name, estimate: match.manager_impact.home },
                                        { name: away.name, estimate: match.manager_impact.away },
                                    ].map(({ name, estimate }) => (
                                        <div key={name} className="rounded-lg bg-black/20 p-3">
                                            <p className="truncate text-xs font-semibold text-white">{name}</p>
                                            <p className={`mt-1 text-2xl font-black tabular-nums ${estimate.output_change_pct >= 0 ? "text-emerald-300" : "text-rose-300"}`}>
                                                {estimate.output_change_pct > 0 ? "+" : ""}{estimate.output_change_pct.toFixed(1)}%
                                            </p>
                                            <p className="mt-1 truncate text-[10px] text-slate-400">{estimate.manager_name} · {estimate.rating.toFixed(1)}/10</p>
                                        </div>
                                    ))}
                                </div>
                            </div>
                        )}

                        {match.win_probability && (
                            <div className="rounded-xl border border-white/10 bg-white/[0.035] p-4 md:p-5">
                                <div className="flex items-center justify-between gap-2">
                                    <p className="text-[10px] font-bold uppercase tracking-[0.2em] text-sky-300">Pre-match prediction</p>
                                    <span className="text-[9px] text-slate-500">Estimated result probability</span>
                                </div>
                                <div className="mt-4 flex h-3 overflow-hidden rounded-full bg-white/10">
                                    <div className="bg-emerald-400" style={{ width: `${match.win_probability.home_win}%` }} />
                                    <div className="bg-slate-400" style={{ width: `${match.win_probability.draw}%` }} />
                                    <div className="bg-sky-400" style={{ width: `${match.win_probability.away_win}%` }} />
                                </div>
                                <div className="mt-3 grid grid-cols-3 gap-2 text-center">
                                    <div>
                                        <p className="text-[9px] text-slate-500">{home.name} win</p>
                                        <p className="mt-1 text-lg font-bold tabular-nums text-emerald-300">{match.win_probability.home_win}%</p>
                                    </div>
                                    <div>
                                        <p className="text-[9px] text-slate-500">Draw</p>
                                        <p className="mt-1 text-lg font-bold tabular-nums text-slate-200">{match.win_probability.draw}%</p>
                                    </div>
                                    <div>
                                        <p className="text-[9px] text-slate-500">{away.name} win</p>
                                        <p className="mt-1 text-lg font-bold tabular-nums text-sky-300">{match.win_probability.away_win}%</p>
                                    </div>
                                </div>
                                <p className="mt-3 text-[10px] leading-4 text-slate-500">Calculated before kickoff from the selected starting XI, player form, manager impact and a home advantage adjustment. These are estimates, not guarantees.</p>
                            </div>
                        )}
                        <div className="rounded-xl border border-white/10 bg-white/[0.035] p-4 md:p-5">
                            <div className="flex items-center justify-between gap-2">
                                <p className="text-[10px] font-bold uppercase tracking-[0.2em] text-emerald-300">The analysis desk</p>
                                <span className="rounded-full border border-white/10 px-2.5 py-1 text-[9px] text-slate-400">{analyst}</span>
                            </div>
                            <h3 className="mt-3 text-xl font-bold">{analysis.headline}</h3>
                            <div className="mt-4 space-y-3 text-sm leading-6 text-slate-300">
                                {analysis.paragraphs.map((paragraph, index) => <p key={index}>{paragraph}</p>)}
                            </div>
                            <p className="mt-5 border-t border-white/10 pt-3 text-[10px] leading-4 text-slate-500">Analysis is generated from the match engine's recorded events and statistics. The analyst label represents an editorial perspective, not a real pundit's endorsement.</p>
                        </div>
                        <div className="grid grid-cols-2 gap-2">
                            <div className="rounded-lg bg-white/[0.04] p-3"><p className="text-[10px] text-slate-500">Expected goals (xG)</p><p className="mt-1 text-xl font-bold">{(home.xg || 0).toFixed(2)} <span className="text-slate-600">—</span> {(away.xg || 0).toFixed(2)}</p></div>
                            <div className="rounded-lg bg-white/[0.04] p-3"><p className="text-[10px] text-slate-500">Expected assists (xA)</p><p className="mt-1 text-xl font-bold">{(home.xa || 0).toFixed(2)} <span className="text-slate-600">—</span> {(away.xa || 0).toFixed(2)}</p></div>
                            <div className="rounded-lg bg-white/[0.04] p-3"><p className="text-[10px] text-slate-500">Shots</p><p className="mt-1 text-xl font-bold">{homeShotsTotal(home)} <span className="text-slate-600">—</span> {homeShotsTotal(away)}</p></div>
                            <div className="rounded-lg bg-white/[0.04] p-3"><p className="text-[10px] text-slate-500">Chances created</p><p className="mt-1 text-xl font-bold">{home.chance_creation.total} <span className="text-slate-600">—</span> {away.chance_creation.total}</p></div>
                            <div className="rounded-lg bg-white/[0.04] p-3"><p className="text-[10px] text-slate-500">Corners</p><p className="mt-1 text-xl font-bold">{home.corners || 0} <span className="text-slate-600">—</span> {away.corners || 0}</p></div>
                            <div className="rounded-lg bg-white/[0.04] p-3"><p className="text-[10px] text-slate-500">Corners against</p><p className="mt-1 text-xl font-bold">{home.corners_against || 0} <span className="text-slate-600">—</span> {away.corners_against || 0}</p></div>
                        </div>
                    </div>
                </div>
                ) : (
                    <div className="p-5 md:p-7">
                        <div className="mb-4">
                            <h3 className="text-sm font-bold text-white">Full-time match statistics</h3>
                            <p className="mt-1 text-xs text-slate-400">Team comparison across the completed match.</p>
                        </div>
                        {(() => {
                            const playerRows = (team: Stats) => {
                                const players = [
                                    ...(team.squad.goalkeeper || []),
                                    ...(team.squad.defence || []),
                                    ...(team.squad.midfield || []),
                                    ...(team.squad.attack || []),
                                    ...(team.squad.subs || []),
                                ];
                                return players.filter((player, index) =>
                                    players.findIndex(candidate => candidate.id === player.id) === index
                                );
                            };
                            const total = (team: Stats, field: string) => playerRows(team).reduce(
                                (sum, player) => sum + Number((player as any)[field] || 0), 0
                            );
                            const passTotal = Number(home.passes?.total || 0) + Number(away.passes?.total || 0);
                            const homePossession = passTotal ? Math.round(Number(home.passes?.total || 0) / passTotal * 100) : 50;
                            const accuracy = (attempts: number, completed: number) =>
                                attempts ? String(Math.round(completed / attempts * 100)) + "%" : "0%";
                            const rows = [
                                { label: "Possession", home: String(homePossession) + "%", away: String(100 - homePossession) + "%" },
                                { label: "Expected goals (xG)", home: Number(home.xg || 0).toFixed(2), away: Number(away.xg || 0).toFixed(2) },
                                { label: "Expected assists (xA)", home: Number(home.xa || 0).toFixed(2), away: Number(away.xa || 0).toFixed(2) },
                                { label: "Assists", home: home.assists?.length || 0, away: away.assists?.length || 0 },
                                { label: "Shots", home: Number(home.shots || 0), away: Number(away.shots || 0) },
                                { label: "Shots on target", home: total(home, "shots_on_target_stat"), away: total(away, "shots_on_target_stat") },
                                { label: "Passes", home: Number(home.passes?.total || 0), away: Number(away.passes?.total || 0) },
                                { label: "Pass accuracy", home: accuracy(Number(home.passes?.total || 0), Number(home.passes?.completion || 0)), away: accuracy(Number(away.passes?.total || 0), Number(away.passes?.completion || 0)) },
                                { label: "Crosses", home: Number(home.crosses?.total || 0), away: Number(away.crosses?.total || 0) },
                                { label: "Cross accuracy", home: accuracy(Number(home.crosses?.total || 0), Number(home.crosses?.completion || 0)), away: accuracy(Number(away.crosses?.total || 0), Number(away.crosses?.completion || 0)) },
                                { label: "Chances created", home: Number(home.chance_creation?.total || 0), away: Number(away.chance_creation?.total || 0) },
                                { label: "Corners", home: Number(home.corners || 0), away: Number(away.corners || 0) },
                                { label: "Corners against", home: Number(home.corners_against || 0), away: Number(away.corners_against || 0) },
                                { label: "Saves", home: total(home, "saves_stat"), away: total(away, "saves_stat") },
                                { label: "Tackles", home: total(home, "tackles_stat"), away: total(away, "tackles_stat") },
                                { label: "Interceptions", home: total(home, "interceptions_stat"), away: total(away, "interceptions_stat") },
                                { label: "Progressive passes", home: total(home, "progressive_passes_stat"), away: total(away, "progressive_passes_stat") },
                                { label: "Progressive carries", home: total(home, "progressive_carries_stat"), away: total(away, "progressive_carries_stat") },
                                { label: "Successful dribbles", home: total(home, "dribble_completion"), away: total(away, "dribble_completion") },
                            ];
                            return (
                                <div className="overflow-hidden rounded-xl border border-white/10">
                                    <div className="grid grid-cols-[minmax(0,1fr)_76px_76px] gap-x-3 bg-white/[0.04] px-4 py-3 text-[10px] font-semibold uppercase tracking-wider text-slate-400 sm:grid-cols-[minmax(0,1fr)_110px_110px]">
                                        <span>Statistic</span><span className="truncate text-right normal-case tracking-normal text-white/75">{home.name}</span><span className="truncate text-right normal-case tracking-normal text-white/75">{away.name}</span>
                                    </div>
                                    <div className="grid grid-cols-[minmax(0,1fr)_76px_76px] gap-x-3 px-4 text-xs sm:grid-cols-[minmax(0,1fr)_110px_110px]">
                                        {rows.map(row => (
                                            <React.Fragment key={row.label}>
                                                <span className="border-t border-white/[0.06] py-3 text-slate-400">{row.label}</span>
                                                <span className="border-t border-white/[0.06] py-3 text-right font-semibold tabular-nums text-white">{row.home}</span>
                                                <span className="border-t border-white/[0.06] py-3 text-right font-semibold tabular-nums text-white">{row.away}</span>
                                            </React.Fragment>
                                        ))}
                                    </div>
                                </div>
                            );
                        })()}
                    </div>
                )}
            </section>
        </div>
    );
};

const homeShotsTotal = (team: Stats) => team.shots || 0;

export default MatchReport;
