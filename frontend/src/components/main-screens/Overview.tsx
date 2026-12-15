import React, { useEffect, useState } from "react";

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
import { fetchNews, fetchShortlists, ClubShortlist } from "../../api/news";

const SkyNews: React.FC = () => {
  const store = useStore();
  useEffect(() => {
    fetchNews().then((data) => {
      store.loadNews(data);
    })
  }, [])
  return (
    <div className="justify-center flex py-4">
      <div className="space-y-8">
        {store.news.map((item, key) => {
          return(
          <main key={key} className="shadow-lg rounded-lg bg-zinc-900 flex text-white w-[680px] h-[160px]">
            <div className="">
              <img src={PLAwards} alt="background stadium" className="w-[440px] h-[160px] rounded-l-lg" />
            </div>
            <div className="w-full p-6 space-y-3 overflow-y-auto">
                <header className="text-[19px] font-semibold">{item.title}</header>
                {item.news_type === "TRANSFERS" && <span className="inline-block rounded-full bg-emerald-900/60 px-3 py-1 text-[10px] font-semibold tracking-wider text-emerald-300">TRANSFER WATCH</span>}
                <section>
                  <p className="text-sm">{item.content}</p>
                </section>
            </div>
            </main>
          )
        })}

      </div>
    </div>)
    ;
};

const Clubs: React.FC = () => {
  const [clubState, setClubState] = useState<Club>();
  const [clubFormState, setClubFormState] = useState<ClubForm>();
  const [squadState, setSquadState] = useState<Array<Player>>();
  const [managerState, setManagerState] = useState<Manager>();
  const [leagueState, setLeagueState] = useState<string | undefined>(undefined);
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
        <td className="py-3">{props.full_name}</td>
        <td className="text-center text-sm">{props.overall}</td>
        <td className="text-center text-sm">{props.dob}</td>
      </tr>
    );
  };

  return (
    <div className="flex">
      <div className="w-full pt-10 h-[490px] overflow-y-auto">
        <div className="justify-center flex">
          <img
            src={mediaUrl.concat(clubState?.image || "")}
            alt={clubState?.name}
          />
        </div>

        <div className="justify-center flex">
          <div className="w-[440px] flex bg-stone-800 rounded-xl p-4 text-sm">
            <div className="text-center w-full">
              <p>Budget</p>
              <p>&pound;{clubState?.transfer_budget?.toLocaleString()}</p>
            </div>

            <div className="text-center w-full space-y-1">
              <p>Last 5</p>

              <div className="flex justify-center space-x-2">
                {clubFormState?.form.slice(-6, -1).map((item) => (
                  <div
                    className={`w-[20px] h-[20px] ${formColor(item.form)} font-semibold`}
                  >
                    <span className="text-[10px]">{item.form}</span>
                  </div>
                ))}
              </div>
            </div>

            <div className="text-center w-full">
              <p>Objective</p>
              <p>{clubState?.league_objective}</p>
            </div>
          </div>
        </div>

        <div className="px-6 mt-5 flex space-x-6">
          <img
            src={managerState?.image}
            className="h-[50px] w-[40px] rounded-lg"
            alt={managerState?.full_name}
          />
          <div className="text-sm space-y-2">
            <p>{managerState?.full_name}</p>
            <p>Overall - {managerState?.overall}</p>
          </div>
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
              <th>Age</th>
            </thead>

            <tbody>
              {squadState?.map((item) => <PlayerTable {...item} />)}
            </tbody>
          </table>
        </div>
      </div>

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
  const [shortlists, setShortlists] = useState<ClubShortlist[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchShortlists()
      .then(setShortlists)
      .catch((error) => console.error("Unable to load transfer shortlists", error))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="py-8 text-sm text-stone-400">Loading club shortlists...</div>;

  return (
    <div className="py-6 space-y-6">
      <header className="space-y-1">
        <h2 className="text-xl font-semibold">Club transfer shortlists</h2>
        <p className="text-sm text-stone-400">Scouting recommendations based on squad depth, player quality, age profile and club recruitment reach.</p>
      </header>
      {shortlists.length === 0 && (
        <p className="text-sm text-stone-400">No clubs have added players to their shortlist yet. Scouting updates run every five completed gameweeks.</p>
      )}
      <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
        {shortlists.map((shortlist) => (
          <section key={shortlist.id} className="rounded-xl bg-zinc-900 p-5 space-y-4">
            <h3 className="font-semibold">{shortlist.club_name}</h3>
            {shortlist.players.length === 0 ? (
              <p className="text-sm text-stone-500">No players shortlisted.</p>
            ) : (
              <div className="space-y-3">
                {shortlist.players.map((player) => (
                  <article key={player.id} className="flex items-center gap-3 border-b border-stone-800 pb-3 last:border-0">
                    <img src={mediaUrl.concat(player.image || "")} alt={player.full_name} className="h-14 w-11 rounded-md object-cover" />
                    <div className="min-w-0 flex-1">
                      <p className="font-medium truncate">{player.full_name}</p>
                      <p className="text-xs text-stone-400">{player.position} · {player.age} years · {player.overall?.toFixed(1)} OVR · {player.club_name || "Free agent"}</p>
                    </div>
                    <span className="text-xs text-emerald-400">{player.transfer_status}</span>
                  </article>
                ))}
              </div>
            )}
          </section>
        ))}
      </div>
    </div>
  );
};

const Overview: React.FC = () => {
  const [overviewState, setOverviewState] = useState<
    "Sky News" | "Clubs" | "Transfers"
  >("Clubs");
  const buttonStyle = "w-[94px] py-3 hover:bg-g-black italic duration-200";
  const store = useStore();

  const screen = () => {
    switch (overviewState) {
      case "Clubs":
        return <Clubs />;

      case "Transfers":
        return <Transfers />;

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
