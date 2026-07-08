import { useEffect, useState } from "react";
import { Route, Routes } from "react-router-dom";
import Sidebar from "./components/Sidebar";
import Dashboard from "./pages/Dashboard";
import History from "./pages/History";

export default function App() {
  const [dark, setDark] = useState(() => localStorage.getItem("bp-theme") !== "light");

  useEffect(() => {
    document.documentElement.classList.toggle("dark", dark);
    localStorage.setItem("bp-theme", dark ? "dark" : "light");
  }, [dark]);

  return (
    <div className="flex min-h-screen w-full text-slate-200">
      <Sidebar dark={dark} onToggleTheme={() => setDark((d) => !d)} />
      <main className="flex-1 min-w-0 p-6 lg:p-8">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/history" element={<History />} />
        </Routes>
      </main>
    </div>
  );
}
