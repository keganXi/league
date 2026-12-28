import React, { useEffect, useState } from "react";

// api
import { fetchAllFixtures, fetchTable } from "../../api/clubs";
import { fetchPlayerTable } from "../../api/player";

// zustand
import useStore from "../../store/store";
import { Fixture } from "../../store/fixture";
import { Table } from "../../store/table";
import { Player } from "../../store/player";

// components
import { SelectPlayerStats } from "../Select";
import SkipSimulation from "./SkipSimulation";

// utils
import {
  LeagueChoices,
  LeagueChoicesList,
  mediaUrl,
  serverUrl,
} from "../../utils/utils";

const FixtureList: React.FC<Fixture> = (props) => {
  return (
    <div className="justify-center flex flex-col items-center gap-2">
      {(props.cup_name || props.cup_round) && (
        <div className="text-xs text-amber-300 font-semibold tracking-wide">
          {props.cup_name || "Cup"}{props.cup_round ? ` · ${props.cup_round}` : ""}
        </div>
      )}
      <div className="space-x-8 text-md w-[500px] flex">
        <div>
          <span>H</span>
        </div>

        <div className="w-full text-left">
          <span>{props.home}</span>
        </div>

        {props.played ? (
          <div className="flex space-x-2.5 text-sm">
            <span>{props.home_score}</span>
            <span>|</span>
            <span>{props.away_score}</span>
          </div>
        ) : (
          <div>
            <span>v</span>
          </div>
        )}

        <div className="w-full text-right">
          <span>{props.away}</span>
        </div>

        <div>
          <span>A</span>
        </div>
      </div>
    </div>
  );
};

const LeagueTable: React.FC<{ league: string | undefined }> = (props) => {
  const store = useStore();
  const league = props.league;

  useEffect(() => {
    fetchTable(props.league).then((data) => {
      store.loadTable(data); // load table.
    });
  }, []);

  const tableData: React.FC<Table> = (props, idx) => {
    let position = "";
    switch (league) {
      case LeagueChoices.CHAMPIONSHIP:
        if (idx === 2 || idx === 20) {
          position = "border-b";
        } else if (idx === 0) {
          position = "bg-gradient-to-r from-blue-500";
        }
        break;
      case LeagueChoices.PREMIER_LEAGUE:
      case LeagueChoices.LA_LIGA:
      case LeagueChoices.BUNDESLIGA:
        if (idx < 5) {
          position = "bg-sky-500/10 border-l-2 border-sky-400/70";
        }
        if (idx === 4) {
          position += " border-b-2 border-sky-400";
        }
        if (idx === 0) {
          position = "bg-gradient-to-r from-indigo-500 via-purple-500 to-pink-500 border-l-2 border-sky-400";
        }
        break;
      default:
        if (idx === 4 || idx === 16) {
          position = "border-b";
        } else if (idx === 0) {
          position =
            "bg-gradient-to-r from-indigo-500 via-purple-500 to-pink-500";
        }
        break;
    }

    return (
      <tr className={position}>
        <td className="py-6">{(idx += 1)}</td>
        <td>
          <img
            src={mediaUrl.concat(props.image)}
            className="h-[37px] w-[30px]"
            alt={props.club}
          />
        </td>
        <td>{props.club}</td>
        <td className="text-center pr-3">{props.gp}</td>
        <td className="text-center pr-3">{props.wins}</td>
        <td className="text-center pr-3">{props.loses}</td>
        <td className="text-center pr-3">{props.draws}</td>
        <td className="text-center pr-3">{props.ga}</td>
        <td className="text-center pr-3">{props.gf}</td>
        <td className="text-center pr-3">{props.gd}</td>
        <td className="text-center pr-3">{props.pts}</td>
      </tr>
    );
  };

  return (
    <div className="justify-center flex text-md">
      <table className="w-[700px]">
        <thead>
          <th scope="col" className="text-right pr-3"></th>
          <th scope="col" className="text-right pr-3"></th>
          <th scope="col" className="text-right pr-3"></th>
          <th scope="col" className="text-center pr-3">
            P
          </th>
          <th scope="col" className="text-center pr-3">
            W
          </th>
          <th scope="col" className="text-center pr-3">
            L
          </th>
          <th scope="col" className="text-center pr-3">
            D
          </th>
          <th scope="col" className="text-center pr-3">
            Ga
          </th>
          <th scope="col" className="text-center pr-3">
            Gf
          </th>
          <th scope="col" className="text-center pr-3">
            Gd
          </th>
          <th scope="col" className="text-center pr-3">
            Pts
          </th>
        </thead>

        <tbody>{store.table.map((item, idx) => tableData(item, idx))}</tbody>
      </table>
    </div>
  );
};

