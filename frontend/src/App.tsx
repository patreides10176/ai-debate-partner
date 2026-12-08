import { BrowserRouter, Link, Route, Routes } from "react-router-dom";

import { Layout } from "./components/Layout";
import { AnalysisPage } from "./pages/AnalysisPage";
import { DebatePage } from "./pages/DebatePage";
import { ProfilePage } from "./pages/ProfilePage";
import { SetupPage } from "./pages/SetupPage";

export function App() {
  return (
    <BrowserRouter>
      <Layout>
        <Routes>
          <Route path="/" element={<SetupPage />} />
          <Route path="/debates/:debateId" element={<DebatePage />} />
          <Route path="/debates/:debateId/analysis" element={<AnalysisPage />} />
          <Route path="/profile" element={<ProfilePage />} />
          <Route path="*" element={<Missing />} />
        </Routes>
      </Layout>
    </BrowserRouter>
  );
}

function Missing() {
  return (
    <section className="card">
      <h1>That page is not on the floor.</h1>
      <Link className="button primary" to="/">
        New debate
      </Link>
    </section>
  );
}
