import React from "react";
import { Routes, Route, Navigate } from "react-router-dom";
import Layout from "./components/Layout.jsx";
import Home from "./pages/Home.jsx";
import Overview from "./pages/Overview.jsx";
import Evaluation from "./pages/Evaluation.jsx";
import Fidelity from "./pages/Fidelity.jsx";
import Models from "./pages/Models.jsx";
import Claims from "./pages/Claims.jsx";
import DocsHome from "./pages/DocsHome.jsx";
import Doc from "./pages/Doc.jsx";
import Execution from "./pages/Execution.jsx";
import DemoJourney from "./pages/DemoJourney.jsx";
import DemoJourneyV2 from "./pages/DemoJourneyV2.jsx";
import DemoConsole from "./pages/DemoConsole.jsx";

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<Home />} />
        <Route path="results" element={<Overview />} />
        <Route path="results/evaluation" element={<Evaluation />} />
        <Route path="results/fidelity" element={<Fidelity />} />
        <Route path="results/models" element={<Models />} />
        <Route path="results/claims" element={<Claims />} />
        <Route path="docs" element={<DocsHome />} />
        <Route path="docs/*" element={<Doc />} />
        <Route path="execution" element={<Execution />} />
        <Route path="demo" element={<Navigate to="/demo/journey" replace />} />
        <Route path="demo/journey" element={<DemoJourney />} />
        <Route path="demo/journey-v2" element={<DemoJourneyV2 />} />
        <Route path="demo/console" element={<DemoConsole />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  );
}
