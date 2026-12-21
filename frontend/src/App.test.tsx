import React from "react";
import { render, screen, fireEvent } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import App from "./App";

const renderApp = () => render(
  <MemoryRouter>
    <App />
  </MemoryRouter>
);

test("shows the game mode selection screen", () => {
  renderApp();
  expect(screen.getByRole("heading", { name: /how do you want to play/i })).toBeInTheDocument();
  expect(screen.getByRole("button", { name: /play as simulator/i })).toBeInTheDocument();
  expect(screen.getByRole("button", { name: /play as manager/i })).toBeInTheDocument();
});

test("opens the manager profile setup", () => {
  renderApp();
  fireEvent.click(screen.getByRole("button", { name: /play as manager/i }));
  expect(screen.getByRole("heading", { name: /meet the manager/i })).toBeInTheDocument();
  expect(screen.getByLabelText(/manager name/i)).toBeInTheDocument();
  expect(screen.getByLabelText(/age/i)).toBeInTheDocument();
});
