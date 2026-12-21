import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App';
import reportWebVitals from './reportWebVitals';
import { 
  createBrowserRouter,
  RouterProvider } from 'react-router-dom';

// routes
import WatchFixtures from "./routes/watch-fixtures";
import Watch from "./routes/watch";
import TrophyCabinet from "./routes/trophy-cabinet";


const root = ReactDOM.createRoot(
  document.getElementById('root') as HTMLElement
);


const router = createBrowserRouter([
  {
    path: "/",
    element: <App />
  },

  {
    path: "/watch-fixtures/",
    element: <WatchFixtures />
  },

  {
    path: "/watch-fixtures/:watchToken",
    element: <Watch />
  },

  {
    path: "/clubs/:clubId/trophy-cabinet",
    element: <TrophyCabinet />
  },
]);


root.render(
  <React.StrictMode>
    <RouterProvider router={router} />
  </React.StrictMode>
);

// If you want to start measuring performance in your app, pass a function
// to log results (for example: reportWebVitals(console.log))
// or send to an analytics endpoint. Learn more: https://bit.ly/CRA-vitals
reportWebVitals();
