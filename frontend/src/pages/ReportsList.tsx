import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Search } from "lucide-react";
import Layout from "../components/Layout";
import SeverityBadge from "../components/SeverityBadge";
import { reportsApi, BugReport } from "../api/client";

export default function ReportsList() {
  const [reports, setReports] = useState<BugReport[]>([]);
  const [search, setSearch] = useState("");
  const [severity, setSeverity] = useState("");
  const [status, setStatus] = useState("");
  const [loading, setLoading] = useState(true);

  const load = () => {
    setLoading(true);
    reportsApi
      .list({ search: search || undefined, severity: severity || undefined, status_filter: status || undefined })
      .then((res) => setReports(res.data))
      .finally(() => setLoading(false));
  };

  useEffect(() => { load(); }, []); // eslint-disable-line

  return (
    <Layout>
      <h1 className="text-2xl font-bold mb-1 text-slate-800 dark:text-white">All Reports</h1>
      <p className="text-slate-500 mb-6">Search, filter, and manage every bug report in the system.</p>

      <div className="card flex flex-wrap gap-3 mb-6">
        <div className="relative flex-1 min-w-[200px]">
          <Search className="absolute left-3 top-2.5 text-slate-400" size={16} />
          <input
            className="input pl-9"
            placeholder="Search by title or description..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && load()}
          />
        </div>
        <select className="input w-40" value={severity} onChange={(e) => setSeverity(e.target.value)}>
          <option value="">All Severities</option>
          <option value="critical">Critical</option><option value="high">High</option>
          <option value="medium">Medium</option><option value="low">Low</option>
        </select>
        <select className="input w-40" value={status} onChange={(e) => setStatus(e.target.value)}>
          <option value="">All Statuses</option>
          <option value="open">Open</option><option value="in_progress">In Progress</option>
          <option value="resolved">Resolved</option><option value="closed">Closed</option>
        </select>
        <button className="btn-primary" onClick={load}>Apply</button>
      </div>

      <div className="card">
        {loading ? (
          <p className="text-slate-500 text-sm">Loading...</p>
        ) : reports.length === 0 ? (
          <p className="text-slate-500 text-sm">No reports match your filters.</p>
        ) : (
          <table className="w-full text-sm">
            <thead>
              <tr className="text-left text-slate-500 border-b border-slate-200 dark:border-slate-800">
                <th className="pb-2">#</th><th className="pb-2">Title</th><th className="pb-2">Severity</th>
                <th className="pb-2">Priority</th><th className="pb-2">Status</th><th className="pb-2">Module</th><th className="pb-2">Created</th>
              </tr>
            </thead>
            <tbody>
              {reports.map((r) => (
                <tr key={r.id} className="border-b border-slate-100 dark:border-slate-800 hover:bg-slate-50 dark:hover:bg-slate-800/50">
                  <td className="py-2"><Link to={`/reports/${r.id}`} className="text-brand-600 font-medium">#{r.bug_number}</Link></td>
                  <td className="py-2"><Link to={`/reports/${r.id}`}>{r.title}</Link></td>
                  <td className="py-2"><SeverityBadge severity={r.severity} /></td>
                  <td className="py-2"><SeverityBadge severity={r.priority} /></td>
                  <td className="py-2 capitalize">{r.status.replace("_", " ")}</td>
                  <td className="py-2">{r.module || "—"}</td>
                  <td className="py-2">{new Date(r.created_at).toLocaleDateString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </Layout>
  );
}
