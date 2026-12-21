import React, { useEffect, useState } from "react";
import {
  CareerClub,
  CareerStart,
  CreatedManager,
  fetchCareerClubOptions,
  startCareer,
} from "../../api/manager";
import { serverUrl } from "../../utils/utils";

interface ClubSelectionProps {
  manager: CreatedManager;
  onBack: () => void;
  onComplete: (career: CareerStart) => void;
}

const money = (value: number) =>
  new Intl.NumberFormat("en-GB", {
    style: "currency",
    currency: "GBP",
    maximumFractionDigits: 0,
  }).format(value || 0);

const imageUrl = (value: string) =>
  value ? (value.startsWith("http") ? value : `${serverUrl}${value}`) : "";

const ClubSelection: React.FC<ClubSelectionProps> = ({ manager, onBack, onComplete }) => {
  const [clubs, setClubs] = useState<CareerClub[]>([]);
  const [selectedClub, setSelectedClub] = useState<number | null>(null);
  const [loading, setLoading] = useState(true);
  const [starting, setStarting] = useState(false);
  const [error, setError] = useState("");
  const [emptyMessage, setEmptyMessage] = useState("");

  useEffect(() => {
    let active = true;
    fetchCareerClubOptions(manager.id)
      .then((data) => {
        if (!active) return;
        setClubs(data.clubs);
        setEmptyMessage(data.message);
      })
      .catch((reason: Error) => {
        if (active) setError(reason.message || "Unable to load clubs.");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => { active = false; };
  }, [manager.id]);

  const chooseClub = async () => {
    if (selectedClub === null) return;
    setStarting(true);
    setError("");
    try {
      const career = await startCareer(manager.id, selectedClub);
      onComplete(career);
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Unable to start your career.");
      setStarting(false);
    }
  };

  return (
    <main className="relative z-10 min-h-screen overflow-y-auto px-5 py-10 text-white">
      <div className="pointer-events-none fixed inset-0 bg-[radial-gradient(ellipse_at_80%_12%,rgba(39,174,112,0.13),transparent_38%),linear-gradient(115deg,rgba(5,12,12,0.97),rgba(7,15,17,0.92)_55%,rgba(4,9,12,0.98))]" />
      <div className="relative mx-auto max-w-6xl">
        <button type="button" onClick={onBack} className="mb-8 text-sm text-white/50 transition hover:text-white">← Back to manager profile</button>
        <div className="flex flex-col gap-6 border-b border-white/10 pb-7 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <p className="text-xs font-semibold uppercase tracking-[0.25em] text-emerald-300">Manager career · Step 02</p>
            <h1 className="mt-3 text-4xl font-semibold tracking-tight sm:text-5xl">Your first opportunity.</h1>
            <p className="mt-3 max-w-2xl text-sm leading-6 text-white/50">Your reputation is still low. Clubs will only consider you if your influence matches their expectations.</p>
          </div>
          <div className="rounded-xl border border-emerald-300/20 bg-emerald-300/[0.07] px-5 py-4 sm:min-w-52">
            <p className="text-xs text-white/45">Manager profile</p>
            <p className="mt-1 font-semibold">{manager.name}</p>
            <div className="mt-2 flex items-center gap-3 text-xs text-white/55">
              <span>Overall <strong className="text-white">{manager.overall.toFixed(1)}</strong></span>
              <span>Influence <strong className="text-white">{manager.attributes.influence?.toFixed(1) ?? "2.5"}</strong></span>
            </div>
          </div>
        </div>

        <div className="mt-8 flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-lg font-semibold">Available English clubs</h2>
            <p className="mt-1 text-xs text-white/40">Championship clubs currently within your influence range.</p>
          </div>
          <span className="rounded-full border border-white/10 bg-white/[0.04] px-3 py-1.5 text-xs text-white/55">{clubs.length} opportunities</span>
        </div>

        {loading ? (
          <div className="mt-10 rounded-2xl border border-white/10 bg-white/[0.04] p-10 text-center text-sm text-white/50">Assessing your reputation and available clubs…</div>
        ) : clubs.length === 0 ? (
          <div className="mt-6 rounded-2xl border border-white/10 bg-white/[0.04] p-8">
            <p className="font-medium text-white">No clubs are ready to offer you a job yet.</p>
            <p className="mt-2 text-sm leading-6 text-white/45">{emptyMessage || "Your influence is below the current opportunities in the supported English leagues."}</p>
            <p className="mt-3 text-xs text-white/30">The current database includes the Championship; lower English divisions can be added when their club data is introduced.</p>
          </div>
        ) : (
          <div className="mt-6 grid gap-4 lg:grid-cols-2">
            {clubs.map((club) => {
              const selected = selectedClub === club.id;
              return (
                <button
                  key={club.id}
                  type="button"
                  onClick={() => setSelectedClub(club.id)}
                  className={`rounded-2xl border p-5 text-left transition sm:p-6 ${selected ? "border-emerald-300/60 bg-emerald-300/[0.09] shadow-lg shadow-emerald-950/20" : "border-white/10 bg-white/[0.045] hover:border-white/25 hover:bg-white/[0.07]"}`}
                >
                  <div className="flex items-center gap-4">
                    <div className="flex h-16 w-16 shrink-0 items-center justify-center rounded-xl border border-white/10 bg-black/20 p-2">
                      {club.image ? <img src={imageUrl(club.image)} alt="" className="max-h-full max-w-full object-contain" /> : <span className="text-xl font-semibold text-white/40">{club.name.slice(0, 1)}</span>}
                    </div>
                    <div className="min-w-0 flex-1">
                      <p className="text-[10px] font-semibold uppercase tracking-[0.18em] text-emerald-200/70">{club.league}</p>
                      <h3 className="mt-1 truncate text-xl font-semibold">{club.name}</h3>
                      <p className="mt-1 text-xs text-white/40">Club influence · {club.influence.toFixed(1)}</p>
                    </div>
                    <span className={`flex h-6 w-6 shrink-0 items-center justify-center rounded-full border text-xs ${selected ? "border-emerald-300 bg-emerald-300 text-[#07110d]" : "border-white/20 text-transparent"}`}>✓</span>
                  </div>

                  <div className="mt-6 grid grid-cols-2 gap-3">
                    <div className="rounded-xl bg-black/20 p-3">
                      <p className="text-[10px] uppercase tracking-wider text-white/35">Squad quality</p>
                      <p className="mt-1 text-2xl font-semibold">{club.squad_quality > 0 ? club.squad_quality.toFixed(1) : "—"}<span className="ml-1 text-xs font-normal text-white/35">/ 10</span></p>
                      <p className="mt-1 text-[10px] text-white/35">{club.squad_size} first-team players</p>
                    </div>
                    <div className="rounded-xl bg-black/20 p-3">
                      <p className="text-[10px] uppercase tracking-wider text-white/35">Season objective</p>
                      <p className="mt-1 text-lg font-semibold">{club.objective ? `Top ${club.objective}` : "Not set"}</p>
                      <p className="mt-1 text-[10px] text-white/35">Board expectation</p>
                    </div>
                  </div>

                  <div className="mt-3 rounded-xl border border-white/[0.07] bg-black/15 p-4">
                    <div className="flex items-center justify-between gap-3">
                      <span className="text-xs text-white/45">Club transfer budget</span>
                      <strong className="text-sm">{money(club.transfer_budget)}</strong>
                    </div>
                    <div className="mt-3 flex items-center justify-between gap-3">
                      <span className="text-xs text-emerald-200/75">Your available funds · 25%</span>
                      <strong className="text-base text-emerald-200">{money(club.available_transfer_budget)}</strong>
                    </div>
                    <div className="mt-2 h-1.5 overflow-hidden rounded-full bg-white/10">
                      <div className="h-full w-1/4 rounded-full bg-emerald-300" />
                    </div>
                    <p className="mt-2 text-[10px] leading-4 text-white/30">The board retains control of the remaining 75% until you earn its trust.</p>
                  </div>
                </button>
              );
            })}
          </div>
        )}

        {error && <p role="alert" className="mt-5 text-sm text-rose-300">{error}</p>}
        <div className="mt-8 flex flex-col-reverse gap-3 border-t border-white/10 pt-6 sm:flex-row sm:items-center sm:justify-between">
          <p className="max-w-lg text-xs leading-5 text-white/35">Meet or exceed the board's season objective to improve trust and unlock a larger share of the club's transfer budget.</p>
          <button type="button" disabled={selectedClub === null || starting || loading} onClick={chooseClub} className="flex h-12 items-center justify-center rounded-xl bg-emerald-300 px-7 text-sm font-semibold text-[#07110d] transition hover:bg-emerald-200 disabled:cursor-not-allowed disabled:opacity-35">
            {starting ? "Setting up career…" : "Accept job & start career →"}
          </button>
        </div>
      </div>
    </main>
  );
};

export default ClubSelection;
