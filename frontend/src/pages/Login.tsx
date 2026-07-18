import { FormEvent, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Bug } from "lucide-react";
import toast from "react-hot-toast";
import { useAuth } from "../context/AuthContext";

export default function Login() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      await login(email, password);
      toast.success("Welcome back!");
      navigate("/dashboard");
    } catch (err: any) {
      toast.error(err?.response?.data?.detail || "Login failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-brand-50 to-slate-100 dark:from-slate-950 dark:to-slate-900 px-4">
      <div className="card w-full max-w-md">
        <div className="flex items-center gap-2 mb-6 justify-center">
          <div className="bg-brand-600 text-white p-2 rounded-xl"><Bug size={20} /></div>
          <span className="font-bold text-xl">AI Bug Report Generator</span>
        </div>
        <h1 className="text-lg font-semibold mb-4 text-center">Sign in to your account</h1>
        <form onSubmit={handleSubmit} className="space-y-4">
          <input className="input" type="email" placeholder="Email" required value={email} onChange={(e) => setEmail(e.target.value)} />
          <input className="input" type="password" placeholder="Password" required value={password} onChange={(e) => setPassword(e.target.value)} />
          <button className="btn-primary w-full" disabled={loading}>{loading ? "Signing in..." : "Sign in"}</button>
        </form>
        <p className="text-sm text-center mt-4 text-slate-500">
          No account? <Link to="/register" className="text-brand-600 font-medium">Create one</Link>
        </p>
      </div>
    </div>
  );
}
