import React, { useCallback, useEffect, useState } from "react";
import { fetchCareerAcademy, promoteCareerAcademyProspect } from "../../api/manager";
import type { CareerAcademyData, CareerAcademyProspect } from "../../api/manager";

interface Props { careerId: number; onBack: () => void; }

const ManagerAcademy: React.FC<Props> = ({ careerId, onBack }) => {
  const [academy, setAcademy] = useState<CareerAcademyData | null>(null);
  const [loading, setLoading] = useState(true);
  const [busyId, setBusyId] = useState<number | null>(null);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [selectedAge, setSelectedAge] = useState(15);

  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try { setAcademy(await fetchCareerAcademy(careerId)); }
    catch (e) { setError(e instanceof Error ? e.message : "Unable to load the academy."); }
    finally { setLoading(false); }
  }, [careerId]);

  useEffect(() => { void load(); }, [load]);

  const promote = async (prospect: CareerAcademyProspect) => {
    if (!prospect.can_promote || busyId !== null) return;
    setBusyId(prospect.id);
    setError("");
    setMessage("");
    try {
      const result = await promoteCareerAcademyProspect(careerId, prospect.id);
      setMessage(result.message);
      await load();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Unable to promote this prospect.");
    } finally { setBusyId(null); }
  };

  const prospects = academy?.prospects || [];
  const ageGroups = (academy?.age_groups || [15, 16, 17, 18]).map((age) => ({
    age,
    players: prospects.filter((prospect) => prospect.age === age),
  }));
  const selectedGroup = ageGroups.find((group) => group.age === selectedAge) || ageGroups[0];
  const age = selectedGroup?.age;
  const players = selectedGroup?.players || [];
  return (
    <main className="min-h-screen bg-[#080d0c] px-5 py-7 text-white sm:px-8 lg:px-10 lg:py-9">
      <div className="mx-auto w-full max-w-[1400px] space-y-6">
      <header className="flex flex-wrap items-center justify-between gap-4 border-b border-white/[0.07] pb-6">
        <div className="flex items-center gap-4">
          <button type="button" onClick={onBack} className="rounded-xl border border-white/[0.09] px-3 py-2 text-xs text-white/65 transition hover:bg-white/[0.05] hover:text-white">← Workspace</button>
          <div>
            <p className="text-[10px] font-semibold uppercase tracking-[0.22em] text-emerald-200/65">Player development</p>
            <h1 className="mt-1 text-2xl font-semibold tracking-tight">Youth academy</h1>
            <p className="mt-1 text-sm text-white/45">{academy?.club || "Your club"} · {prospects.length}/44 prospects</p>
          </div>
        </div>
        <div className="rounded-xl border border-white/[0.08] bg-white/[0.025] px-4 py-3">
          <p className="text-[10px] text-white/40">Promotion policy</p>
          <p className="mt-1 text-xs font-medium text-white/80">Players become eligible at age 16</p>
        </div>
      </header>
      {message && <p role="status" className="rounded-xl border border-emerald-300/20 bg-emerald-300/[0.06] px-4 py-3 text-xs text-emerald-100">{message}</p>}
      {error && <p role="alert" className="rounded-xl border border-rose-300/20 bg-rose-300/[0.06] px-4 py-3 text-xs text-rose-200">{error}</p>}
      {loading ? <p className="py-12 text-center text-sm text-white/40">Loading academy prospects…</p> : (
        <div className="space-y-5">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <p className="text-[10px] font-semibold uppercase tracking-[0.18em] text-emerald-200/60">Age group</p>
              <p className="mt-1 text-xs text-white/40">Choose a squad to view its prospects.</p>
            </div>
            <select
              aria-label="Academy age group"
              value={selectedAge}
              onChange={(event) => setSelectedAge(Number(event.currentTarget.value))}
              className="rounded-lg border border-white/[0.10] bg-[#17221e] px-4 py-2.5 text-sm text-white outline-none focus:border-emerald-200/40"
            >
              {ageGroups.map(({ age }) => <option key={age} value={age}>U{age}</option>)}
            </select>
          </div>
          {selectedGroup && (
            <section key={selectedGroup.age}>
              <div className="mb-3 flex items-end justify-between border-b border-white/[0.07] pb-3">
                <div>
                  <p className="text-[10px] font-semibold uppercase tracking-[0.18em] text-emerald-200/60">Youth development</p>
                  <h2 className="mt-1 text-lg font-semibold">Age {age}</h2>
                </div>
                <span className="text-[10px] text-white/40">{players.length}/11 positions</span>
              </div>
              <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
          {players.map((prospect) => (
            <article key={prospect.id} className="rounded-2xl border border-white/[0.08] bg-[#101917] p-5">
              <div className="flex items-start gap-3">
                <div className="flex h-[76px] w-[76px] shrink-0 items-end justify-center overflow-hidden rounded-xl border border-emerald-200/[0.10] bg-gradient-to-b from-[#1b3029] to-[#101917]">
                  <img
                    src="http://localhost:8000/static/players/images/pre_gen_faces/pre-gen.png"
                    alt={`${prospect.name} academy portrait`}
                    loading="lazy"
                    className="h-full w-full object-cover object-center"
                  />
                </div>
                <div className="min-w-0 flex-1">
                  <p className="text-[10px] font-semibold uppercase tracking-[0.18em] text-emerald-200/60">{prospect.position} · {prospect.age} years · Born {prospect.birth_year}</p>
                  <h3 className="mt-2 truncate text-base font-semibold text-white/90">{prospect.name}</h3>
                  <p className="mt-1 text-[10px] text-white/35">{prospect.height} cm · {prospect.strong_foot} foot</p>
                </div>
                <div className="shrink-0 text-right">
                  <p className="text-2xl font-semibold tabular-nums text-emerald-200">{prospect.overall.toFixed(1)}</p>
                  <p className="text-[9px] uppercase tracking-wider text-white/35">Current</p>
                </div>
              </div>
              <div className="mt-5 grid grid-cols-2 gap-2">
                <div className="rounded-lg bg-black/20 p-3">
                  <p className="text-[9px] uppercase tracking-wider text-white/35">Potential</p>
                  <p className="mt-1 text-sm font-semibold text-white/85">{prospect.potential.toFixed(1)}<span className="ml-1 text-[9px] font-normal text-white/35">/ 10</span></p>
                </div>
                <div className="rounded-lg bg-black/20 p-3">
                  <p className="text-[9px] uppercase tracking-wider text-white/35">Status</p>
                  <p className="mt-1 text-sm font-semibold text-white/85">{prospect.can_promote ? "Promotion eligible" : "Development"}</p>
                </div>
              </div>
              <div className="mt-4 flex flex-wrap gap-1.5">
                {Object.entries(prospect.attributes).slice(0, 6).map(([key, value]) => (
                  <span key={key} className="rounded-md border border-white/[0.06] bg-white/[0.025] px-2 py-1 text-[9px] text-white/45">{key.replace("_", " ")} <strong className="ml-1 text-white/75">{value.toFixed(1)}</strong></span>
                ))}
              </div>
              <button type="button" disabled={!prospect.can_promote || busyId !== null} onClick={() => void promote(prospect)} className="mt-5 w-full rounded-lg border border-emerald-300/20 bg-emerald-300/[0.08] px-3 py-2.5 text-xs font-semibold text-emerald-100 transition hover:bg-emerald-300/[0.14] disabled:cursor-not-allowed disabled:border-white/[0.06] disabled:bg-white/[0.025] disabled:text-white/25">
                {busyId === prospect.id ? "Promoting…" : prospect.can_promote ? "Promote to senior squad" : "Available from age 16"}
              </button>
            </article>
          ))}
              </div>
            </section>
          )}
        </div>
      )}
      <p className="text-[10px] leading-5 text-white/30">Academy prospects are separate from the senior squad and do not count toward the 40-player limit. Promoting one creates a senior player and immediately fills the vacated academy position with a newly generated prospect in the same position.</p>
      </div>
    </main>
  );
};

export default ManagerAcademy;
