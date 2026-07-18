import { ReactNode, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Bug, LayoutDashboard, PlusCircle, ListChecks, LogOut, Moon, Sun } from "lucide-react";
import { useAuth } from "../context/AuthContext";

export default function Layout({ children }: { children: ReactNode }) {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [dark, setDark] = useState(false);

  const toggleDark = () => {
    setDark((d) => !d);
    document.documentElement.classList.toggle("dark");
  };

  return (
    <div className="min-h-screen flex">
      <aside className="w-64 bg-white dark:bg-slate-900 border-r border-slate-200 dark:border-slate-800 p-5 flex flex-col gap-2">
        <div className="flex items-center gap-2 mb-6 px-2">
          <div className="bg-brand-600 text-white p-2 rounded-xl"><Bug size={18} /></div>
          <span className="font-bold text-lg text-slate-800 dark:text-white">BugAI</span>
        </div>

        <NavItem to="/dashboard" icon={<LayoutDashboard size={18} />} label="Dashboard" />
        <NavItem to="/reports/new" icon={<PlusCircle size={18} />} label="Submit Bug" />
        <NavItem to="/reports" icon={<ListChecks size={18} />} label="All Reports" />

        <div className="mt-auto flex flex-col gap-2">
          <button onClick={toggleDark} className="btn-secondary flex items-center gap-2 justify-center">
            {dark ? <Sun size={16} /> : <Moon size={16} />} {dark ? "Light" : "Dark"} mode
          </button>
          <div className="card !p-3">
            <p className="text-sm font-medium text-slate-800 dark:text-white">{user?.name}</p>
            <p className="text-xs text-slate-500">{user?.email}</p>
          </div>
          <button
            onClick={() => { logout(); navigate("/login"); }}
            className="btn-secondary flex items-center gap-2 justify-center text-red-600"
          >
            <LogOut size={16} /> Logout
          </button>
        </div>
      </aside>
      <main className="flex-1 p-8 overflow-y-auto">{children}</main>
    </div>
  );
}

function NavItem({ to, icon, label }: { to: string; icon: ReactNode; label: string }) {
  return (
    <Link
      to={to}
      className="flex items-center gap-3 px-3 py-2 rounded-xl text-slate-600 dark:text-slate-300 hover:bg-brand-50 dark:hover:bg-slate-800 hover:text-brand-700 dark:hover:text-white font-medium transition-colors"
    >
      {icon} {label}
    </Link>
  );
}
