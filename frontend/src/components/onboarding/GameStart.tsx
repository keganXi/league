import React from "react";

interface GameStartProps {
  onChoose: (mode: "simulator" | "manager") => void;
  onCareerSaves: () => void;
}

const GameStart: React.FC<GameStartProps> = ({ onChoose, onCareerSaves }) => (
  <main className="relative z-10 flex min-h-screen items-center justify-center overflow-hidden px-5 py-12 text-white">
    <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(ellipse_at_18%_18%,rgba(39,174,112,0.18),transparent_38%),linear-gradient(115deg,rgba(5,12,12,0.96),rgba(7,15,17,0.86)_55%,rgba(4,9,12,0.96))]" />
    <div className="relative mx-auto w-full max-w-6xl">
      <div className="mb-16 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-emerald-300/30 bg-emerald-300/10 text-emerald-300">
            <svg viewBox="0 0 24 24" className="h-5 w-5" fill="none" stroke="currentColor" strokeWidth="1.7"><path d="M12 3 20 7.5v9L12 21l-8-4.5v-9L12 3Z"/><path d="m12 3 2.5 6.2L20 7.5M4 7.5l5.5 1.7L12 3m-8 13.5 5.5-3.3L12 21m8-4.5-5.5-3.3L12 21m-2.5-11.8L12 12l2.5-2.8M9.5 14.2 12 12l2.5 2.2"/></svg>
          </div>
          <span className="text-sm font-semibold tracking-[0.22em] text-white/85">TOUCHLINE</span>
        </div>
        <span className="hidden text-xs tracking-[0.18em] text-white/40 sm:block">FOOTBALL MANAGEMENT SIMULATOR</span>
      </div>

      <div className="max-w-3xl">
        <p className="mb-5 text-xs font-semibold uppercase tracking-[0.28em] text-emerald-300">Your football world starts here</p>
        <h1 className="text-5xl font-semibold leading-[1.05] tracking-tight sm:text-7xl">How do you want<br className="hidden sm:block" /> to play?</h1>
        <p className="mt-6 max-w-xl text-base leading-7 text-white/55 sm:text-lg">Build the world from the touchline, or take control and shape your own managerial story.</p>
      </div>

      <div className="mt-12 grid gap-4 md:grid-cols-2">
        <button type="button" onClick={() => onChoose("simulator")} className="group relative min-h-[230px] overflow-hidden rounded-2xl border border-white/10 bg-white/[0.045] p-7 text-left transition duration-300 hover:-translate-y-1 hover:border-white/25 hover:bg-white/[0.075] focus:outline-none focus:ring-2 focus:ring-emerald-300/70 sm:p-9">
          <div className="absolute right-7 top-7 text-white/20 transition group-hover:text-white/60">
            <svg viewBox="0 0 24 24" className="h-7 w-7" fill="none" stroke="currentColor" strokeWidth="1.5"><path d="M5 19V5m0 14h14M8 15l3-4 3 2 4-6"/><path d="m15 7 3 0 0 3"/></svg>
          </div>
          <div className="mb-8 flex h-12 w-12 items-center justify-center rounded-xl bg-white/10 text-white/80">
            <svg viewBox="0 0 24 24" className="h-6 w-6" fill="none" stroke="currentColor" strokeWidth="1.6"><path d="M3 5h18v14H3z"/><path d="M12 5v14M3 12h18"/><circle cx="12" cy="12" r="2.5"/></svg>
          </div>
          <h2 className="text-2xl font-semibold tracking-tight">Play as Simulator</h2>
          <p className="mt-2 max-w-sm text-sm leading-6 text-white/50">Run the football world. Follow leagues, fixtures, clubs and the stories that unfold.</p>
          <span className="mt-7 inline-flex items-center gap-2 text-sm font-medium text-white/75 transition group-hover:gap-3 group-hover:text-white">Enter simulator <span aria-hidden="true">→</span></span>
        </button>

        <button type="button" onClick={() => onChoose("manager")} className="group relative min-h-[230px] overflow-hidden rounded-2xl border border-emerald-300/25 bg-emerald-300/[0.07] p-7 text-left transition duration-300 hover:-translate-y-1 hover:border-emerald-200/55 hover:bg-emerald-300/[0.11] focus:outline-none focus:ring-2 focus:ring-emerald-300/70 sm:p-9">
          <div className="absolute -bottom-16 -right-8 h-52 w-52 rounded-full bg-emerald-300/[0.08] blur-3xl transition group-hover:bg-emerald-300/[0.14]" />
          <div className="absolute right-7 top-7 text-emerald-200/35 transition group-hover:text-emerald-200/80">
            <svg viewBox="0 0 24 24" className="h-7 w-7" fill="none" stroke="currentColor" strokeWidth="1.5"><path d="M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8Z"/><path d="M4 21a8 8 0 0 1 16 0"/><path d="m17 8 1.5 1.5L21 7"/></svg>
          </div>
          <div className="relative mb-8 flex h-12 w-12 items-center justify-center rounded-xl bg-emerald-300/15 text-emerald-200">
            <svg viewBox="0 0 24 24" className="h-6 w-6" fill="none" stroke="currentColor" strokeWidth="1.6"><circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/></svg>
          </div>
          <div className="relative">
            <h2 className="text-2xl font-semibold tracking-tight">Play as Manager</h2>
            <p className="mt-2 max-w-sm text-sm leading-6 text-white/55">Create your manager, step into the dugout and build your own football career.</p>
            <span className="mt-7 inline-flex items-center gap-2 text-sm font-medium text-emerald-200 transition group-hover:gap-3">Create your manager <span aria-hidden="true">→</span></span>
          </div>
        </button>
      </div>
      <div className="mt-10 flex flex-wrap items-center gap-4"><p className="text-xs text-white/30">Choose a game mode to get started.</p><button type="button" onClick={onCareerSaves} className="text-xs font-medium text-emerald-200/80 transition hover:text-emerald-100">Load a career save →</button></div>
    </div>
  </main>
);

export default GameStart;
