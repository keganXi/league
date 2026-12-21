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

const PremierLeagueTrophy = () => (
  <svg viewBox="0 0 180 230" className="h-44 w-36 drop-shadow-[0_22px_22px_rgba(0,0,0,0.65)]" role="img" aria-label="Premier League trophy">
    <defs>
      <linearGradient id="pl-silver" x1="0" y1="0" x2="1" y2="0">
        <stop offset="0" stopColor="#53616b" />
        <stop offset=".18" stopColor="#f8fbff" />
        <stop offset=".38" stopColor="#8998a2" />
        <stop offset=".55" stopColor="#ffffff" />
        <stop offset=".78" stopColor="#65747e" />
        <stop offset="1" stopColor="#dce5e9" />
      </linearGradient>
      <linearGradient id="pl-gold" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0" stopColor="#fff2a6" />
        <stop offset=".42" stopColor="#d7a52e" />
        <stop offset=".72" stopColor="#805018" />
        <stop offset="1" stopColor="#f7d56a" />
      </linearGradient>
      <linearGradient id="pl-green" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stopColor="#3d8c70" />
        <stop offset=".5" stopColor="#07513f" />
        <stop offset="1" stopColor="#062e29" />
      </linearGradient>
    </defs>
    <ellipse cx="90" cy="216" rx="53" ry="8" fill="#000" opacity=".45" />
    {/* crown */}
    <path d="M54 34 L44 7 L66 24 L90 2 L114 24 L136 7 L126 34 Z" fill="url(#pl-gold)" stroke="#f9df83" strokeWidth="2" />
    <path d="M54 34 Q90 43 126 34 L121 46 Q90 55 59 46 Z" fill="url(#pl-gold)" />
    {[44,66,90,114,136].map((x,i)=><circle key={i} cx={x} cy={i===2?3:(i===0||i===4?8:24)} r="4" fill="#f7dc83" stroke="#8c5e1e" strokeWidth="1"/>)}
    {/* neck and silver cup */}
    <path d="M63 49 Q90 58 117 49 L121 69 L112 82 L68 82 L59 69 Z" fill="url(#pl-silver)" stroke="#e9eff2" strokeWidth="1.5" />
    <path d="M65 80 C56 95 57 130 66 153 Q90 171 114 153 C123 130 124 95 115 80 Z" fill="url(#pl-silver)" stroke="#dce4e8" strokeWidth="1.5" />
    <path d="M74 91 Q90 98 106 91" fill="none" stroke="#fff" strokeWidth="2" opacity=".7" />
    {/* lion-inspired side handles */}
    <path d="M61 67 C37 50 21 65 27 91 C31 108 44 111 55 103 M119 67 C143 50 159 65 153 91 C149 108 136 111 125 103" fill="none" stroke="url(#pl-gold)" strokeWidth="8" strokeLinecap="round" />
    <path d="M26 85 Q17 79 21 70 Q29 66 34 74 M154 85 Q163 79 159 70 Q151 66 146 74" fill="none" stroke="#f5d77c" strokeWidth="3" strokeLinecap="round" />
    {/* blue competition ribbons */}
    <path d="M32 79 L18 174 L32 181 L45 83 Z" fill="#3188c7" stroke="#a8d9f5" strokeWidth="1" />
    <path d="M148 79 L162 174 L148 181 L135 83 Z" fill="#3188c7" stroke="#a8d9f5" strokeWidth="1" />
    <g fill="#fff" fontSize="6.5" fontWeight="bold" textAnchor="middle">
      <text transform="translate(30 132) rotate(-82)">PREMIER LEAGUE</text>
      <text transform="translate(150 132) rotate(82)">PREMIER LEAGUE</text>
    </g>
    <path d="M68 153 L112 153 L108 177 L72 177 Z" fill="url(#pl-silver)" />
    <path d="M59 175 L121 175 L130 191 L50 191 Z" fill="url(#pl-green)" stroke="#73b69c" strokeWidth="1.5" />
    <path d="M45 190 L135 190 L142 207 L38 207 Z" fill="url(#pl-green)" stroke="#a4c9b8" strokeWidth="1.5" />
    <path d="M55 195 Q90 200 125 195" fill="none" stroke="#c2e5d5" opacity=".45" strokeWidth="2" />
    <text x="90" y="202" textAnchor="middle" fill="#d9efe5" fontSize="6" letterSpacing="1">CHAMPIONS</text>
    <text x="90" y="119" textAnchor="middle" fill="#42515a" fontSize="8" fontWeight="bold">PREMIER</text>
    <text x="90" y="129" textAnchor="middle" fill="#42515a" fontSize="8" fontWeight="bold">LEAGUE</text>
  </svg>
);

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
    <main className="relative h-[calc(100dvh-5rem)] min-h-0 overflow-hidden rounded-2xl border border-white/10 bg-[#080d16] text-white">
      <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(ellipse_at_50%_8%,rgba(199,158,75,0.2),transparent_42%),linear-gradient(145deg,#101b2a,#080d16_55%,#171321)]" />
      <div className="pointer-events-none absolute inset-0 opacity-[0.08] bg-[linear-gradient(90deg,transparent_49.8%,#fff_50%,transparent_50.2%)]" />
      <div className="relative z-10 flex h-full min-h-0 flex-col p-4 md:p-6">
        <button onClick={() => navigate(-1)} className="mb-3 shrink-0 rounded-full border border-white/15 bg-white/5 px-4 py-2 text-xs uppercase tracking-[0.18em] text-white/75 transition hover:bg-white/10">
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
            <header className="mb-4 flex shrink-0 flex-col items-center gap-2 text-center">
              <div className="flex h-14 w-14 items-center justify-center rounded-full border border-amber-200/30 bg-white/5 p-3 shadow-[0_0_45px_rgba(218,173,83,0.16)]">
                <img src={mediaUrl.concat(club.image || "")} alt={club.name} className="max-h-full max-w-full object-contain" />
              </div>
              <div>
                <p className="text-[10px] font-semibold uppercase tracking-[0.42em] text-amber-200/75">Club honours room</p>
                <h1 className="mt-1 text-2xl font-bold tracking-wide md:text-3xl">{club.name}</h1>
                <p className="mt-1 text-[10px] uppercase tracking-[0.22em] text-white/45">{club.league} · {club.stadium}</p>
              </div>
            </header>

            <section className="relative mx-auto flex min-h-0 w-full max-w-5xl flex-1 flex-col rounded-[28px] border border-amber-100/20 bg-gradient-to-b from-white/[0.12] via-white/[0.045] to-white/[0.02] p-4 shadow-[0_30px_80px_rgba(0,0,0,0.55),inset_0_1px_0_rgba(255,255,255,0.2)] backdrop-blur-xl md:p-7">
              <div className="pointer-events-none absolute inset-x-5 top-3 h-16 rounded-full bg-amber-200/10 blur-2xl" />
              <div className="relative flex min-h-0 flex-1 flex-col overflow-hidden rounded-2xl border border-white/10 bg-[#080d15]/80 px-3 pb-3 pt-3 md:px-4">
                <div className="mb-3 flex shrink-0 items-center justify-between border-b border-amber-100/15 pb-4">
                  <div>
                    <p className="text-[10px] uppercase tracking-[0.35em] text-amber-200/70">The collection</p>
                    <h2 className="mt-1 text-lg font-semibold tracking-wide">A history in silverware</h2>
                  </div>
                  <span className="rounded-full border border-amber-200/20 bg-amber-200/10 px-3 py-1 text-[9px] uppercase tracking-[0.18em] text-amber-100/80">3D cabinet preview</span>
                </div>

                <div className="grid min-h-0 flex-1 grid-cols-3 gap-3 md:gap-5">
                  {[
                    { title: "League honours", subtitle: "Domestic league titles", tone: "gold" as const },
                    { title: "Domestic cups", subtitle: "Cup competitions", tone: "silver" as const },
                    { title: "European honours", subtitle: "Continental competitions", tone: "bronze" as const },
                  ].map((item) => (
                    <div key={item.title} className="group relative flex min-h-0 flex-col items-center justify-end overflow-hidden rounded-xl border border-white/10 bg-gradient-to-b from-white/[0.08] to-black/30 px-3 pb-5 pt-4 shadow-[inset_0_1px_0_rgba(255,255,255,0.1)]">
                      <div className="pointer-events-none absolute inset-x-3 top-3 h-28 rounded-full bg-amber-100/[0.07] blur-2xl transition group-hover:bg-amber-100/[0.12]" />
                      <div className="relative z-10 flex min-h-0 flex-1 items-end justify-center [perspective:700px]">
                        <div className="origin-bottom transition duration-500 group-hover:-rotate-y-6 group-hover:scale-105 [transform:rotateY(-12deg)]">
                          {item.title === "League honours" && club.league === "Premier League" ? <PremierLeagueTrophy /> : <Trophy tone={item.tone} />}
                        </div>
                      </div>
                      <div className="relative z-10 mt-2 h-2 w-full rounded-full bg-gradient-to-b from-[#d8c08b] via-[#77613b] to-[#292319] shadow-[0_7px_14px_rgba(0,0,0,0.65)]" />
                      <p className="mt-4 text-sm font-semibold tracking-wide">{item.title}</p>
                      <p className="mt-1 text-[10px] text-white/40">{item.subtitle}</p>
                      <p className="mt-3 rounded-full border border-white/10 px-3 py-1 text-[9px] uppercase tracking-[0.16em] text-white/35">Honours history not connected yet</p>
                    </div>
                  ))}
                </div>

                <div className="mt-3 flex shrink-0 items-center justify-center gap-3">
                  <span className="h-px flex-1 bg-gradient-to-r from-transparent to-amber-200/30" />
                  <span className="text-[9px] uppercase tracking-[0.35em] text-amber-100/40">Club legacy</span>
                  <span className="h-px flex-1 bg-gradient-to-l from-transparent to-amber-200/30" />
                </div>
              </div>
            </section>

            <p className="mx-auto mt-2 max-w-2xl shrink-0 text-center text-[11px] leading-5 text-white/40">
              This is the cabinet design preview. Trophy models are decorative placeholders until the simulator has a club honours record to populate each shelf.
            </p>
          </>
        )}
      </div>
    </main>
  );
};

export default TrophyCabinet;
