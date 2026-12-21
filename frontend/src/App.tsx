import React, { useState } from "react";
import "./index.css";

// components
import Navbar from "./components/Navbar";
import GameStart from "./components/onboarding/GameStart";
import ManagerSetup, { ManagerProfileDraft } from "./components/onboarding/ManagerSetup";
import ClubSelection from "./components/onboarding/ClubSelection";
import { CareerStart, CreatedManager, createManager } from "./api/manager";

// assets
import Background from "./assets/images/default-bg.jpg";

// screens
import Overview from "./components/main-screens/Overview";
import LogFixtures from "./components/main-screens/LogFixtures";
import Settings from "./components/main-screens/Settings";
import Exhibition from "./components/main-screens/Exhibition";

// utils
import { baseScreenStyle } from "./utils/utils";
import { useNavigate } from "react-router-dom";

const App: React.FC = () => {
  const [screenState, setScreenState] = useState<number>(1);
  const [entryMode, setEntryMode] = useState<"start" | "simulator" | "manager-setup" | "club-selection" | "career-ready">("start");
  const [managerProfile, setManagerProfile] = useState<ManagerProfileDraft | null>(null);
  const [managerRecord, setManagerRecord] = useState<CreatedManager | null>(null);
  const [career, setCareer] = useState<CareerStart | null>(null);
  const navigate = useNavigate();

  const onScreenChange = (screen: number) => setScreenState(screen);

  const screen = () => {
    switch (screenState) {
      case 1:
        return <Exhibition />;
      case 2:
        navigate("/watch-fixtures/");
        return;
      case 3:
        return <Overview />;
      case 4:
        return <LogFixtures />;
      case 5:
        return <Settings />;
      case 6:
        return <LogFixtures />;
      default:
        return <Overview />;
    }
  };

  return (
    <div className="relative min-h-screen overflow-hidden bg-[#050b0a]">
      <img src={Background} alt="" aria-hidden="true" className="pointer-events-none absolute inset-0 h-full min-h-screen w-full object-cover opacity-25" />
      {entryMode === "start" && <GameStart onChoose={(mode) => setEntryMode(mode === "manager" ? "manager-setup" : "simulator")} />}
      {entryMode === "manager-setup" && <ManagerSetup onBack={() => setEntryMode("start")} onComplete={async (profile) => {
        setManagerProfile(profile);
        const created = await createManager(profile);
        setManagerRecord(created);
        setEntryMode("club-selection");
      }} />}
      {entryMode === "club-selection" && managerRecord && (
        <ClubSelection
          manager={managerRecord}
          onBack={() => setEntryMode("start")}
          onComplete={(startedCareer) => { setCareer(startedCareer); setEntryMode("career-ready"); }}
        />
      )}
      {entryMode === "career-ready" && managerRecord && career && (
        <main className="relative z-10 flex min-h-screen items-center justify-center px-5 py-12 text-white">
          <section className="w-full max-w-2xl rounded-2xl border border-white/10 bg-white/[0.06] p-8 text-center shadow-2xl backdrop-blur-xl sm:p-10">
            <div className="mx-auto mb-6 flex h-20 w-20 items-center justify-center overflow-hidden rounded-2xl border border-emerald-200/25 bg-emerald-200/10">
              {managerRecord.image ? <img src={managerRecord.image.startsWith("http") ? managerRecord.image : `http://localhost:8000${managerRecord.image}`} alt="" className="h-full w-full object-cover" /> : <span className="text-2xl font-semibold text-emerald-200">{managerRecord.name.slice(0, 1).toUpperCase()}</span>}
            </div>
            <p className="text-xs font-semibold uppercase tracking-[0.24em] text-emerald-300">Career created</p>
            <h1 className="mt-3 text-3xl font-semibold tracking-tight">{career.club_name}</h1>
            <p className="mt-2 text-sm text-white/50">{career.manager_name} · Manager</p>
            <div className="mt-8 grid grid-cols-2 gap-3 text-left">
              <div className="rounded-xl bg-black/20 p-4"><p className="text-xs text-white/40">Board trust</p><p className="mt-1 text-2xl font-semibold">{career.board_trust}%</p></div>
              <div className="rounded-xl bg-black/20 p-4"><p className="text-xs text-white/40">Transfer funds available</p><p className="mt-1 text-2xl font-semibold text-emerald-200">{new Intl.NumberFormat("en-GB", { style: "currency", currency: "GBP", maximumFractionDigits: 0 }).format(career.available_transfer_budget)}</p></div>
            </div>
            <p className="mx-auto mt-6 max-w-lg text-sm leading-6 text-white/50">Your club's full transfer budget remains under board control. Meet or exceed the season objective to earn greater trust and unlock more funds.</p>
            <p className="mt-5 text-xs text-white/35">{career.objective ? `Season objective: finish ${career.objective} or higher.` : "The board has not set a season objective yet."}</p>
            <button type="button" onClick={() => setEntryMode("start")} className="mt-8 rounded-xl border border-white/15 px-5 py-3 text-sm text-white/75 transition hover:border-white/30 hover:text-white">Return to game modes</button>
          </section>
        </main>
      )}
      {entryMode === "simulator" && (
        <div className={baseScreenStyle}>
          <div className="w-g-full">
            <div className="mt-8 h-[580px] overflow-y-auto rounded-sm bg-g-black bg-opacity-60 p-6 backdrop-blur-sm">
              {screen()}
            </div>
            <Navbar onScreenChange={onScreenChange} />
            <button type="button" onClick={() => setEntryMode("start")} className="fixed right-6 top-5 z-20 rounded-lg border border-white/15 bg-black/40 px-3 py-2 text-xs text-white/60 backdrop-blur transition hover:text-white">Change mode</button>
          </div>
        </div>
      )}
    </div>
  );
};

export default App;
