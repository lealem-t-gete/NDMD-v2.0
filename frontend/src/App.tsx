import { useState } from "react";
import { BrowserRouter, Link, Route, Routes } from "react-router-dom";
import { Dashboard } from "./pages/Dashboard";
import { Topology } from "./pages/Topology";
import { Login } from "./pages/Login";
import { getToken } from "./lib/api";

export default function App() {
  const [authed, setAuthed] = useState(Boolean(getToken()));

  if (!authed) {
    return <Login onSuccess={() => setAuthed(true)} />;
  }

  return (
    <BrowserRouter>
      <div className="min-h-screen bg-slate-950 text-slate-100">
        <header className="border-b border-slate-800 bg-slate-900/80 px-6 py-3">
          <div className="mx-auto flex max-w-7xl items-center justify-between">
            <div className="flex items-center gap-6">
              <span className="font-bold tracking-tight text-sky-400">NDMD v2.0</span>
              <nav className="flex gap-4 text-sm text-slate-300">
                <Link to="/" className="hover:text-white">Dashboard</Link>
                <Link to="/topology" className="hover:text-white">Topology Map</Link>
              </nav>
            </div>
            <button
              onClick={() => {
                localStorage.removeItem("ndmd_token");
                setAuthed(false);
              }}
              className="rounded-lg border border-slate-700 px-3 py-1 text-xs text-slate-300 hover:bg-slate-800"
            >
              Logout
            </button>
          </div>
        </header>

        <main className="mx-auto max-w-7xl p-6">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/topology" element={<Topology />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  );
}
