import { createRoot } from "react-dom/client";
import { BrowserRouter } from "react-router-dom";
import { App } from "./App";
import { http } from "./http";
import "@fontsource/be-vietnam-pro/400.css";
import "@fontsource/be-vietnam-pro/600.css";
import "@fontsource/be-vietnam-pro/700.css";
import "./style.css";
import "./night.css";
import "./glow.css";
createRoot(document.getElementById("root")!).render(
  <BrowserRouter>
    <App store={http} label="2.2 · Thư viện cục bộ" />
  </BrowserRouter>,
);
