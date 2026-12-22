import React, { useEffect, useState } from "react";
import { createPortal } from "react-dom";

// zustand
import useStore from "../../store/store";
import { Club, ClubForm } from "../../store/club";
import { Player } from "../../store/player";
import { Manager } from "../../store/manager";

// api
import { fetchClubs, fetchForm } from "../../api/clubs";
import { fetchManagers } from "../../api/manager";

// images
import PLAwards from "../../assets/images/pl-awards.webp";

// utils
import {
  formColor,
  LeagueChoicesList,
  mediaUrl,
  transferBudget,
} from "../../utils/utils";
import PlayerStatsCard from "../PlayerStatsCard";
import PlayerStyleBadges from "../PlayerStyleBadges";
import Shortlists from "./Shortlists";
import { fetchLeagueAnalysis, fetchNews } from "../../api/news";
import { LeagueAnalysisArticle } from "../../store/news";

const SkyNews: React.FC = () => {
  const store = useStore();
  const [articles, setArticles] = useState<LeagueAnalysisArticle[]>([]);
  const [selectedArticle, setSelectedArticle] = useState<LeagueAnalysisArticle | null>(null);
  const [selectedNewsItem, setSelectedNewsItem] = useState<{ title: string; content: string; season: string; news_type: string } | null>(null);

  useEffect(() => {
    fetchNews().then((data) => store.loadNews(data)).catch(console.error);
    fetchLeagueAnalysis().then(setArticles).catch(console.error);
  }, []);

  const categoryLabels: Record<string, string> = {
    TITLE_RACE: "Title race",
    DARK_HORSE: "Dark horse watch",
    RELEGATION: "Relegation battle",
    PLAYER_OF_THE_MONTH: "Player of the Month",
  };
  const categoryColors: Record<string, string> = {
    TITLE_RACE: "text-amber-300",
    DARK_HORSE: "text-emerald-300",
    RELEGATION: "text-rose-300",
    PLAYER_OF_THE_MONTH: "text-amber-300",
  };
  const categoryLabel = (category: string) => categoryLabels[category] || "League analysis";
  const categoryColor = (category: string) => categoryColors[category] || "text-sky-300";

  return (
    <div className="justify-center flex py-4 text-white">
      <div className="w-full max-w-[900px] space-y-8">
        {articles.map((article) => (
          <button
            key={article.id}
            onClick={() => setSelectedArticle(article)}
            className="w-full text-left shadow-lg rounded-xl bg-zinc-900 border border-zinc-800 hover:border-sky-500/60 transition flex overflow-hidden min-h-[160px]"
          >
            <div className="w-[190px] shrink-0 relative">
              <img src={PLAwards} alt="Stadium" className="absolute inset-0 w-full h-full object-cover" />
              <div className="absolute inset-0 bg-gradient-to-r from-black/20 to-zinc-900/70" />
              <div className="absolute bottom-3 left-4 text-[10px] uppercase tracking-widest text-white/80">Sky Sports panel</div>
            </div>
            <div className="p-5 space-y-2 min-w-0">
              <div className={`text-[10px] uppercase tracking-[0.18em] font-bold ${categoryColor(article.category)}`}>
                {categoryLabel(article.category)} · {article.league} · {article.season}
              </div>
              <header className="text-lg font-semibold">{article.title}</header>
              <p className="text-sm text-zinc-300 leading-relaxed">{article.content}</p>
              <span className="inline-flex items-center gap-2 text-xs text-sky-300 pt-1">Read the panel discussion <span aria-hidden="true">→</span></span>
            </div>
          </button>
        ))}

        {store.news.filter((item) => item.news_type !== "SCOUTING" && !(item.news_type === "AWARDS" && /POTM|Player of the Month/i.test(item.title))).map((item) => (
          <button
            key={item.id}
            type="button"
            onClick={() => setSelectedNewsItem(item)}
            className="shadow-lg rounded-lg bg-zinc-900 border border-zinc-800 hover:border-sky-500/60 transition flex text-white text-left w-full min-h-[140px] overflow-hidden"
          >
            <img src={PLAwards} alt="Stadium" className="w-[190px] object-cover rounded-l-lg shrink-0" />
            <div className="w-full p-6 space-y-3">
              <div className={`text-[10px] uppercase tracking-widest font-bold ${item.news_type === "AWARDS" ? "text-amber-300" : "text-sky-300"}`}>
                {item.news_type === "AWARDS" ? (item.title.toLowerCase().includes("manager of the month") ? "Manager of the Month" : "Monthly Awards") : item.news_type}
              </div>
              <header className="text-[19px] font-semibold text-zinc-50">{item.title}</header>
              <p className="text-sm text-zinc-300">{item.content}</p>
              <span className="inline-flex text-xs text-sky-300">Read story →</span>
            </div>
          </button>
        ))}
        {!articles.length && !store.news.length && (
          <p className="text-sm text-zinc-400 text-center py-12">League analysis will appear once the season has started and fixtures have been played.</p>
        )}
      </div>

      {selectedNewsItem && createPortal(
        <div
          className="fixed inset-0 z-[10000] bg-black/80 flex items-start sm:items-center justify-center overflow-y-auto p-3 sm:p-6"
          onClick={() => setSelectedNewsItem(null)}
        >
          <section
            role="dialog"
            aria-modal="true"
            aria-labelledby="sky-news-award-title"
            className="relative bg-zinc-950 text-zinc-100 border border-zinc-700 rounded-2xl shadow-2xl w-full max-w-[760px] max-h-[calc(100dvh-24px)] sm:max-h-[88dvh] overflow-y-auto my-auto"
            onClick={(event) => event.stopPropagation()}
          >
            <div className="sticky top-0 bg-zinc-950/95 backdrop-blur border-b border-zinc-800 p-6 flex justify-between gap-4">
              <div>
                <p className="text-[10px] uppercase tracking-[0.2em] font-bold text-amber-300">
                  {selectedNewsItem.news_type === "AWARDS" ? "Player of the Month" : selectedNewsItem.news_type}
                </p>
                <h2 id="sky-news-award-title" className="text-xl font-bold mt-2 text-zinc-50">{selectedNewsItem.title}</h2>
                <p className="text-xs text-zinc-400 mt-1">Season {selectedNewsItem.season}</p>
              </div>
              <button onClick={() => setSelectedNewsItem(null)} className="text-zinc-400 hover:text-white text-2xl leading-none" aria-label="Close story">×</button>
            </div>
            <div className="p-6">
              <p className="text-sm text-zinc-200 leading-relaxed">{selectedNewsItem.content}</p>
              {selectedNewsItem.news_type === "AWARDS" && (
                <div className="mt-6 rounded-xl border border-amber-500/20 bg-gradient-to-r from-amber-500/10 to-zinc-900 p-4">
                  <p className="text-xs uppercase tracking-widest text-amber-300 font-bold mb-2">The monthly award</p>
                  <p className="text-sm text-zinc-300">The award recognises the standout performer across the month's completed league fixtures.</p>
                </div>
              )}
            </div>
          </section>
        </div>,
        document.body
      )}

      {selectedArticle && createPortal(
        <div
          className="fixed inset-0 z-[10000] bg-black/80 flex items-start sm:items-center justify-center overflow-y-auto p-3 sm:p-6"
          onClick={() => setSelectedArticle(null)}
        >
          <section
            role="dialog"
            aria-modal="true"
            aria-labelledby="sky-news-dialog-title"
            className="relative bg-zinc-950 text-zinc-100 border border-zinc-700 rounded-2xl shadow-2xl w-full max-w-[1000px] max-h-[calc(100dvh-24px)] sm:max-h-[88dvh] overflow-y-auto my-auto"
            onClick={(event) => event.stopPropagation()}
          >
            <div className="sticky top-0 bg-zinc-950/95 backdrop-blur border-b border-zinc-800 p-6 flex justify-between gap-4">
              <div>
                <p className={`text-[10px] uppercase tracking-[0.2em] font-bold ${categoryColor(selectedArticle.category)}`}>{categoryLabel(selectedArticle.category)} · {selectedArticle.league}</p>
                <h2 id="sky-news-dialog-title" className="text-xl font-bold mt-2 text-zinc-50">{selectedArticle.title}</h2>
                <p className="text-xs text-zinc-400 mt-1">Season {selectedArticle.season} · Latest completed gameweek {selectedArticle.gameweek}</p>
              </div>
              <button onClick={() => setSelectedArticle(null)} className="text-zinc-400 hover:text-white text-2xl leading-none" aria-label="Close discussion">×</button>
            </div>

            <div className="p-6 grid grid-cols-1 lg:grid-cols-[1.4fr_1fr] gap-8">
              <div className="space-y-5">
                <p className="text-sm text-zinc-300 leading-relaxed">{selectedArticle.content}</p>
                <div className="space-y-4">
                  <h3 className="text-xs uppercase tracking-widest text-sky-300 font-bold">The pundits' discussion</h3>
                  {selectedArticle.dialogue.map((line, index) => (
                    <div key={index} className="bg-zinc-900 rounded-xl p-4 border border-zinc-800">
                      <p className="text-xs text-amber-300 font-semibold mb-2">{line.pundit}</p>
                      <p className="text-sm leading-relaxed text-zinc-200">“{line.text}”</p>
                    </div>
                  ))}
                </div>
              </div>

              {selectedArticle.category === "PLAYER_OF_THE_MONTH" && selectedArticle.potm_winner ? (
                <div className="space-y-5">
                  <div className="rounded-2xl border border-amber-500/30 bg-gradient-to-br from-amber-500/15 to-zinc-900 p-5">
                    <p className="text-[10px] uppercase tracking-[0.2em] text-amber-300 font-bold">{selectedArticle.award_month} award winner</p>
                    <p className="text-2xl font-bold text-zinc-50 mt-2">{selectedArticle.potm_winner.name}</p>
                    <p className="text-sm text-zinc-300 mt-1">{selectedArticle.potm_winner.club} · {selectedArticle.potm_winner.position}</p>
                    <p className="text-[11px] text-zinc-400 mt-3">Assessment window: {(selectedArticle.assessment_gameweeks || []).map((gameweek) => `GW${gameweek}`).join(", ") || "recorded award period"}</p>
                    <div className="mt-4 flex items-end gap-2">
                      <span className="text-3xl font-bold text-amber-200">{selectedArticle.potm_winner.form_rating.toFixed(2)}</span>
                      <span className="text-xs text-zinc-400 pb-1">average form across the award assessment window</span>
                    </div>
                  </div>
                  {!!selectedArticle.potm_contenders?.length && (
                    <div>
                      <h3 className="text-xs uppercase tracking-widest text-sky-300 font-bold mb-3">Other leading contenders</h3>
                      {selectedArticle.potm_contenders.map((player) => (
                        <div key={player.name} className="py-3 border-b border-zinc-800">
                          <p className="text-sm font-semibold text-zinc-100">{player.name}</p>
                          <p className="text-xs text-zinc-400">{player.club} · {player.position} · {player.form_rating.toFixed(2)} average form</p>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              ) : (
              <div className="space-y-6">
                <div>
                  <h3 className="text-xs uppercase tracking-widest text-sky-300 font-bold mb-3">League picture</h3>
                  <div className="space-y-2">
                    {selectedArticle.table_snapshot.map((row) => (
                      <div key={row.club} className="bg-zinc-900 rounded-lg p-3 flex items-center gap-3">
                        <span className="text-xs text-zinc-500 w-5">{row.position}</span>
                        <div className="min-w-0 flex-1">
                          <p className="text-sm font-medium truncate text-zinc-100">{row.club}</p>
                          <p className="text-[10px] text-zinc-500">{row.points} pts · GD {row.goal_difference > 0 ? "+" : ""}{row.goal_difference} · Target: {row.objective_label}</p>
                        </div>
                        <span className="text-xs text-zinc-300">{row.form.join(" ") || "—"}</span>
                      </div>
                    ))}
                  </div>
                </div>

                <div>
                  <h3 className="text-xs uppercase tracking-widest text-sky-300 font-bold mb-3">Players shaping the story</h3>
                  {selectedArticle.table_snapshot.flatMap((row) => row.key_players.map((player) => ({ ...player, club: row.club }))).sort((a, b) => (b.goals + b.assists) - (a.goals + a.assists) || b.form_rating - a.form_rating).slice(0, 5).map((player) => (
                    <div key={player.club + player.name} className="py-2 border-b border-zinc-800">
                      <p className="text-sm font-medium text-zinc-100">{player.name} <span className="text-zinc-500">· {player.club}</span></p>
                      <p className="text-[11px] text-zinc-400">{player.goals} goals · {player.assists} assists · {player.appearances} apps · {player.form_rating ? `${player.form_rating} form` : "form n/a"}</p>
                    </div>
                  ))}
                </div>

                <div>
                  <h3 className="text-xs uppercase tracking-widest text-sky-300 font-bold mb-3">Fixtures to watch</h3>
                  {selectedArticle.upcoming_fixtures.slice(0, 5).map((fixture, index) => (
                    <div key={index} className="text-sm py-2 border-b border-zinc-800 flex justify-between gap-3">
                      <span className="text-zinc-500 text-xs">GW{fixture.gameweek}</span>
                      <span className="text-right text-zinc-100">{fixture.home} <span className="text-zinc-500">v</span> {fixture.away}</span>
                    </div>
                  ))}
                </div>
              </div>
              )}
            </div>
          </section>
        </div>,
        document.body
      )}
    </div>
  );
};
const Clubs: React.FC = () => {
  const [clubState, setClubState] = useState<Club>();
  const [clubFormState, setClubFormState] = useState<ClubForm>();
  const [squadState, setSquadState] = useState<Array<Player>>();
  const [managerState, setManagerState] = useState<Manager>();
  const [leagueState, setLeagueState] = useState<string | undefined>(undefined);
  const [honoursView, setHonoursView] = useState<"club" | "manager" | null>(null);
  const store = useStore();

  useEffect(() => {
    let league = leagueState;
    if (leagueState !== undefined) {
      league = leagueState?.toLowerCase().replaceAll(" ", "-");
    }
    console.log(league);
    fetchClubs(league).then((data) => {
      let clubID = "free-agents"
      if (league !== "free-agents") {
        store.loadClubs(data);
        clubID = data[0]["id"];
      }
      console.log(data)
      fetchClubs(league, clubID).then((data) => {
        console.log(data)
        setClubState(data["club"][0]);
        setSquadState(data["squad"]);
      });
      fetchForm(clubID).then((data) => {
        setClubFormState(data);
      });
      if (league !== "free-agents") {
        fetchManagers(Number(clubID)).then((data) => {
          setManagerState(data[0]);
        });
      }
    });
  }, [leagueState]);

  const onClub = (id: number | undefined) => {
    if (id) {
      let league = leagueState;
      if (league !== undefined) {
        league = leagueState?.toLowerCase().replaceAll(" ", "-");
      }
      fetchClubs(league, id).then((data) => {
        setClubState(data["club"][0]);
        setSquadState(data["squad"]);
      });

      fetchForm(id || 0).then((data) => {
        setClubFormState(data);
      });

      fetchManagers(id || 0).then((data) => {
        setManagerState(data[0]);
      });
    } else {
      fetchClubs("free-agent", undefined).then((data) => {
        setClubState(data["club"][0]);
        setSquadState(data["squad"]);
      });
    }
  };

  const ClubTable: React.FC<Club> = (props) => {
    return (
      <tr
        onClick={() => onClub(props.id)}
        className="hover:bg-stone-800 duration-200"
      >
        <td className="py-3 px-4">{props.name}</td>
        <td className="text-center text-sm">{props.influence}</td>
      </tr>
    );
  };

  const PlayerTable: React.FC<Player> = (props) => {
    const onSelectPlayer = () => {
      store.loadPlayerPopUpStats([{ open: true, player: props }]);
    };

    return (
      <tr
        className="hover:bg-stone-800 duration-200"
        onClick={() => onSelectPlayer()}
      >
        <td className="py-3 pl-4">{props.position}</td>
        <td className="py-3">
          <img
            src={mediaUrl.concat(props.image)}
            className="h-[40px] w-[30px] rounded-lg"
            alt={props?.full_name}
          />
        </td>
        <td className="py-3"><div className="flex flex-wrap items-center gap-2"><span>{props.full_name}</span><PlayerStyleBadges badges={props.style_badges} /></div></td>
        <td className="text-center text-sm">{props.overall}</td>
        <td className="text-center text-sm">
          <div className="font-medium">
            &pound;{(props.market_value ?? 0).toLocaleString()}
          </div>
          {props.value_change_percent !== undefined && props.value_change_percent !== 0 && (
            <div className={`text-[11px] font-semibold ${props.value_change_percent > 0 ? "text-green-400" : "text-red-400"}`}>
              {props.value_change_percent > 0 ? "↑" : "↓"} {Math.abs(props.value_change_percent).toFixed(1)}%
            </div>
          )}
        </td>
        <td className="text-center text-sm">{props.dob}</td>
      </tr>
    );
  };

  return (
    <div className="flex">
      <div className="w-full pt-10 h-[490px] overflow-y-auto">
        <div className="justify-center flex">
          <button
            type="button"
            onClick={() => setHonoursView("club")}
            className="rounded-xl hover:ring-2 hover:ring-amber-400/70 transition p-2"
            title="View club honours"
          >
            <img
              src={mediaUrl.concat(clubState?.image || "")}
              alt={clubState?.name}
              className="max-h-[105px] object-contain"
            />
            <span className="block text-[10px] text-amber-300 mt-1">View club honours</span>
          </button>
        </div>
        <div className="justify-center flex">
          <div className="w-[440px] flex bg-stone-800 rounded-xl p-4 text-sm">
            <div className="text-center w-full">
              <p>Budget</p>
              <p>&pound;{clubState?.transfer_budget?.toLocaleString()}</p>
            </div>

            <div className="text-center w-full space-y-1">
              <p>Last 5</p>

              <div className="flex items-center justify-center gap-1.5" aria-label="Last five results">
                {(clubFormState?.form || []).slice(-5).map((item, index) => (
                  <span
                    key={item.gw ?? index}
                    title={`Gameweek ${item.gw}: ${item.form === "W" ? "Win" : item.form === "D" ? "Draw" : "Loss"}`}
                    aria-label={`Gameweek ${item.gw}: ${item.form === "W" ? "Win" : item.form === "D" ? "Draw" : "Loss"}`}
                    className={`flex h-7 w-7 items-center justify-center rounded-md border text-xs font-bold text-white shadow-sm ${formColor(item.form)}`}
                  >
                    {item.form}
                  </span>
                ))}
                {!clubFormState?.form?.length && <span className="text-xs text-white/50">—</span>}
              </div>
            </div>

            <div className="text-center w-full">
              <p>Objective</p>
              <p>{clubState?.league_objective}</p>
            </div>
          </div>
        </div>

        <div className="px-6 mt-5">
          {managerState && (
            <button
              type="button"
              onClick={() => setHonoursView("manager")}
              className="flex items-center gap-4 text-left rounded-xl p-3 -ml-3 hover:bg-stone-800 transition w-full"
              title="View manager honours"
            >
              <img
                src={managerState.image}
                className="h-[58px] w-[44px] rounded-lg object-cover"
                alt={managerState.full_name}
              />
              <div className="text-sm space-y-1">
                <p className="font-semibold">{managerState.full_name}</p>
                <p className="text-zinc-400">Overall - {managerState.overall}</p>
                <p className="text-[10px] text-amber-300">🏆 View manager honours</p>
              </div>
            </button>
          )}
        </div>

        <div className="text-sm pt-10 px-6 space-y-2">
          <div className="flex">
            <div className="w-full">
              <p className="font-semibold">Squad</p>
            </div>

            <div className="w-full">
              <p className="text-right">(depth {squadState?.length})</p>
            </div>
          </div>

          <div className="border-b border-1.5"></div>
          <table className="w-full">
            <thead>
              <th></th>
              <th></th>
              <th></th>
              <th>Ovr</th>
              <th>Value</th>
              <th>Age</th>
            </thead>

            <tbody>
              {squadState?.map((item) => <PlayerTable {...item} />)}
            </tbody>
          </table>
        </div>
      </div>

      {honoursView && (
        <div className="fixed inset-0 z-50 bg-black/75 flex items-center justify-center p-4" onClick={() => setHonoursView(null)}>
          <section className="bg-zinc-950 border border-zinc-700 rounded-2xl shadow-2xl w-full max-w-[480px] max-h-[75vh] overflow-y-auto text-white" onClick={(event) => event.stopPropagation()}>
            <div className="p-5 border-b border-zinc-800 flex items-center justify-between">
              <div>
                <p className="text-[10px] uppercase tracking-[0.2em] text-amber-300">Honours cabinet</p>
                <h2 className="text-xl font-bold mt-1">{honoursView === "club" ? clubState?.name : managerState?.full_name}</h2>
                <p className="text-xs text-zinc-500 mt-1">{honoursView === "club" ? "Club trophies" : "Manager trophies"}</p>
              </div>
              <button onClick={() => setHonoursView(null)} className="text-zinc-400 hover:text-white text-2xl" aria-label="Close honours">×</button>
            </div>
            <div className="p-5">
              {((honoursView === "club" ? clubState?.league_trophies?.length : managerState?.league_trophies?.length) || (honoursView === "manager" ? managerState?.monthly_awards?.length : 0)) ? (
                <div className="space-y-3">
                  {(honoursView === "club" ? clubState?.league_trophies : managerState?.league_trophies)?.map((trophy) => (
                    <div key={trophy.id} className="rounded-xl border border-amber-500/20 bg-gradient-to-r from-amber-500/10 to-zinc-900 p-4 flex items-center gap-4">
                      <span className="text-3xl" aria-hidden="true">🏆</span>
                      <div>
                        <p className="font-semibold text-amber-200">{trophy.trophy_name}</p>
                        <p className="text-sm text-zinc-300">Season {trophy.season_start}/{trophy.season_end}</p>
                        {honoursView === "club" && trophy.manager_name && <p className="text-xs text-zinc-500 mt-1">Won under {trophy.manager_name}</p>}
                        {honoursView === "manager" && trophy.club_name && <p className="text-xs text-zinc-500 mt-1">With {trophy.club_name}</p>}
                      </div>
                    </div>
                  ))}
                  {honoursView === "manager" && managerState?.monthly_awards?.map((award) => (
                    <div key={`motm-${award.id}`} className="rounded-xl border border-sky-500/20 bg-gradient-to-r from-sky-500/10 to-zinc-900 p-4 flex items-center gap-4">
                      <span className="text-3xl" aria-hidden="true">🏆</span>
                      <div>
                        <p className="font-semibold text-sky-200">Manager of the Month · {award.month}</p>
                        <p className="text-sm text-zinc-300">Season {award.start}/{award.end} · GW {award.gameweek}</p>
                        <p className="text-xs text-zinc-400 mt-1">{award.points} points · {award.wins}W {award.draws}D {award.losses}L · GD {award.goals_for - award.goals_against}</p>
                        {award.club_name && <p className="text-xs text-zinc-500 mt-1">With {award.club_name}</p>}
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="py-10 text-center">
                  <span className="text-4xl">🏆</span>
                  <p className="font-semibold mt-3">No honours recorded yet</p>
                  <p className="text-xs text-zinc-500 mt-1">League titles and monthly awards will appear here.</p>
                </div>
              )}
            </div>
          </section>
        </div>
      )}

      {/* List of clubs */}
      <div className="w-full h-[480px] overflow-y-auto">
        <select
          name="leagues"
          id="leagues"
          className="text-g-black bg-white text-sm font-semibold rounded-full p-1"
          onChange={(e) => setLeagueState(e.currentTarget.value)}
        >
          {LeagueChoicesList.map((item) => (
            <option value={item} key={item}>
              {item}
            </option>
          ))}
        </select>

        <table className="w-full">
          <thead>
            <th></th>
            <th>Influence</th>
          </thead>

          <tbody>
            <tr
              className="hover:bg-stone-800 duration-200"
              onClick={() => onClub(undefined)}
            >
              <td className="py-3 px-4">Free Agent</td>
              <td className="text-center text-sm"></td>
            </tr>
            {store.clubs.map((item) => (
              <ClubTable {...item} />
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

const Transfers: React.FC = () => {
  return <div>Transfers</div>;
};

const Overview: React.FC = () => {
  const [overviewState, setOverviewState] = useState<
    "Sky News" | "Clubs" | "Transfers" | "Shortlists"
  >("Clubs");
  const buttonStyle = "w-[94px] py-3 hover:bg-g-black italic duration-200";
  const store = useStore();

  const screen = () => {
    switch (overviewState) {
      case "Clubs":
        return <Clubs />;

      case "Transfers":
        return <Transfers />;

      case "Shortlists":
        return <Shortlists />;

      case "Sky News":
        return <SkyNews />;

      default:
        break;
    }
  };

  return (
    <div>
      {store.playerPopUpStats.at(0)?.open ? <PlayerStatsCard /> : ""}

      <div className="flex bg-stone-800 shadow-xl rounded-xl w-fit ">
        <button
          className={`${buttonStyle} rounded-l-xl`}
          onClick={() => setOverviewState("Clubs")}
        >
          Clubs
        </button>

        <button
          className={buttonStyle}
          onClick={() => setOverviewState("Transfers")}
        >
          Transfers
        </button>

        <button
          className={buttonStyle}
          onClick={() => setOverviewState("Shortlists")}
        >
          Shortlists
        </button>

        <button
          className={`${buttonStyle} rounded-r-xl`}
          onClick={() => setOverviewState("Sky News")}
        >
          Sky News
        </button>
      </div>

      <div className="w-full">{screen()}</div>
    </div>
  );
};

export default Overview;
