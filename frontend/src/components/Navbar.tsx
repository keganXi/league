import React, { useState } from "react";

// Api
import { createNewSeason, promoteClubs } from "../api/clubs";
import { updatePlayers } from "../api/player";

type NavLink = {
  title: string;
  screen: number;
};

interface NavbarType {
  navLink: Array<NavLink>;
  onScreenChange: any;
}

const Navbar: React.FC<NavbarType["onScreenChange"]> = (props) => {
  const [navLinkState, setNavLinkState] = useState<NavbarType["navLink"]>([
    {
      title: "Exhibition",
      screen: 1,
    },

    {
      title: "Play",
      screen: 2,
    },

    {
      title: "Overview",
      screen: 3,
    },

    {
      title: "Log/Fixtures",
      screen: 4,
    },

    {
      title: "Settings",
      screen: 5,
    },

    {
      title: "Continue",
      screen: 6,
    },
  ]);

  const onNewSeason = async () => {
    await updatePlayers();
    await promoteClubs();
    await createNewSeason();
  };

  const button = (item: NavLink, idx: number) => {
    const clickFunction = () =>
      item.screen === 6 ? onNewSeason() : props.onScreenChange(item.screen);
    return (
      <div
        className="bg-g-black bg-opacity-70 backdrop-blur-sm p-6 rounded-sm cursor-pointer hover:bg-white hover:text-g-black duration-200 w-[200px] text-center"
        key={idx}
        onClick={() => clickFunction()}
      >
        <span>{item.title}</span>
      </div>
    );
  };

  return (
    <nav className="bottom-[50px] fixed justify-center flex w-[1000px] text-g-lg italic font-medium space-x-4">
      {navLinkState.map((item, idx) => button(item, idx))}
    </nav>
  );
};

export default Navbar;
