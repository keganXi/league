import React, { useEffect, useMemo, useState } from "react";
import { CareerPlayer, CareerStart, fetchCareerSquad } from "../../api/manager";
import { serverUrl } from "../../utils/utils";

interface Props { career: CareerStart; onBack: () => void; }

const groups: Record<string, string[]> = {
  All: [],
  Goalkeepers: ["GK"],
  Defenders: ["CB", "RCB", "LCB", "RB", "LB", "RWB", "LWB"],
  Midfielders: ["CDM", "RCDM", "LCDM", "CM", "RCM", "LCM", "CAM", "LAM", "RAM"],
  Forwards: ["ST", "LS", "RS", "LW", "RW", "LM", "RM"],
};
const imageUrl = (path: string) => path ? (path.startsWith("http") ? path : `${serverUrl}${path}`) : "";
const attrLabel = (key: string) => key.replace(/_/g, " ").replace(/^./, (v) => v.toUpperCase());

const ManagerSquad: React.FC<Props> = ({ career, onBack }) => {
  const [players, setPlayers] = useState<CareerPlayer[]>([]);
  const [filter, setFilter] = useState("All");
  const [selected, setSelected] = useState<CareerPlayer | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    fetchCareerSquad(career.career_id).then((data) => { if (active) setPlayers(data); })
      .catch((reason: Error) => { if (active) setError(reason.message); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [career.career_id]);

  const visible = useMemo(() => players.filter((player) => !groups[filter].length || groups[filter].includes(player.position)), [players, filter]);
  const average = players.length ? players.reduce((sum, player) => sum + player.overall, 0) / players.length : 0;

  return (
    <main className="min-h-screen bg-[#080d0c] px-5 py-7 text-white sm:px-8 lg:px-10">
      <div className="mx-auto max-w-[1400px]">
        <button type="button" onClick={onBack} className="mb-7 text-xs text-white/45 transition hover:text-white">← Back to club headquarters</button>
        <header className="flex flex-col justify-between gap-5 border-b border-white/[0.07] pb-6 sm:flex-row sm:items-end">
          <div><p className="text-[10px] font-semibold uppercase tracking-[0.22em] text-emerald-200/75">Squad management</p><h1 className="mt-2 text-3xl font-semibold tracking-tight">{career.club_name}</h1><p className="mt-2 text-sm text-white/40">Review your players, compare their strengths and start shaping your team.</p></div>
          <div className="flex gap-3">
            <div className="rounded-xl border border-white/[0.08] bg-white/[0.025] px-4 py-3"><p className="text-[10px] text-white/35">First-team squad</p><p className="mt-1 text-xl font-semibold">{players.length}</p></div>
            <div className="rounded-xl border border-white/[0.08] bg-white/[0.025] px-4 py-3"><p className="text-[10px] text-white/35">Average overall</p><p className="mt-1 text-xl font-semibold text-emerald-200">{average.toFixed(1)}<span className="ml-1 text-xs text-white/30">/ 10</span></p></div>
          </div>
        </header>

        <div className="mt-6 flex flex-wrap gap-2">
          {Object.keys(groups).map((name) => <button key={name} type="button" onClick={() => setFilter(name)} className={`rounded-lg px-4 py-2 text-xs transition ${filter === name ? "bg-emerald-300 text-[#07110d]" : "border border-white/[0.08] bg-white/[0.025] text-white/55 hover:text-white"}`}>{name}</button>)}
        </div>

        {loading ? <p className="mt-10 text-sm text-white/40">Loading squad…</p> : error ? <p role="alert" className="mt-8 text-sm text-rose-300">{error}</p> : visible.length === 0 ? <p className="mt-8 text-sm text-white/40">No players in this group.</p> :
          <div className="mt-5 grid gap-2 md:grid-cols-2 xl:grid-cols-3">
            {visible.map((player) => <button key={player.id} type="button" onClick={() => setSelected(player)} className="flex items-center gap-4 rounded-xl border border-white/[0.07] bg-white/[0.025] p-3 text-left transition hover:border-emerald-300/25 hover:bg-white/[0.05]">
              <div className="flex h-14 w-14 shrink-0 items-center justify-center overflow-hidden rounded-lg bg-white/[0.06]">{imageUrl(player.image) ? <img src={imageUrl(player.image)} alt="" className="h-full w-full object-cover" /> : <span className="text-lg text-white/35">{player.name.slice(0,1)}</span>}</div>
              <div className="min-w-0 flex-1"><p className="truncate text-sm font-semibold">{player.name}</p><p className="mt-1 text-[10px] text-white/40">{player.position} · {player.age} years · {player.squad_status}</p><div className="mt-2 flex flex-wrap gap-1">{player.traits.slice(0,2).map((trait) => <span key={trait} className="rounded bg-emerald-300/[0.08] px-1.5 py-0.5 text-[9px] text-emerald-100/75">{trait}</span>)}</div></div>
              <div className="text-right"><p className="text-xl font-semibold text-emerald-200">{player.overall.toFixed(1)}</p><p className="mt-1 text-[9px] text-white/30">OVERALL</p></div>
            </button>)}
          </div>}

        {selected && <div className="fixed inset-0 z-40 flex items-center justify-center bg-black/75 p-4 backdrop-blur-sm" onClick={() => setSelected(null)}>
          <section role="dialog" aria-modal="true" aria-label={`${selected.name} player profile`} onClick={(event) => event.stopPropagation()} className="max-h-[90vh] w-full max-w-2xl overflow-y-auto rounded-2xl border border-white/10 bg-[#101917] p-5 shadow-2xl sm:p-7">
            <div className="flex items-start justify-between gap-4"><div className="flex items-center gap-4"><div className="h-20 w-20 overflow-hidden rounded-xl bg-white/10">{imageUrl(selected.image) && <img src={imageUrl(selected.image)} alt="" className="h-full w-full object-cover" />}</div><div><p className="text-[10px] uppercase tracking-[0.18em] text-emerald-200/65">{selected.position} · Age {selected.age}</p><h2 className="mt-1 text-2xl font-semibold">{selected.name}</h2><p className="mt-1 text-xs text-white/40">{selected.squad_status} · {selected.morale}</p></div></div><button type="button" onClick={() => setSelected(null)} className="rounded-lg border border-white/10 px-3 py-2 text-xs text-white/55 hover:text-white">Close</button></div>
            <div className="mt-6 grid grid-cols-3 gap-2"><ProfileMetric label="Overall" value={selected.overall.toFixed(1)} /><ProfileMetric label="Fitness" value={selected.fitness.toFixed(1)} /><ProfileMetric label="Height" value={`${selected.height} cm`} /></div>
            <div className="mt-7"><h3 className="text-sm font-semibold">Player attributes</h3><div className="mt-4 grid gap-x-6 gap-y-3 sm:grid-cols-2">{Object.entries(selected.attributes).map(([key, value]) => <div key={key}><div className="mb-1.5 flex justify-between text-[11px]"><span className="text-white/55">{attrLabel(key)}</span><strong className="text-white/85">{value.toFixed(1)}</strong></div><div className="h-1.5 overflow-hidden rounded-full bg-white/10"><div className="h-full rounded-full bg-emerald-300" style={{ width: `${Math.max(0,Math.min(100,value*10))}%` }} /></div></div>)}</div></div>
            <div className="mt-6 flex flex-wrap gap-2">{selected.traits.map((trait) => <span key={trait} className="rounded-lg border border-emerald-300/15 bg-emerald-300/[0.06] px-3 py-1.5 text-[10px] text-emerald-100">{trait}</span>)}{selected.alternate_positions.map((position) => <span key={position} className="rounded-lg border border-white/10 px-3 py-1.5 text-[10px] text-white/55">{position}</span>)}</div>
          </section>
        </div>}
      </div>
    </main>
  );
};

const ProfileMetric: React.FC<{label:string;value:string}> = ({label,value}) => <div className="rounded-xl bg-black/20 p-3"><p className="text-[10px] text-white/35">{label}</p><p className="mt-1 text-lg font-semibold">{value}</p></div>;

export default ManagerSquad;
