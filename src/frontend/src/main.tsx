import { StrictMode } from "react";
import { createRoot } from "react-dom/client";

// Styles first: they fix the cascade layer order before any page stylesheet loads.
import "./styles/globals.css";
import "./styles/board.css";
import "./styles/board-app.css";

import { App } from "./app/App";

const root = document.getElementById("root");
if (!root) {
  throw new Error("The #root element is missing from index.html");
}

createRoot(root).render(
  <StrictMode>
    <App />
  </StrictMode>,
);
