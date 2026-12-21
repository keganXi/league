import React, { useEffect, useState } from "react";
import { CareerSave, deleteCareerSave, fetchCareerSaves } from "../../api/manager";
import { serverUrl } from "../../utils/utils";

interface Props {
  onBack: () => void;
  onResume: (save: CareerSave) => void;
}

const imageUrl = (path: string) => path ? (path.startsWith("http") ? path : `${serverUrl}${path}`) : "";

const CareerSaves: React.FC<Props> = ({ onBack, onResume }) => {
  const [saves, setSaves] = useState<CareerSave[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [deletingId, setDeletingId] = useState<number | null>(null);

  const handleDelete = async (save: CareerSave) => {
    const confirmed = window.confirm(`Delete the ${save.club_name} career managed by ${save.manager_name}? This cannot be undone.`);
    if (!confirmed) return;
    setDeletingId(save.career_id);
    setError("");
    try {
      await deleteCareerSave(save.career_id);
      setSaves((current) => current.filter((item) => item.career_id !== save.career_id));
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Unable to delete this career save.");
    } finally {
      setDeletingId(null);
    }
  };

  useEffect(() => {
    let active = true;
    fetchCareerSaves().then((items) => { if (active) setSaves(items); })
      .catch((reason: Error) => { if (active) setError(reason.message); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, []);

  return (
    <main className="relative z-10 flex min-h-screen items-center justify-center overflow-y-auto px-5 py-12 text-white">
      <div className="pointer-events-none fixed inset-0 bg-[radial-gradient(ellipse_at_80%_15%,rgba(39,174,112,0.13),transparent_38%),linear-gradient(115deg,rgba(5,12,12,0.97),rgba(7,15,17,0.94))]" />
      <section className="relative w-full max-w-4xl">
        <button type="button" onClick={onBack} className="mb-8 text-sm text-white/45 hover:text-white">← Back</button>
        <p className="text-[10px] font-semibold uppercase tracking-[0.24em] text-emerald-200">Your football world</p>
        <h1 className="mt-3 text-4xl font-semibold tracking-tight">Career saves</h1>
        <p className="mt-3 text-sm text-white/45">Pick up where you left off. Your manager and club career are saved on the server.</p>
        {loading ? <p className="mt-10 text-sm text-white/45">Loading saved careers…</p> :
          error ? <p role="alert" className="mt-8 text-sm text-rose-300">{error}</p> :
          saves.length === 0 ? <div className="mt-8 rounded-2xl border border-white/10 bg-white/[0.04] p-8"><p className="font-medium">No career saves yet.</p><p className="mt-2 text-sm text-white/45">Start a manager career and it will appear here whenever you return.</p></div> :
          <div className="mt-8 grid gap-3 sm:grid-cols-2">
            {saves.map((save) => (
              <article key={save.career_id} className="rounded-2xl border border-white/10 bg-white/[0.04] p-5 transition hover:border-white/20">
                <button type="button" onClick={() => onResume(save)} className="w-full text-left">
                <div className="flex items-center gap-4">
                  <div className="flex h-14 w-14 shrink-0 items-center justify-center overflow-hidden rounded-xl border border-white/10 bg-black/20">
                    {imageUrl(save.club_image) ? <img src={imageUrl(save.club_image)} alt="" className="h-full w-full object-contain p-2" /> : <span className="text-lg font-semibold text-emerald-200">{save.club_name.slice(0,1)}</span>}
                  </div>
                  <div className="min-w-0 flex-1">
                    <h2 className="truncate text-lg font-semibold">{save.club_name}</h2>
                    <p className="mt-1 text-xs text-white/40">{save.league}</p>
                  </div>
                  <span className="text-emerald-200">→</span>
                </div>
                <div className="mt-5 flex items-center gap-3 border-t border-white/[0.07] pt-4">
                  <div className="h-9 w-9 overflow-hidden rounded-full bg-white/10">
                    {imageUrl(save.manager_image) ? <img src={imageUrl(save.manager_image)} alt="" className="h-full w-full object-cover" /> : <div className="flex h-full items-center justify-center text-xs text-emerald-200">{save.manager_name.slice(0,1)}</div>}
                  </div>
                  <div className="min-w-0 flex-1"><p className="truncate text-xs font-medium">{save.manager_name}</p><p className="mt-1 text-[10px] text-white/35">Manager · {save.manager_overall.toFixed(1)} overall</p></div>
                  <div className="text-right"><p className="text-xs font-semibold text-emerald-200">{save.board_trust}%</p><p className="mt-1 text-[9px] text-white/35">Board trust</p></div>
                </div>
                </button>
                <div className="mt-4 flex justify-end border-t border-white/[0.07] pt-3">
                  <button type="button" onClick={() => handleDelete(save)} disabled={deletingId === save.career_id} className="rounded-lg border border-rose-300/15 px-3 py-2 text-[10px] font-medium text-rose-200/75 transition hover:border-rose-300/40 hover:bg-rose-300/[0.06] hover:text-rose-100 disabled:cursor-wait disabled:opacity-50">
                    {deletingId === save.career_id ? "Deleting…" : "Delete career"}
                  </button>
                </div>
              </article>
            ))}
          </div>}
      </section>
    </main>
  );
};

export default CareerSaves;
