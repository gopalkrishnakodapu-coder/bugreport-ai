import { FormEvent, useState } from "react";
import { useNavigate } from "react-router-dom";
import toast from "react-hot-toast";
import Layout from "../components/Layout";
import { reportsApi } from "../api/client";

const initialState = {
  title: "",
  description: "",
  steps_to_reproduce: "",
  expected_behavior: "",
  actual_behavior: "",
  browser: "",
  operating_system: "",
  device: "",
  software_version: "",
  module: "",
  severity: "medium",
  priority: "medium",
};

export default function SubmitBug() {
  const navigate = useNavigate();
  const [form, setForm] = useState(initialState);
  const [screenshot, setScreenshot] = useState<File | null>(null);
  const [logFile, setLogFile] = useState<File | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const update = (field: string, value: string) => setForm((f) => ({ ...f, [field]: value }));

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      const data = new FormData();
      data.append("payload", JSON.stringify(form));
      if (screenshot) data.append("screenshot", screenshot);
      if (logFile) data.append("log_file", logFile);

      const { data: created } = await reportsApi.create(data);
      toast.success("Bug submitted! Running AI analysis...");
      await reportsApi.analyze(created.id);
      toast.success("AI analysis complete!");
      navigate(`/reports/${created.id}`);
    } catch (err: any) {
      toast.error(err?.response?.data?.detail || "Submission failed");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <Layout>
      <h1 className="text-2xl font-bold mb-1 text-slate-800 dark:text-white">Submit a Bug</h1>
      <p className="text-slate-500 mb-6">Fill in the details below — our AI will analyze it and generate a full report.</p>

      <form onSubmit={handleSubmit} className="card max-w-3xl space-y-4">
        <Field label="Title"><input className="input" required value={form.title} onChange={(e) => update("title", e.target.value)} /></Field>
        <Field label="Description"><textarea className="input" rows={3} required value={form.description} onChange={(e) => update("description", e.target.value)} /></Field>
        <Field label="Steps to Reproduce"><textarea className="input" rows={3} required value={form.steps_to_reproduce} onChange={(e) => update("steps_to_reproduce", e.target.value)} /></Field>
        <div className="grid grid-cols-2 gap-4">
          <Field label="Expected Behavior"><textarea className="input" rows={2} required value={form.expected_behavior} onChange={(e) => update("expected_behavior", e.target.value)} /></Field>
          <Field label="Actual Behavior"><textarea className="input" rows={2} required value={form.actual_behavior} onChange={(e) => update("actual_behavior", e.target.value)} /></Field>
        </div>

        <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
          <Field label="Browser"><input className="input" value={form.browser} onChange={(e) => update("browser", e.target.value)} /></Field>
          <Field label="Operating System"><input className="input" value={form.operating_system} onChange={(e) => update("operating_system", e.target.value)} /></Field>
          <Field label="Device"><input className="input" value={form.device} onChange={(e) => update("device", e.target.value)} /></Field>
          <Field label="Software Version"><input className="input" value={form.software_version} onChange={(e) => update("software_version", e.target.value)} /></Field>
          <Field label="Module"><input className="input" value={form.module} onChange={(e) => update("module", e.target.value)} /></Field>
        </div>

        <div className="grid grid-cols-2 gap-4">
          <Field label="Severity">
            <select className="input" value={form.severity} onChange={(e) => update("severity", e.target.value)}>
              <option value="critical">Critical</option><option value="high">High</option>
              <option value="medium">Medium</option><option value="low">Low</option>
            </select>
          </Field>
          <Field label="Priority">
            <select className="input" value={form.priority} onChange={(e) => update("priority", e.target.value)}>
              <option value="critical">Critical</option><option value="high">High</option>
              <option value="medium">Medium</option><option value="low">Low</option>
            </select>
          </Field>
        </div>

        <div className="grid grid-cols-2 gap-4">
          <Field label="Screenshot (optional — enables vision analysis)">
            <input className="input" type="file" accept="image/*" onChange={(e) => setScreenshot(e.target.files?.[0] || null)} />
          </Field>
          <Field label="Log File (optional — enables log analysis)">
            <input className="input" type="file" accept=".log,.txt" onChange={(e) => setLogFile(e.target.files?.[0] || null)} />
          </Field>
        </div>

        <button className="btn-primary w-full" disabled={submitting}>
          {submitting ? "Submitting & Analyzing with AI..." : "Submit & Analyze with AI"}
        </button>
      </form>
    </Layout>
  );
}

function Field({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <label className="block">
      <span className="text-sm font-medium text-slate-700 dark:text-slate-300 mb-1 block">{label}</span>
      {children}
    </label>
  );
}
