import React, { useEffect, useState } from "react";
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
import ManagerNews from "./components/manager/ManagerNews";
import ManagerTransferHub from "./components/manager/ManagerTransferHub";
import ManagerAcademy from "./components/manager/ManagerAcademy";
import ManagerCalendar from "./components/manager/ManagerCalendar";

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

type EntryMode = "start" | "simulator" | "manager-setup" | "club-selection" | "career-ready" | "career-saves" | "career-squad" | "career-tactics" | "career-moves" | "career-player-awards" | "career-manager-awards" | "career-transfer-hub" | "career-academy" | "career-calendar";

const readManagerSession = (): { manager: CreatedManager; career: CareerStart } | null => {
  try {
    const raw = localStorage.getItem("TOUCHLINE_MANAGER_SESSION");
    if (!raw) return null;
    const parsed = JSON.parse(raw);
    return parsed?.manager && parsed?.career ? parsed : null;
  } catch {
    return null;
  }
};

const App: React.FC = () => {
  const [restoredSession] = useState(readManagerSession);
  const [screenState, setScreenState] = useState<number>(1);
  const [entryMode, setEntryMode] = useState<EntryMode>(restoredSession ? "career-ready" : "start");
  const [managerRecord, setManagerRecord] = useState<CreatedManager | null>(restoredSession?.manager || null);
  const [career, setCareer] = useState<CareerStart | null>(restoredSession?.career || null);
  const navigate = useNavigate();

  useEffect(() => {
    if (entryMode === "start") {
      localStorage.removeItem("TOUCHLINE_MANAGER_SESSION");
    } else if (entryMode === "career-ready" && managerRecord && career) {
      localStorage.setItem("TOUCHLINE_MANAGER_SESSION", JSON.stringify({ manager: managerRecord, career }));
    }
  }, [entryMode, managerRecord, career]);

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
        setCareer({ career_id: save.career_id, manager_id: save.manager_id, manager_name: save.manager_name, club_id: save.club_id, club_name: save.club_name, club_image: save.club_image, board_trust: save.board_trust, budget_access_percentage: save.budget_access_percentage, club_transfer_budget: save.club_transfer_budget, available_transfer_budget: save.available_transfer_budget, objective: save.objective });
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
        <ManagerHome manager={managerRecord} career={career} onExit={() => { localStorage.removeItem("TOUCHLINE_MANAGER_SESSION"); setEntryMode("start"); }} onOpenSquad={() => setEntryMode("career-squad")} onOpenTransferHub={() => setEntryMode("career-transfer-hub")} onOpenAcademy={() => setEntryMode("career-academy")} onOpenTactics={() => setEntryMode("career-tactics")} onOpenCalendar={() => setEntryMode("career-calendar")} onOpenMoves={() => setEntryMode("career-moves")} onOpenPlayerAwards={() => setEntryMode("career-player-awards")} onOpenManagerAwards={() => setEntryMode("career-manager-awards")} onOpenFixture={(watchToken) => navigate(`/watch-fixtures/${watchToken}?career_id=${career.career_id}`)} />
      )}
      {entryMode === "career-squad" && career && <ManagerSquad career={career} onBack={() => setEntryMode("career-ready")} />}
      {entryMode === "career-transfer-hub" && career && <ManagerTransferHub career={career} onBack={() => setEntryMode("career-ready")} /> }
      {entryMode === "career-academy" && career && <ManagerAcademy careerId={career.career_id} onBack={() => setEntryMode("career-ready")} />}
      {entryMode === "career-calendar" && career && <ManagerCalendar careerId={career.career_id} onBack={() => setEntryMode("career-ready")} onOpenFixture={(watchToken) => navigate(`/watch-fixtures/${watchToken}?career_id=${career.career_id}`)} /> }
      {entryMode === "career-tactics" && career && <ManagerTactics career={career} onBack={() => setEntryMode("career-ready")} />}
      {entryMode === "career-moves" && career && <ManagerNews mode="moves" onBack={() => setEntryMode("career-ready")} />}{entryMode === "career-player-awards" && career && <ManagerNews mode="player-awards" onBack={() => setEntryMode("career-ready")} />}{entryMode === "career-manager-awards" && career && <ManagerNews mode="manager-awards" onBack={() => setEntryMode("career-ready")} />}
      {entryMode === "simulator" && (
        <div className={baseScreenStyle}>
          <div className="w-g-full">
            <div className="mt-8 h-[580px] overflow-y-auto rounded-sm bg-[#191919] p-6">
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
