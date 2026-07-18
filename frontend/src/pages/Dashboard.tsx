import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip, Legend } from "recharts";
import { AlertTriangle, CheckCircle2, Clock, FileWarning } from "lucide-react";
import Layout from "../components/Layout";
import { reportsApi, DashboardStats } from "../api/client";
import SeverityBadge from "../components/SeverityBadge";

const COLORS = { critical: "#ef4444", high: "#f97316", medium: "#eab308", low: "#22c55e" };

export default function Dashboard() {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    reportsApi
      .dashboard()
      .then((res) => setStats(res.data))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <Layout>
        <div className="animate-pulse space-y-4">
          <div className="h-8 w-64 bg-slate-200 dark:bg-slate-800 rounded-xl" />
          <div className="grid grid-cols-4 gap-4">
            {[1, 2, 3, 4].map((i) => <div key={i} className="h-28 bg-slate-200 dark:bg-slate-800 rounded-2xl" />)}
          </div>
        </div>
      </Layout>
    );
  }

  if (!stats) return <Layout><p>Could not load dashboard.</p></Layout>;

  const pieData = [
    { name: "Critical", value: stats.critical, key: "critical" },
    { name: "High", value: stats.high, key: "high" },
    { name: "Medium", value: stats.medium, key: "medium" },
    { name: "Low", value: stats.low, key: "low" },
  ];

  return (
    <Layout>
      <h1 className="text-2xl font-bold mb-1 text-slate-800 dark:text-white">Dashboard</h1>
      <p className="text-slate-500 mb-6">Overview of all bug reports and their AI-assessed severity.</p>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
        <StatCard label="Total Reports" value={stats.total_reports} icon={<FileWarning />} color="brand" />
        <StatCard label="Critical" value={stats.critical} icon={<AlertTriangle />} color="red" />
        <StatCard label="In Progress" value={stats.in_progress} icon={<Clock />} color="amber" />
        <StatCard label="Resolved" value={stats.resolved} icon={<CheckCircle2 />} color="green" />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="card lg:col-span-1">
          <h2 className="font-semibold mb-4">Severity Distribution</h2>
          <ResponsiveContainer width="100%" height={220}>
            <PieChart>
              <Pie data={pieData} dataKey="value" nameKey="name" innerRadius={50} outerRadius={80} paddingAngle={3}>
                {pieData.map((entry) => (
                  <Cell key={entry.key} fill={COLORS[entry.key as keyof typeof COLORS]} />
                ))}
              </Pie>
              <Tooltip />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        </div>

        <div className="card lg:col-span-2">
          <div className="flex items-center justify-between mb-4">
            <h2 className="font-semibold">Recent Reports</h2>
            <Link to="/reports" className="text-sm text-brand-600 font-medium">View all →</Link>
          </div>
          <div className="space-y-2">
            {stats.recent_reports.length === 0 && (
              <p className="text-sm text-slate-500">No reports yet. Submit your first bug!</p>
            )}
            {stats.recent_reports.map((r) => (
              <Link
                key={r.id}
                to={`/reports/${r.id}`}
                className="flex items-center justify-between p-3 rounded-xl hover:bg-slate-50 dark:hover:bg-slate-800 transition-colors"
              >
                <div>
                  <p className="font-medium text-sm text-slate-800 dark:text-white">#{r.bug_number} — {r.title}</p>
                  <p className="text-xs text-slate-500">{new Date(r.created_at).toLocaleString()}</p>
                </div>
                <SeverityBadge severity={r.severity} />
              </Link>
            ))}
          </div>
        </div>
      </div>
    </Layout>
  );
}

function StatCard({ label, value, icon, color }: { label: string; value: number; icon: React.ReactNode; color: string }) {
  const colorMap: Record<string, string> = {
    brand: "bg-brand-50 text-brand-600 dark:bg-brand-900/30",
    red: "bg-red-50 text-red-600 dark:bg-red-900/30",
    amber: "bg-amber-50 text-amber-600 dark:bg-amber-900/30",
    green: "bg-green-50 text-green-600 dark:bg-green-900/30",
  };
  return (
    <div className="card flex items-center gap-4">
      <div className={`p-3 rounded-xl ${colorMap[color]}`}>{icon}</div>
      <div>
        <p className="text-2xl font-bold text-slate-800 dark:text-white">{value}</p>
        <p className="text-sm text-slate-500">{label}</p>
      </div>
    </div>
  );
}
