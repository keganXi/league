import React, { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { fetchClubs } from "../api/clubs";
import { Club } from "../store/club";
import { mediaUrl } from "../utils/utils";

const Trophy = ({ tone = "gold" }: { tone?: "gold" | "silver" | "bronze" }) => {
  const colors = {
    gold: { light: "#fff0a6", mid: "#d9a83e", dark: "#80531b" },
    silver: { light: "#ffffff", mid: "#aebbc8", dark: "#536273" },
    bronze: { light: "#ffd0a0", mid: "#b87542", dark: "#653b25" },
  }[tone];

  return (
    <svg viewBox="0 0 150 190" className="h-36 w-32 drop-shadow-[0_18px_18px_rgba(0,0,0,0.55)]" role="img" aria-label="Decorative trophy model">
      <defs>
        <linearGradient id={`cup-${tone}`} x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor={colors.light} />
          <stop offset="28%" stopColor={colors.mid} />
          <stop offset="48%" stopColor={colors.light} />
          <stop offset="72%" stopColor={colors.dark} />
          <stop offset="100%" stopColor={colors.mid} />
        </linearGradient>
        <linearGradient id={`base-${tone}`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor={colors.light} />
          <stop offset="100%" stopColor={colors.dark} />
        </linearGradient>
      </defs>
      <ellipse cx="75" cy="174" rx="39" ry="7" fill="#000" opacity=".35" />
      <path d="M48 26 C48 8 102 8 102 26 L96 86 C93 111 57 111 54 86 Z" fill={`url(#cup-${tone})`} stroke={colors.light} strokeWidth="2" />
      <path d="M49 34 C19 20 14 48 30 66 C37 75 47 73 56 68 M101 34 C131 20 136 48 120 66 C113 75 103 73 94 68" fill="none" stroke={`url(#cup-${tone})`} strokeWidth="10" strokeLinecap="round" />
      <path d="M56 106 L94 106 L88 139 L62 139 Z" fill={`url(#cup-${tone})`} />
      <path d="M58 138 L92 138 L99 153 L51 153 Z" fill={`url(#base-${tone})`} />
      <path d="M45 153 L105 153 L112 168 L38 168 Z" fill={`url(#base-${tone})`} stroke={colors.light} strokeWidth="1.5" />
      <path d="M61 42 Q75 33 89 42" fill="none" stroke="#fff" opacity=".55" strokeWidth="3" />
      <circle cx="75" cy="68" r="9" fill="#fff" opacity=".2" />
    </svg>
  );
};

const TrophyCabinet: React.FC = () => {
  const { clubId } = useParams<{ clubId: string }>();
  const navigate = useNavigate();
  const [club, setClub] = useState<Club | undefined>();
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    if (!clubId) {
      setError("No club was selected.");
      setLoading(false);
      return;
    }
    fetchClubs(undefined, Number(clubId))
      .then((data) => {
        if (!active) return;
        const selected = data?.club?.[0];
        if (selected) setClub(selected);
        else setError("We couldn't find that club.");
      })
      .catch(() => {
        if (active) setError("Unable to load this club's cabinet.");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => { active = false; };
  }, [clubId]);

  return (
    <main className="relative min-h-[540px] overflow-hidden rounded-2xl border border-white/10 bg-[#080d16] text-white">
      <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(ellipse_at_50%_8%,rgba(199,158,75,0.2),transparent_42%),linear-gradient(145deg,#101b2a,#080d16_55%,#171321)]" />
      <div className="pointer-events-none absolute inset-0 opacity-[0.08] bg-[linear-gradient(90deg,transparent_49.8%,#fff_50%,transparent_50.2%)]" />
      <div className="relative z-10 p-6 md:p-9">
        <button onClick={() => navigate(-1)} className="mb-7 rounded-full border border-white/15 bg-white/5 px-4 py-2 text-xs uppercase tracking-[0.18em] text-white/75 transition hover:bg-white/10">
          ← Back to overview
        </button>

        {loading ? (
          <div className="py-28 text-center text-sm text-white/60">Opening the cabinet…</div>
        ) : error || !club ? (
          <div className="py-24 text-center">
            <p className="text-lg font-semibold">{error || "Club unavailable"}</p>
            <button onClick={() => navigate("/")} className="mt-5 rounded-lg bg-amber-500 px-5 py-2 text-sm font-semibold text-black">Return to overview</button>
          </div>
        ) : (
          <>
            <header className="mb-8 flex flex-col items-center gap-4 text-center">
              <div className="flex h-20 w-20 items-center justify-center rounded-full border border-amber-200/30 bg-white/5 p-3 shadow-[0_0_45px_rgba(218,173,83,0.16)]">
                <img src={mediaUrl.concat(club.image || "")} alt={club.name} className="max-h-full max-w-full object-contain" />
              </div>
              <div>
                <p className="text-[10px] font-semibold uppercase tracking-[0.42em] text-amber-200/75">Club honours room</p>
                <h1 className="mt-2 text-3xl font-bold tracking-wide md:text-4xl">{club.name}</h1>
                <p className="mt-2 text-xs uppercase tracking-[0.22em] text-white/45">{club.league} · {club.stadium}</p>
              </div>
            </header>

            <section className="relative mx-auto max-w-5xl rounded-[28px] border border-amber-100/20 bg-gradient-to-b from-white/[0.12] via-white/[0.045] to-white/[0.02] p-4 shadow-[0_30px_80px_rgba(0,0,0,0.55),inset_0_1px_0_rgba(255,255,255,0.2)] backdrop-blur-xl md:p-7">
              <div className="pointer-events-none absolute inset-x-5 top-3 h-16 rounded-full bg-amber-200/10 blur-2xl" />
              <div className="relative overflow-hidden rounded-2xl border border-white/10 bg-[#080d15]/80 px-4 pb-7 pt-6">
                <div className="mb-6 flex items-center justify-between border-b border-amber-100/15 pb-4">
                  <div>
                    <p className="text-[10px] uppercase tracking-[0.35em] text-amber-200/70">The collection</p>
                    <h2 className="mt-1 text-lg font-semibold tracking-wide">A history in silverware</h2>
                  </div>
                  <span className="rounded-full border border-amber-200/20 bg-amber-200/10 px-3 py-1 text-[9px] uppercase tracking-[0.18em] text-amber-100/80">3D cabinet preview</span>
                </div>

                <div className="grid gap-5 md:grid-cols-3">
                  {[
                    { title: "League honours", subtitle: "Domestic league titles", tone: "gold" as const },
                    { title: "Domestic cups", subtitle: "Cup competitions", tone: "silver" as const },
                    { title: "European honours", subtitle: "Continental competitions", tone: "bronze" as const },
                  ].map((item) => (
                    <div key={item.title} className="group relative flex min-h-[250px] flex-col items-center justify-end overflow-hidden rounded-xl border border-white/10 bg-gradient-to-b from-white/[0.08] to-black/30 px-3 pb-5 pt-4 shadow-[inset_0_1px_0_rgba(255,255,255,0.1)]">
                      <div className="pointer-events-none absolute inset-x-3 top-3 h-28 rounded-full bg-amber-100/[0.07] blur-2xl transition group-hover:bg-amber-100/[0.12]" />
                      <div className="relative z-10 flex h-40 items-end justify-center [perspective:700px]">
                        <div className="origin-bottom transition duration-500 group-hover:-rotate-y-6 group-hover:scale-105 [transform:rotateY(-12deg)]">
                          <Trophy tone={item.tone} />
                        </div>
                      </div>
                      <div className="relative z-10 mt-2 h-2 w-full rounded-full bg-gradient-to-b from-[#d8c08b] via-[#77613b] to-[#292319] shadow-[0_7px_14px_rgba(0,0,0,0.65)]" />
                      <p className="mt-4 text-sm font-semibold tracking-wide">{item.title}</p>
                      <p className="mt-1 text-[10px] text-white/40">{item.subtitle}</p>
                      <p className="mt-3 rounded-full border border-white/10 px-3 py-1 text-[9px] uppercase tracking-[0.16em] text-white/35">Honours history not connected yet</p>
                    </div>
                  ))}
                </div>

                <div className="mt-6 flex items-center justify-center gap-3">
                  <span className="h-px flex-1 bg-gradient-to-r from-transparent to-amber-200/30" />
                  <span className="text-[9px] uppercase tracking-[0.35em] text-amber-100/40">Club legacy</span>
                  <span className="h-px flex-1 bg-gradient-to-l from-transparent to-amber-200/30" />
                </div>
              </div>
              <div className="pointer-events-none absolute inset-y-5 left-3 w-2 rounded-full bg-gradient-to-r from-white/20 to-transparent opacity-40" />
              <div className="pointer-events-none absolute inset-y-5 right-3 w-2 rounded-full bg-gradient-to-l from-white/20 to-transparent opacity-40" />
            </section>

            <p className="mx-auto mt-5 max-w-2xl text-center text-[11px] leading-5 text-white/40">
              This is the cabinet design preview. Trophy models are decorative placeholders until the simulator has a club honours record to populate each shelf.
            </p>
          </>
        )}
      </div>
    </main>
  );
};

export default TrophyCabinet;
