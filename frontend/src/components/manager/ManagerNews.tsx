import React, { useEffect, useState } from "react";
import { fetchManagerMoves, ManagerMove } from "../../api/manager";
import { serverUrl } from "../../utils/utils";

const imageUrl = (value: string) => value
  ? value.startsWith("http") ? value : `${serverUrl}${value}`
  : "";

const formatDate = (value: string) => {
  const date = new Date(value);
  return Number.isNaN(date.getTime())
    ? "Recent appointment"
    : date.toLocaleString("en-GB", { day: "numeric", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit" });
};

const initials = (name: string) => name
  .split(/\\s+/)
  .filter(Boolean)
  .slice(0, 2)
  .map((part) => part[0])
  .join("")
  .toUpperCase();

const ManagerNews: React.FC<{ onBack: () => void }> = ({ onBack }) => {
  const [moves, setMoves] = useState<ManagerMove[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    fetchManagerMoves()
      .then((data) => { if (active) setMoves(data); })
      .catch((reason: Error) => { if (active) setError(reason.message); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, []);

  return (
    <main className="relative min-h-screen overflow-hidden bg-[#080d0c] text-white">
      <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(ellipse_at_75%_0%,rgba(16,185,129,0.12),transparent_36%)]" />
      <div className="relative mx-auto min-h-screen w-full max-w-[1200px] px-5 py-7 sm:px-8 lg:px-10 lg:py-9">
        <header className="flex flex-wrap items-end justify-between gap-5 border-b border-white/[0.07] pb-6">
          <div>
            <button type="button" onClick={onBack} className="mb-5 inline-flex items-center gap-2 text-xs text-white/45 transition hover:text-white">
              <span aria-hidden="true">←</span> Back to headquarters
            </button>
            <p className="text-[10px] font-semibold uppercase tracking-[0.22em] text-emerald-200/65">Touchline · Career world</p>
            <h1 className="mt-2 text-3xl font-semibold tracking-tight sm:text-4xl">Manager movements</h1>
            <p className="mt-2 max-w-xl text-sm leading-6 text-white/40">Confirmed changes in the dugout. See who has left, who has been appointed and where.</p>
          </div>
          <div className="min-w-[116px] rounded-2xl border border-white/[0.08] bg-white/[0.025] px-4 py-3">
            <p className="text-[9px] font-semibold uppercase tracking-[0.16em] text-white/35">Appointments</p>
            <p className="mt-1 text-2xl font-semibold tabular-nums text-emerald-200">{moves.length}</p>
          </div>
        </header>

        <section className="mt-7">
          <div className="mb-4 flex items-center justify-between">
            <div>
              <p className="text-[10px] font-semibold uppercase tracking-[0.18em] text-white/30">The managerial carousel</p>
              <h2 className="mt-1 text-lg font-semibold">Hires &amp; departures</h2>
            </div>
            <span className="hidden rounded-full border border-emerald-300/15 bg-emerald-300/[0.06] px-3 py-1.5 text-[9px] font-semibold uppercase tracking-wider text-emerald-100/70 sm:inline-flex">Career updates</span>
          </div>

          {loading ? (
            <div className="rounded-2xl border border-white/[0.07] bg-[#101917] px-5 py-14 text-center text-sm text-white/40">Loading managerial changes…</div>
          ) : error ? (
            <div role="alert" className="rounded-2xl border border-rose-300/15 bg-rose-300/[0.04] px-5 py-8 text-sm text-rose-200/80">{error}</div>
          ) : moves.length ? (
            <div className="space-y-3">
              {moves.map((move) => (
                <article key={move.id} className="group relative overflow-hidden rounded-2xl border border-white/[0.08] bg-[#101917] p-4 transition hover:border-emerald-300/20 hover:bg-[#111d19] sm:p-5">
                  <div className="pointer-events-none absolute inset-y-0 left-0 w-1 bg-gradient-to-b from-emerald-300/70 via-emerald-300/20 to-transparent opacity-70" />
                  <div className="flex flex-wrap items-center justify-between gap-3 border-b border-white/[0.06] pb-4">
                    <div className="flex min-w-0 items-center gap-3">
                      <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl border border-white/[0.07] bg-black/20 p-2">
                        {imageUrl(move.club_image) ? <img src={imageUrl(move.club_image)} alt="" className="h-full w-full object-contain" /> : <span className="text-sm font-bold text-white/45">{initials(move.club)}</span>}
                      </div>
                      <div className="min-w-0">
                        <p className="truncate text-sm font-semibold text-white">{move.club}</p>
                        <p className="mt-0.5 text-[10px] text-white/35">{move.season} season · {formatDate(move.created_at)}</p>
                      </div>
                    </div>
                    <span className="rounded-full border border-emerald-300/20 bg-emerald-300/[0.08] px-3 py-1.5 text-[9px] font-semibold uppercase tracking-[0.14em] text-emerald-100">New appointment</span>
                  </div>

                  <div className="grid items-center gap-3 pt-4 sm:grid-cols-[minmax(0,1fr)_auto_minmax(0,1fr)]">
                    <ManagerProfile
                      name={move.previous_manager || "Previous manager"}
                      image={move.previous_manager_image}
                      label="Sacked"
                      tone="rose"
                      align="left"
                    />
                    <div className="flex items-center justify-center gap-2 py-1 sm:flex-col sm:py-0">
                      <span className="h-px w-7 bg-white/10 sm:h-7 sm:w-px" />
                      <span className="rounded-full border border-white/[0.08] bg-black/20 px-3 py-1.5 text-[9px] font-bold uppercase tracking-wider text-white/45">Replaced by</span>
                      <span className="h-px w-7 bg-white/10 sm:h-7 sm:w-px" />
                    </div>
                    <ManagerProfile
                      name={move.appointed_manager || "New manager"}
                      image={move.appointed_manager_image}
                      label="Hired"
                      tone="emerald"
                      align="right"
                    />
                  </div>
                </article>
              ))}
            </div>
          ) : (
            <div className="rounded-2xl border border-dashed border-white/[0.1] bg-white/[0.015] px-6 py-16 text-center">
              <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl border border-white/[0.08] bg-white/[0.035] text-xl text-white/35">↔</div>
              <h3 className="mt-4 text-sm font-semibold text-white/75">No managerial changes yet</h3>
              <p className="mx-auto mt-2 max-w-md text-xs leading-5 text-white/40">When a club parts ways with its manager and appoints a replacement, the move will appear here.</p>
            </div>
          )}
        </section>
        <p className="mt-10 border-t border-white/[0.06] pt-5 text-[10px] text-white/25">TOUCHLINE · MANAGER MOVEMENTS</p>
      </div>
    </main>
  );
};

const ManagerProfile: React.FC<{
  name: string;
  image: string;
  label: string;
  tone: "rose" | "emerald";
  align: "left" | "right";
}> = ({ name, image, label, tone, align }) => {
  const src = imageUrl(image);
  const isOutgoing = tone === "rose";
  return (
    <div className={`flex min-w-0 items-center gap-3 rounded-xl border px-3 py-3 ${isOutgoing ? "border-rose-300/10 bg-rose-300/[0.035]" : "border-emerald-300/10 bg-emerald-300/[0.045]"} ${align === "right" ? "sm:flex-row-reverse sm:text-right" : ""}`}>
      <div className={`h-14 w-14 shrink-0 overflow-hidden rounded-xl border bg-black/25 ${isOutgoing ? "border-rose-300/15" : "border-emerald-300/15"}`}>
        {src ? <img src={src} alt="" className="h-full w-full object-cover object-top" /> : <div className="flex h-full items-center justify-center text-sm font-semibold text-white/50">{initials(name)}</div>}
      </div>
      <div className="min-w-0 flex-1">
        <p className={`text-[9px] font-semibold uppercase tracking-[0.16em] ${isOutgoing ? "text-rose-200/65" : "text-emerald-200/70"}`}>{label}</p>
        <p className="mt-1 break-words text-sm font-semibold leading-5 text-white/90">{name}</p>
        <p className="mt-1 text-[9px] text-white/30">{isOutgoing ? "Dismissed by the club" : "Appointed by the club"}</p>
      </div>
    </div>
  );
};

export default ManagerNews;
