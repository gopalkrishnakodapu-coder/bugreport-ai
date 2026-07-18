import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import toast from "react-hot-toast";
import { Sparkles, Download, RefreshCw } from "lucide-react";
import Layout from "../components/Layout";
import SeverityBadge from "../components/SeverityBadge";
import { reportsApi, BugReport } from "../api/client";

export default function ReportDetail() {
  const { id } = useParams<{ id: string }>();
  const [report, setReport] = useState<BugReport | null>(null);
  const [loading, setLoading] = useState(true);
  const [analyzing, setAnalyzing] = useState(false);

  const load = () => {
    if (!id) return;
    reportsApi.get(id).then((res) => setReport(res.data)).finally(() => setLoading(false));
  };

  useEffect(() => { load(); }, [id]); // eslint-disable-line

  const runAnalysis = async () => {
    if (!id) return;
    setAnalyzing(true);
    try {
      const { data } = await reportsApi.analyze(id);
      setReport(data);
      toast.success("AI analysis updated");
    } catch (err: any) {
      toast.error(err?.response?.data?.detail || "Analysis failed");
    } finally {
      setAnalyzing(false);
    }
  };

  if (loading) return <Layout><p className="text-slate-500">Loading report...</p></Layout>;
  if (!report) return <Layout><p className="text-slate-500">Report not found.</p></Layout>;

  const visionFindings = report.ai_vision_findings as any;
  const logSummary = report.ai_log_summary as any;

  return (
    <Layout>
      <div className="flex items-start justify-between mb-6">
        <div>
          <p className="text-sm text-slate-500 mb-1">Bug #{report.bug_number}</p>
          <h1 className="text-2xl font-bold text-slate-800 dark:text-white">{report.ai_title || report.title}</h1>
          <div className="flex gap-2 mt-2">
            <SeverityBadge severity={report.ai_severity || report.severity} />
            <SeverityBadge severity={report.ai_priority || report.priority} />
            <span className="badge bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-300 capitalize">{report.status.replace("_", " ")}</span>
          </div>
        </div>
        <div className="flex gap-2">
          <button onClick={runAnalysis} className="btn-secondary flex items-center gap-2" disabled={analyzing}>
            <RefreshCw size={16} className={analyzing ? "animate-spin" : ""} /> {analyzing ? "Analyzing..." : "Re-analyze"}
          </button>
          <a href={reportsApi.exportUrl(report.id, "pdf")} className="btn-secondary flex items-center gap-2"><Download size={16} /> PDF</a>
          <a href={reportsApi.exportUrl(report.id, "markdown")} className="btn-secondary flex items-center gap-2"><Download size={16} /> MD</a>
          <a href={reportsApi.exportUrl(report.id, "json")} className="btn-secondary flex items-center gap-2"><Download size={16} /> JSON</a>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-6">
          <Section title="Description">{report.ai_description || report.description}</Section>
          <Section title="Steps to Reproduce">{report.steps_to_reproduce}</Section>
          <div className="grid grid-cols-2 gap-4">
            <Section title="Expected Behavior">{report.expected_behavior}</Section>
            <Section title="Actual Behavior">{report.actual_behavior}</Section>
          </div>

          {report.ai_root_cause && (
            <div className="card border-brand-200 dark:border-brand-900">
              <h2 className="font-semibold mb-3 flex items-center gap-2 text-brand-700 dark:text-brand-400">
                <Sparkles size={16} /> AI Analysis
              </h2>
              <AIField label="Root Cause" value={report.ai_root_cause} />
              <AIField label="Suggested Fix" value={report.ai_suggested_fix} />
              <AIField label="Suggested Developer Action" value={report.ai_suggested_action} />
              <AIField label="Regression Risk" value={report.ai_regression_risk} />
              {report.ai_confidence_score != null && (
                <div className="mt-3">
                  <p className="text-sm font-medium text-slate-600 dark:text-slate-300 mb-1">
                    Confidence Score: {Math.round(report.ai_confidence_score * 100)}%
                  </p>
                  <div className="w-full bg-slate-200 dark:bg-slate-800 rounded-full h-2">
                    <div className="bg-brand-600 h-2 rounded-full" style={{ width: `${report.ai_confidence_score * 100}%` }} />
                  </div>
                </div>
              )}
              {report.ai_test_cases && report.ai_test_cases.length > 0 && (
                <div className="mt-4">
                  <p className="text-sm font-medium text-slate-600 dark:text-slate-300 mb-2">Suggested Test Cases</p>
                  <ul className="list-disc list-inside space-y-1 text-sm text-slate-700 dark:text-slate-300">
                    {report.ai_test_cases.map((tc, i) => <li key={i}>{tc}</li>)}
                  </ul>
                </div>
              )}
            </div>
          )}

          {visionFindings && !visionFindings.error && (
            <div className="card">
              <h2 className="font-semibold mb-3">Vision Analysis (Screenshot)</h2>
              <AIField label="Summary" value={visionFindings.summary} />
              <ListField label="UI Issues" items={visionFindings.ui_issues} />
              <ListField label="Missing Elements" items={visionFindings.missing_elements} />
              <ListField label="Layout Problems" items={visionFindings.layout_problems} />
              <ListField label="Visible Error Messages" items={visionFindings.visible_error_messages} />
            </div>
          )}

          {logSummary && !logSummary.error && (
            <div className="card">
              <h2 className="font-semibold mb-3">Log Analysis</h2>
              <AIField label="Summary" value={logSummary.summary} />
              <ListField label="Exceptions" items={logSummary.exceptions} />
              <ListField label="Errors" items={logSummary.errors} />
              <ListField label="Warnings" items={logSummary.warnings} />
            </div>
          )}
        </div>

        <div className="space-y-6">
          <div className="card">
            <h2 className="font-semibold mb-3">Environment</h2>
            <dl className="text-sm space-y-2">
              <Row k="Browser" v={report.browser} />
              <Row k="OS" v={report.operating_system} />
              <Row k="Device" v={report.device} />
              <Row k="Version" v={report.software_version} />
              <Row k="Module" v={report.module} />
            </dl>
          </div>
          {report.screenshot_path && (
            <div className="card">
              <h2 className="font-semibold mb-3">Screenshot</h2>
              <p className="text-xs text-slate-500 break-all">{report.screenshot_path}</p>
            </div>
          )}
        </div>
      </div>
    </Layout>
  );
}

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div className="card">
      <h2 className="font-semibold mb-2">{title}</h2>
      <p className="text-sm text-slate-600 dark:text-slate-300 whitespace-pre-wrap">{children}</p>
    </div>
  );
}

function AIField({ label, value }: { label: string; value?: string | null }) {
  if (!value) return null;
  return (
    <div className="mb-3">
      <p className="text-xs font-semibold uppercase text-slate-500 mb-1">{label}</p>
      <p className="text-sm text-slate-700 dark:text-slate-300 whitespace-pre-wrap">{value}</p>
    </div>
  );
}

function ListField({ label, items }: { label: string; items?: string[] }) {
  if (!items || items.length === 0) return null;
  return (
    <div className="mb-3">
      <p className="text-xs font-semibold uppercase text-slate-500 mb-1">{label}</p>
      <ul className="list-disc list-inside text-sm text-slate-700 dark:text-slate-300 space-y-0.5">
        {items.map((it, i) => <li key={i}>{it}</li>)}
      </ul>
    </div>
  );
}

function Row({ k, v }: { k: string; v?: string | null }) {
  return (
    <div className="flex justify-between">
      <dt className="text-slate-500">{k}</dt>
      <dd className="font-medium text-slate-700 dark:text-slate-300">{v || "—"}</dd>
    </div>
  );
}