const TopScorers: React.FC<{ league: LeagueChoices | string }> = (props) => {
  const store = useStore();

  useEffect(() => {
    fetchPlayerTable("scorers", props.league).then((data) => {
      store.loadPlayer(data); // load table.
    });
  }, []);

  const topScorersData: React.FC<Player> = (props, idx) => {
    return (
      <tr>
        <td>{(idx += 1)}</td>
        <td>{props.full_name}</td>
        {/* <td >{props.club}</td> */}
        <td className="text-center">{props.goals}</td>
      </tr>
    );
  };

  return (
    <div className="justify-center flex text-md">
      <table className="w-[700px]">
        <thead>
          <th></th>
          <th></th>
          {/* <th className="text-left">Club</th> */}
          <th className="text-center">Goals</th>
        </thead>

        <tbody>
          {store.player.map((item, idx) => topScorersData(item, idx))}
        </tbody>
      </table>
    </div>
  );
};

const ShotConversion: React.FC<{ league: LeagueChoices | string }> = (
  props,
) => {
  const store = useStore();

  useEffect(() => {
    fetchPlayerTable("shot-conversion", props.league).then((data) => {
      store.loadPlayer(data); // load table.
    });
  }, []);

  const shotConversionData: React.FC<Player> = (props, idx) => {
    const shotConversionPerc = (props.goals / props.shots) * 100;

    return (
      <tr>
        <td>{(idx += 1)}</td>
        <td>{props.full_name}</td>
        {/* <td >{props.club}</td> */}
        <td className="text-center">{Math.round(shotConversionPerc)}%</td>
        <td className="text-center">{props.shots}</td>
      </tr>
    );
  };

  return (
    <div className="justify-center flex text-md">
      <table className="w-[700px]">
        <thead>
          <th></th>
          <th></th>
          {/* <th className="text-left">Club</th> */}
          <th className="text-center">Shot Conversion</th>
          <th className="text-center">Shots</th>
        </thead>

        <tbody>
          {store.player.map((item, idx) => shotConversionData(item, idx))}
        </tbody>
      </table>
    </div>
  );
};

const DribbleSuccessRate: React.FC<{ league: LeagueChoices | string }> = (
  props,
) => {
  const store = useStore();

  useEffect(() => {
    fetchPlayerTable("dribble-success-rate", props.league).then((data) => {
      console.log(data)
      store.loadPlayer(data); // load table.
    });
  }, []);

  const dribbleData: React.FC<Player> = (props, idx) => {
    const dribblePerc = (props.dribbles_complete / props.dribbles) * 100;

    console.log(props)

    return (
      <tr>
        <td>{(idx += 1)}</td>
        <td>{props.full_name}</td>
        {/* <td >{props.club}</td> */}
        <td className="text-center">{Math.round(dribblePerc)}%</td>
        <td className="text-center">{props.dribbles}</td>
      </tr>
    );
  };

  return (
    <div className="justify-center flex text-md">
      <table className="w-[700px]">
        <thead>
          <th></th>
          <th></th>
          {/* <th className="text-left">Club</th> */}
          <th className="text-center">Dribble Success Rate</th>
          <th className="text-center">Dribbles</th>
        </thead>

        <tbody>
          {store.player.map((item, idx) => dribbleData(item, idx))}
        </tbody>
      </table>
    </div>
  );
};

