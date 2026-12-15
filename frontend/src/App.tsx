import React, { useState } from "react";
import "./index.css";

// components
import Navbar from "./components/Navbar";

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
  let navigate = useNavigate(); // router

  const onScreenChange = (screen: number) => {
    setScreenState(screen);
  };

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
    <div>
      {/* dashboard */}
      <div className={baseScreenStyle}>
        <div className="w-g-full">
          {/* Screens */}
          <div className="h-[580px] bg-g-black bg-opacity-60 backdrop-blur-sm p-6 rounded-sm mt-8 overflow-y-auto">
            {screen()}
          </div>

          {/* Navbar */}
          <div>
            <Navbar onScreenChange={onScreenChange} />
          </div>
        </div>
      </div>

      {/* Background */}
      <div>
        <img
          src={Background}
          alt="game background"
          className="w-full h-screen"
        />
      </div>
    </div>
  );
};

export default App;
