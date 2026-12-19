import { createRoot } from "react-dom/client";
import { BrowserRouter } from "react-router-dom";
import { App } from "./App";
import { prototype } from "./prototype";
import "@fontsource/be-vietnam-pro/400.css";
import "@fontsource/be-vietnam-pro/600.css";
import "@fontsource/be-vietnam-pro/700.css";
import "./style.css";
createRoot(document.getElementById("root")!).render(
  <BrowserRouter>
    <App store={prototype} label="Bản thử · Nháp chỉ trong bộ nhớ" />
  </BrowserRouter>,
);