const TopAssists: React.FC<{ league: LeagueChoices | string }> = (props) => {
  const store = useStore();

  useEffect(() => {
    fetchPlayerTable("assists", props.league).then((data) => {
      store.loadPlayer(data); // load table.
    });
  }, []);

  const topAssistsData: React.FC<Player> = (props, idx) => {
    return (
      <tr>
        <td>{(idx += 1)}</td>
        <td>{props.full_name}</td>
        {/* <td >{props.club}</td> */}
        <td className="text-center">{props.assists}</td>
      </tr>
    );
  };

  return (
    <div className="justify-center flex text-md">
      <table className="w-[700px]">
        <thead>
          <th></th>
          <th></th>
          {/* <th className="text-left">Club</th> */}
          <th className="text-center">Assists</th>
        </thead>

        <tbody>
          {store.player.map((item, idx) => topAssistsData(item, idx))}
        </tbody>
      </table>
    </div>
  );
};

const TopForm: React.FC<{ league: LeagueChoices | string }> = (props) => {
  const store = useStore();

  useEffect(() => {
    fetchPlayerTable("form", props.league).then((data) => {
      store.loadPlayer(data); // load table.
    });
  }, []);

  const topFormData: React.FC<Player> = (props, idx) => {
    return (
      <tr>
        <td>{(idx += 1)}</td>
        <td>{props.full_name}</td>
        {/* <td >{props.club}</td> */}
        <td className="text-center text-sm">{props.form_rating}</td>
      </tr>
    );
  };

  return (
    <div className="justify-center flex text-md">
      <table className="w-[700px]">
        <thead>
          <th></th>
          <th></th>
          {/* <th className="text-left">Club</th> */}
          <th className="text-center">Form</th>
        </thead>

        <tbody>{store.player.map((item, idx) => topFormData(item, idx))}</tbody>
      </table>
    </div>
  );
};


const MidfieldForm: React.FC<{ league: LeagueChoices | string }> = (props) => {
  const store = useStore();

  useEffect(() => {
    fetchPlayerTable("midfield-form", props.league).then((data) => {
      store.loadPlayer(data); // load table.
    });
  }, []);

  const topFormData: React.FC<Player> = (props, idx) => {
    return (
      <tr>
        <td>{(idx += 1)}</td>
        <td>{props.full_name}</td>
        {/* <td >{props.club}</td> */}
        <td className="text-center text-sm">{props.form_rating}</td>
      </tr>
    );
  };

  return (
    <div className="justify-center flex text-md">
      <table className="w-[700px]">
        <thead>
          <th></th>
          <th></th>
          {/* <th className="text-left">Club</th> */}
          <th className="text-center">Midfield Form</th>
        </thead>

        <tbody>{store.player.map((item, idx) => topFormData(item, idx))}</tbody>
      </table>
    </div>
  );
};



const PlayerMetricTable: React.FC<{ league: LeagueChoices | string; option: string }> = ({ league, option }) => {
  const store = useStore();
  useEffect(() => {
    fetchPlayerTable(option as any, league).then((data) => store.loadPlayer(data));
  }, [league, option]);

  const columns: Record<string, { heading: string; value: (player: Player) => string | number }[]> = {
    "Most Tackles": [{ heading: "Tackles", value: (p) => p.tackles ?? 0 }],
    "Most Chance Creation": [{ heading: "Chances Created", value: (p) => p.chance_creation ?? 0 }],
    "Highest xG + xA": [{ heading: "xG + xA", value: (p) => Number(p.xg_xa ?? 0).toFixed(2) }],
    "Defensive Contributions": [
      { heading: "Tackles", value: (p) => p.tackles ?? 0 },
      { heading: "Interceptions", value: (p) => p.interceptions ?? 0 },
      { heading: "Total", value: (p) => p.defensive_contributions ?? 0 },
    ],
    "Progressive Pass Success Rate": [
      { heading: "Success Rate", value: (p) => `${Number(p.progressive_pass_success_rate ?? 0).toFixed(1)}%` },
      { heading: "Completed", value: (p) => p.progressive_passes ?? 0 },
      { heading: "Attempts", value: (p) => p.progressive_pass_attempts ?? 0 },
    ],
    "Progressive Carry Success Rate": [
      { heading: "Success Rate", value: (p) => `${Number(p.progressive_carry_success_rate ?? 0).toFixed(1)}%` },
      { heading: "Completed", value: (p) => p.progressive_carries ?? 0 },
      { heading: "Attempts", value: (p) => p.progressive_carry_attempts ?? 0 },
    ],
  };
  const selectedColumns = columns[option] ?? [];
  return (
    <div className="justify-center flex text-md overflow-x-auto">
      <table className="w-[700px]">
        <thead><tr><th className="text-left">#</th><th className="text-left">Player</th>{selectedColumns.map((col) => <th key={col.heading} className="text-center">{col.heading}</th>)}</tr></thead>
        <tbody>
          {store.player.map((player, index) => (
            <tr key={`${player.full_name}-${index}`}>
              <td>{index + 1}</td><td>{player.full_name}</td>
              {selectedColumns.map((col) => <td key={col.heading} className="text-center">{col.value(player)}</td>)}
            </tr>
          ))}
          {store.player.length === 0 && <tr><td colSpan={2 + selectedColumns.length} className="py-4 text-center text-stone-400">No player statistics recorded yet.</td></tr>}
        </tbody>
      </table>
    </div>
  );
};

