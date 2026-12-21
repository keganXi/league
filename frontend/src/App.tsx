import React, { useState } from "react";
import "./index.css";

// components
import Navbar from "./components/Navbar";
import GameStart from "./components/onboarding/GameStart";
import ManagerSetup from "./components/onboarding/ManagerSetup";
import ClubSelection from "./components/onboarding/ClubSelection";
import ManagerHome from "./components/manager/ManagerHome";
import { CareerSave, CareerStart, CreatedManager, createManager } from "./api/manager";
import CareerSaves from "./components/onboarding/CareerSaves";
import ManagerSquad from "./components/manager/ManagerSquad";
import ManagerTactics from "./components/manager/ManagerTactics";

// assets
import Background from "./assets/images/default-bg.jpg";

// screens
import Overview from "./components/main-screens/Overview";
import LogFixtures from "./components/main-screens/LogFixtures";
import Settings from "./components/main-screens/Settings";
import Exhibition from "./components/main-screens/Exhibition";

// utils
import { baseScreenStyle, serverUrl } from "./utils/utils";
import { useNavigate } from "react-router-dom";

const App: React.FC = () => {
  const [screenState, setScreenState] = useState<number>(1);
  const [entryMode, setEntryMode] = useState<"start" | "simulator" | "manager-setup" | "club-selection" | "career-ready" | "career-saves" | "career-squad" | "career-tactics">("start");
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
      {entryMode === "start" && <GameStart onChoose={(mode) => setEntryMode(mode === "manager" ? "manager-setup" : "simulator")} onCareerSaves={() => setEntryMode("career-saves")} />}
      {entryMode === "career-saves" && <CareerSaves onBack={() => setEntryMode("start")} onResume={(save: CareerSave) => {
        setManagerRecord({ id: save.manager_id, name: save.manager_name, age: save.manager_age, image: save.manager_image, overall: save.manager_overall, attributes: {} });
        setCareer({ career_id: save.career_id, manager_id: save.manager_id, manager_name: save.manager_name, club_id: save.club_id, club_name: save.club_name, board_trust: save.board_trust, budget_access_percentage: save.budget_access_percentage, club_transfer_budget: save.club_transfer_budget, available_transfer_budget: save.available_transfer_budget, objective: save.objective });
        setEntryMode("career-ready");
      }} /> }
      {entryMode === "manager-setup" && <ManagerSetup onBack={() => setEntryMode("start")} onComplete={async (profile) => {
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
        <ManagerHome manager={managerRecord} career={career} onExit={() => setEntryMode("start")} onOpenSquad={() => setEntryMode("career-squad")} onOpenTactics={() => setEntryMode("career-tactics")} />
      )}
      {entryMode === "career-squad" && career && <ManagerSquad career={career} onBack={() => setEntryMode("career-ready")} />}
      {entryMode === "career-tactics" && career && <ManagerTactics career={career} onBack={() => setEntryMode("career-ready")} />}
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
