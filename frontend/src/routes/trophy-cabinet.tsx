import React, { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { fetchClubs } from "../api/clubs";
import { Club } from "../store/club";
import { mediaUrl } from "../utils/utils";

const Trophy = ({ tone = "gold", premierLeague = false }: { tone?: "gold" | "silver" | "bronze"; premierLeague?: boolean }) => {
  const colors = {
    gold: { light: "#fff0a6", mid: "#d9a83e", dark: "#80531b" },
    silver: { light: "#ffffff", mid: "#aebbc8", dark: "#536273" },
    bronze: { light: "#ffd0a0", mid: "#b87542", dark: "#653b25" },
  }[tone];

  if (premierLeague) {
    return (
      <svg viewBox="0 0 220 300" className="h-52 w-40 drop-shadow-[0_22px_22px_rgba(0,0,0,0.65)]" role="img" aria-label="Three-dimensional Premier League trophy with gold crown, silver cup, lion handles and green malachite base">
        <defs>
          <linearGradient id="pl-silver" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0" stopColor="#53616b" />
            <stop offset=".16" stopColor="#f8fbff" />
            <stop offset=".34" stopColor="#8c9aa4" />
            <stop offset=".52" stopColor="#ffffff" />
            <stop offset=".72" stopColor="#687782" />
            <stop offset=".9" stopColor="#e7edf0" />
            <stop offset="1" stopColor="#48545d" />
          </linearGradient>
          <linearGradient id="pl-gold" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0" stopColor="#fff2ae" />
            <stop offset=".28" stopColor="#c58b27" />
            <stop offset=".5" stopColor="#fff0a0" />
            <stop offset=".78" stopColor="#8d5b13" />
            <stop offset="1" stopColor="#e5b64f" />
          </linearGradient>
          <linearGradient id="pl-green" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0" stopColor="#9ed1a2" />
            <stop offset=".28" stopColor="#176b50" />
            <stop offset=".55" stopColor="#073c35" />
            <stop offset=".78" stopColor="#4c9870" />
            <stop offset="1" stopColor="#092d2c" />
          </linearGradient>
          <linearGradient id="pl-ribbon" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0" stopColor="#c5e9ff" />
            <stop offset=".5" stopColor="#5eaddc" />
            <stop offset="1" stopColor="#d9f1ff" />
          </linearGradient>
          <filter id="pl-glow"><feGaussianBlur stdDeviation="3" /></filter>
        </defs>
        <ellipse cx="110" cy="285" rx="64" ry="9" fill="#000" opacity=".48" />
        {/* flowing league ribbons */}
        <path d="M65 92 C42 125 52 183 40 228 L57 230 C72 184 65 137 82 106 Z" fill="url(#pl-ribbon)" stroke="#e8f7ff" strokeWidth="1.5" />
        <path d="M155 92 C178 125 168 183 180 228 L163 230 C148 184 155 137 138 106 Z" fill="url(#pl-ribbon)" stroke="#e8f7ff" strokeWidth="1.5" />
        <path d="M49 210 L59 213 L54 239 L39 235 Z M171 210 L161 213 L166 239 L181 235 Z" fill="#78b9df" />
        {/* lions and handle frame */}
        <path d="M64 79 C30 61 22 87 40 111 C49 123 59 119 70 111 M156 79 C190 61 198 87 180 111 C171 123 161 119 150 111" fill="none" stroke="url(#pl-gold)" strokeWidth="9" strokeLinecap="round" />
        <path d="M44 76 C35 65 25 70 28 80 L36 87 L28 94 L43 99 L54 91 Z M176 76 C185 65 195 70 192 80 L184 87 L192 94 L177 99 L166 91 Z" fill="url(#pl-gold)" stroke="#ffe6a0" strokeWidth="1.4" />
        <path d="M34 72 L25 62 L38 66 L45 59 L49 74 M186 72 L195 62 L182 66 L175 59 L171 74" fill="none" stroke="#f7d77d" strokeWidth="3" strokeLinecap="round" />
        {/* crown collar */}
        <path d="M72 48 L148 48 L157 66 L63 66 Z" fill="url(#pl-gold)" stroke="#ffe8a0" strokeWidth="2" />
        <path d="M70 48 L78 17 L96 39 L110 7 L124 39 L142 17 L150 48 Z" fill="url(#pl-gold)" stroke="#ffedac" strokeWidth="2" />
        <path d="M78 17 L96 39 L110 7 L124 39 L142 17" fill="none" stroke="#fff3c0" strokeWidth="2" />
        {[78,96,110,124,142].map((x, i) => <circle key={i} cx={x} cy={[17,39,7,39,17][i]} r="4.5" fill="#ffe7a0" stroke="#9b681c" strokeWidth="1.2" />)}
        <path d="M78 53 Q110 62 142 53" fill="none" stroke="#fff4c9" strokeWidth="2" opacity=".8" />
        {/* polished silver cup */}
        <path d="M68 66 C68 91 76 112 82 133 C87 151 91 164 110 166 C129 164 133 151 138 133 C144 112 152 91 152 66 Z" fill="url(#pl-silver)" stroke="#f4f8fb" strokeWidth="2" />
        <path d="M76 78 C81 102 88 124 91 142 C95 154 101 158 110 159" fill="none" stroke="#fff" strokeWidth="4" opacity=".65" />
        <path d="M144 78 C139 102 132 124 129 142 C125 154 119 158 110 159" fill="none" stroke="#263640" strokeWidth="3" opacity=".5" />
        <path d="M88 112 Q110 120 132 112" fill="none" stroke="#f7fbff" strokeWidth="1.5" opacity=".65" />
        <text x="110" y="126" textAnchor="middle" fontSize="9" fontWeight="700" fill="#42515b" letterSpacing=".4">PREMIER</text>
        <text x="110" y="137" textAnchor="middle" fontSize="9" fontWeight="700" fill="#42515b" letterSpacing=".4">LEAGUE</text>
        {/* stem and malachite base */}
        <path d="M91 164 L129 164 L124 188 L96 188 Z" fill="url(#pl-silver)" stroke="#e9f1f5" strokeWidth="1.5" />
        <path d="M84 186 L136 186 L145 203 L75 203 Z" fill="url(#pl-gold)" stroke="#fff0b2" strokeWidth="1.5" />
        <path d="M72 202 L148 202 L156 250 Q110 266 64 250 Z" fill="url(#pl-green)" stroke="#a4d3a7" strokeWidth="2" />
        <path d="M78 210 Q94 218 106 211 T144 215 M72 230 Q91 239 107 229 T151 232 M79 246 Q99 252 119 244" fill="none" stroke="#b5e0b3" strokeWidth="2" opacity=".35" />
        <path d="M66 250 Q110 267 154 250 L159 265 Q110 284 61 265 Z" fill="url(#pl-silver)" stroke="#f3f7f8" strokeWidth="1.5" />
        <path d="M58 265 Q110 284 162 265 L169 278 Q110 298 51 278 Z" fill="url(#pl-green)" stroke="#a5d1a9" strokeWidth="1.5" />
        <path d="M65 269 Q110 285 155 269" fill="none" stroke="#d3f1d1" strokeWidth="2" opacity=".5" />
        {/* engraved base plate */}
        <rect x="86" y="238" width="48" height="10" rx="2" fill="#c7d0cc" opacity=".75" />
        <path d="M90 241 H130" stroke="#40534a" strokeWidth="1" opacity=".7" />
      </svg>
    );
  }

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
    <main className="relative isolate min-h-[540px] overflow-hidden rounded-2xl border border-white/10 bg-[#080d16] text-white" style={{ backgroundColor: "#080d16" }}>
      <div className="pointer-events-none absolute inset-0 rounded-2xl bg-[radial-gradient(ellipse_at_50%_8%,rgba(199,158,75,0.2),transparent_42%),linear-gradient(145deg,#101b2a,#080d16_55%,#171321)]" />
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
                          {item.title === "League honours" && club.league === "Premier League" ? <PremierLeagueTrophy /> : <Trophy tone={item.tone} premierLeague={String(club.league).toLowerCase().includes("premier")} />}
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