const LogFixtures: React.FC = () => {
  const [gwState, setGwState] = useState<number>(1);
  const [fixtureType, setFixtureType] = useState<"league" | "cup">("league");
  const [cupName, setCupName] = useState("all");
  const cupOptions = [
    "all",
    "The FA Cup",
    "Carabao Cup",
    "Audi Cup",
    "Boyle Sports Cup",
    "Emirates Cup",
    "Summer Invitational",
    "Pre-Season Trophy",
  ];
  const [leagueState, setLeagueState] = useState<LeagueChoices | string>(
    LeagueChoices.PREMIER_LEAGUE,
  );
  const competitionOptions = [...LeagueChoicesList, "The FA Cup", "Carabao Cup"];
  const tableOptions: string =
    "Table" || "Top Scorers" || "Top Assists" || "Top Form";
  const [tableAndFixtureState, setTableAndFixtureState] = useState<
    typeof tableOptions | "Fixtures"
  >("Fixtures");
  const store = useStore();
  const seasonDate = `${store.fixture.at(0)?.start}/${store.fixture.at(0)?.end}`;

  useEffect(() => {
    const selectedCup = leagueState === "The FA Cup" || leagueState === "Carabao Cup";
    const nextFixtureType = selectedCup ? "cup" : fixtureType;
    const selectedCupName = selectedCup ? leagueState : cupName;
    fetchAllFixtures(gwState, selectedCup ? LeagueChoices.PREMIER_LEAGUE : leagueState, nextFixtureType, selectedCupName).then((data) => {
      store.loadFixture(data); // load all fixtures.
    });
  }, [gwState, leagueState, fixtureType, cupName]);

  const onPaginateGW = (paginate: "NEXT" | "PREV" = "NEXT") => {
    if (paginate === "PREV") {
      setGwState(gwState === 1 ? gwState : gwState - 1);
    } else {
      setGwState(gwState >= (fixtureType === "cup" ? 8 : 38) ? gwState : gwState + 1);
    }
  };

  const screen = () => {
    switch (tableAndFixtureState) {
      case "Fixtures":
        return store.fixture.map((item) => FixtureList(item));

      case "Table":
        return <LeagueTable league={leagueState} />;

      case "Top Scorers":
        return <TopScorers league={leagueState} />;

      case "Top Assists":
        return <TopAssists league={leagueState} />;

      case "Top Form":
        return <TopForm league={leagueState} />;

      case "Shot Conversion":
        return <ShotConversion league={leagueState} />;

      case "Midfield Form":
        return <MidfieldForm league={leagueState} />;

      case "Dribble Success Rate":
        return <DribbleSuccessRate league={leagueState} />;
      case "Most Tackles":
        return <PlayerMetricTable league={leagueState} option="tackles" />;
      case "Most Chance Creation":
        return <PlayerMetricTable league={leagueState} option="chance-creation" />;
      case "Highest xG + xA":
        return <PlayerMetricTable league={leagueState} option="highest-xga" />;
      case "Defensive Contributions":
        return <PlayerMetricTable league={leagueState} option="defensive-contributions" />;
      case "Progressive Pass Success Rate":
        return <PlayerMetricTable league={leagueState} option="progressive-pass-success-rate" />;
      case "Progressive Carry Success Rate":
        return <PlayerMetricTable league={leagueState} option="progressive-carry-success-rate" />;

      default:
        break;
    }
  };

  return (
    <div>
      <div className="text-center space-y-4">
        <h2 className="text-g-lg font-semibold">{tableAndFixtureState}</h2>
        <h4 className="font-semibold text-md text-center">{seasonDate}</h4>
        {tableAndFixtureState === "Fixtures" && (
          <div className="flex justify-center items-center gap-3 flex-wrap">
            <select
              aria-label="Fixture competition type"
              value={fixtureType}
              onChange={(event) => { setFixtureType(event.currentTarget.value as "league" | "cup"); setGwState(1); }}
              className="text-white bg-stone-800 text-sm rounded-lg px-3 py-2"
            >
              <option value="league">League Fixtures</option>
              <option value="cup">Cup Fixtures</option>
            </select>
            {fixtureType === "cup" && (
              <select
                aria-label="Cup competition"
                value={cupName}
                onChange={(event) => { setCupName(event.currentTarget.value); setGwState(1); }}
                className="text-white bg-stone-800 text-sm rounded-lg px-3 py-2"
              >
                {cupOptions.map((cup) => (
                  <option key={cup} value={cup}>{cup === "all" ? "All Cup Competitions" : cup}</option>
                ))}
              </select>
            )}
          </div>
        )}
        {tableAndFixtureState === "Fixtures" && (
          <h4 className="font-semibold text-md text-center">{fixtureType === "cup" ? `Cup Round ${gwState}` : `Gw ${gwState}`}</h4>
        )}
        <div className="flex space-x-6 justify-center">
          {/* Load Tables */}
          <button
            onClick={() => setTableAndFixtureState("Table")}
            className="px-4 py-1 rounded-full bg-stone-800 text-sm duration-200 hover:bg-white hover:text-stone-800"
          >
            table
          </button>

          {/* Load Fixtures */}
          <button
            onClick={() => setTableAndFixtureState("Fixtures")}
            className="px-4 py-1 rounded-full bg-stone-800 text-sm duration-200 hover:bg-white hover:text-stone-800"
          >
            fixtures
          </button>

          <select
            name="leagues"
            id="leagues"
            className="text-white bg-stone-800 text-sm rounded-full px-2"
            onChange={(e) => {
              const selected = e.currentTarget.value;
              setLeagueState(selected);
              const isCup = selected === "The FA Cup" || selected === "Carabao Cup";
              setFixtureType(isCup ? "cup" : "league");
              if (isCup) setCupName(selected);
              setGwState(1);
            }}
          >
            {competitionOptions.map((item) => (
              <option value={item} key={item}>
                {item}
              </option>
            ))}
          </select>
          <div className="flex items-center gap-2">
            <label htmlFor="player-statistics" className="text-sm font-medium text-stone-300">
              Player Statistics
            </label>
            <SelectPlayerStats setState={setTableAndFixtureState} />
          </div>
        </div>

        {tableAndFixtureState === "Fixtures" && (
          <div className="flex space-x-6 justify-center">
            <button
              onClick={() => onPaginateGW("PREV")}
              className="px-4 py-1 rounded-full bg-stone-800 text-sm duration-200 hover:bg-white hover:text-stone-800"
            >
              prev
            </button>
            <button
              onClick={() => onPaginateGW()}
              className="px-4 py-1 rounded-full bg-stone-800 text-sm duration-200 hover:bg-white hover:text-stone-800"
            >
              next
            </button>
          </div>
        )}
      </div>

      {tableAndFixtureState === "Fixtures" && fixtureType === "league" && (
        <SkipSimulation
          onComplete={async () => {
            const data = await fetchAllFixtures(gwState, leagueState, fixtureType, cupName);
            store.loadFixture(data);
          }}
        />
      )}

      <div className="space-y-6 pt-12">{screen()}</div>
    </div>
  );
};

export default LogFixtures;
