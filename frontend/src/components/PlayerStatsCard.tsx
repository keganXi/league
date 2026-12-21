import React from "react";
// zustand
import useStore from "../store/store";
import { mediaUrl } from "../utils/utils";

// images
import POTM from "../assets/images/potm.png";
import PFA from "../assets/images/pfa.png";

const AlignAttributes: React.FC<{
  key: number;
  title: string;
  rating: number;
  improved: number;
}> = (props) => {
  const attributeImproved =
    props.improved > 0 ? (
      <span className="text-[11px] font-semibold text-green-600 mx-4">
        +{props.improved}
      </span>
    ) : (
      ""
    );

  return (
    <div className="flex" key={props.key}>
      <div className="w-full">
        <p>{props.title}</p>
      </div>

      <div className="w-full">
        <p className="text-right">
          {attributeImproved} {props.rating}
        </p>
      </div>
    </div>
  );
};

const PlayerStatsCard: React.FC = () => {
  const store = useStore();
  const player = store.playerPopUpStats.at(0)?.player;
  const close = () => store.loadPlayerPopUpStats([{ open: false }]);

  type AttributesType = {
    title: string;
    rating: number;
    improved?: number;
  };

  const attributesA: Array<AttributesType> = [
    {
      title: "Goalkeeping",
      rating: player?.gk_overall || 0,
      improved: player?.gk_improved || 0,
    },
    {
      title: "Tackling",
      rating: player?.tackling_overall || 0,
      improved: player?.tackling_improved || 0,
    },
    {
      title: "Interceptions",
      rating: player?.interceptions_overall || 0,
      improved: player?.interceptions_improved || 0,
    },
    {
      title: "Physicality",
      rating: player?.physicality_overall || 0,
      improved: player?.physicality_improved || 0,
    },
    {
      title: "Fitness",
      rating: player?.fitness_overall || 0,
      improved: player?.fitness_improved || 0,
    },
    {
      title: "Passing",
      rating: player?.passing_overall || 0,
      improved: player?.passing_improved || 0,
    },
    {
      title: "Control",
      rating: player?.control_overall || 0,
      improved: player?.control_improved || 0,
    },
    {
      title: "Vision",
      rating: player?.vision_overall || 0,
      improved: player?.vision_improved || 0,
    },
    {
      title: "Stamina",
      rating: player?.stamina_overall || 0,
      improved: player?.stamina_improved || 0,
    },
  ];

  const attributesB: Array<AttributesType> = [
    {
      title: "Positioning",
      rating: player?.positioning_overall || 0,
      improved: player?.positioning_improved || 0,
    },
    {
      title: "Crossing",
      rating: player?.crossing_overall || 0,
      improved: player?.crossing_improved || 0,
    },
    {
      title: "Dribbling",
      rating: player?.dribbling_overall || 0,
      improved: player?.dribbling_improved || 0,
    },
    {
      title: "Speed",
      rating: player?.speed_overall || 0,
      improved: player?.speed_improved || 0,
    },
    {
      title: "Shooting",
      rating: player?.shooting_overall || 0,
      improved: player?.shooting_improved || 0,
    },
    {
      title: "Heading",
      rating: player?.heading_overall || 0,
      improved: player?.heading_improved || 0,
    },
    {
      title: "Finishing",
      rating: player?.finishing_overall || 0,
      improved: player?.finishing_improved || 0,
    },
    {
      title: "Form",
      rating: player?.form_rating || 0,
    },
  ];

  return (
    <div className="absolute justify-center flex w-full left-0">
      <div className="bg-stone-800 w-[900px] rounded-xl bg-opacity-90 p-10 relative text-sm space-y-7">
        <button className="absolute right-5 top-5" onClick={() => close()}>
          Close
        </button>

        <div className="flex border border-1 p-4 rounded-xl border-stone-700">
          <div className="w-full flex space-x-5">
            <img
              src={mediaUrl + player?.image}
              className="rounded-xl w-[85px] h-[105px]"
            />
            <div className="space-y-2">
              <p>{player?.full_name}</p>
              <p>Age: {player?.dob}</p>
              <p className="flex items-center gap-2">
                Market value: &pound;{(player?.market_value ?? 0).toLocaleString()}
                {player?.value_change_percent !== undefined && player.value_change_percent !== 0 && (
                  <span className={`text-xs font-semibold ${player.value_change_percent > 0 ? "text-green-400" : "text-red-400"}`}>
                    {player.value_change_percent > 0 ? "↑" : "↓"} {Math.abs(player.value_change_percent).toFixed(1)}%
                  </span>
                )}
              </p>
              <p>Overall: {player?.overall}</p>
            </div>
          </div>

          <div className="w-full space-y-2">
            <p>Foot: {player?.strong_foot}</p>
            <p>Career Appearances: {player?.apps}</p>
            <p>Career Assists: {player?.assists}</p>
            <p>Career Goals: {player?.goals}</p>
          </div>

          <div className="w-full space-y-2">
            <p>Morale: {player?.morale}</p>
            <p>Height: {player?.height} cm</p>
            <p>Status: {player?.transfer_status}</p>
            <p>Position: {player?.position}</p>
          </div>
        </div>

        <div className="flex space-x-14">
          <div className="w-full space-y-2">
            {attributesA.map((item, key) => (
              <AlignAttributes
                key={key}
                title={item.title}
                rating={item.rating}
                improved={item.improved || 0}
              />
            ))}
          </div>

          <div className="w-full space-y-2">
            {attributesB.map((item, key) => (
              <AlignAttributes
                key={key}
                title={item.title}
                rating={item.rating}
                improved={item.improved || 0}
              />
            ))}
          </div>

          <div className="w-full space-y-5">
            <div className="flex items-center space-x-3">
              <img
                src={POTM}
                className="w-[14px] h-[44px]"
                alt="Player Of The Month"
              />
              <p>Potm</p>
              <p>x{player?.potm_award_history?.length ?? player?.potm_awards ?? 0}</p>
            </div>
            {player?.potm_award_history?.length ? (
              <div className="pl-7 space-y-1 text-xs text-zinc-300">
                {player.potm_award_history.map((award) => (
                  <p key={award.id}>{award.month || `GW ${award.gameweek}`} · {award.start}/{award.end}</p>
                ))}
              </div>
            ) : null}

            <div className="flex items-center space-x-3">
              <img
                src={PFA}
                className="w-[14.5px] h-[44px]"
                alt="PFA player of the season"
              />
              <p>PFA Pots</p>
              <p>x{player?.potm_awards}</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default PlayerStatsCard;
