import { useState } from "react";
import { Ticket } from "lucide-react";
import { loginUser, registerUser } from "../api/authApi";
import { useAuth } from "../context/AuthContext";

export default function AuthPage() {
  const { saveSession } = useAuth();
  const [isRegister, setIsRegister] = useState(false);
  const [form, setForm] = useState({
    name: "",
    email: "",
    password: "",
    is_admin: false,
    admin_invite_code: "",
  });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const data = isRegister
        ? await registerUser(form)
        : await loginUser({ email: form.email, password: form.password });
      saveSession(data.access_token, data.user);
    } catch (err) {
      const detail = err.response?.data?.detail;
      setError(typeof detail === "string" ? detail : "Authentication failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center p-4 bg-[#FAF7F2]">
      <div className="max-w-md w-full bg-white border-2 border-[#141413] shadow-stub p-8">
        <div className="flex items-center gap-2.5 mb-6">
          <span className="bg-[#E04F33] text-white p-2 border-2 border-[#141413]">
            <Ticket className="w-5 h-5" />
          </span>
          <div>
            <h1 className="font-display font-extrabold text-2xl leading-none">
              TICKETBOX
            </h1>
            <p className="font-mono text-xs text-[#141413]/60 mt-1">
              EVENT TICKET BOOKING SYSTEM
            </p>
          </div>
        </div>

        <div className="grid grid-cols-2 border-2 border-[#141413] mb-6">
          <button
            type="button"
            onClick={() => {
              setIsRegister(false);
              setError("");
            }}
            className={`py-2 text-sm font-bold ${
              !isRegister ? "bg-[#141413] text-white" : "bg-[#FAF7F2]"
            }`}
          >
            Login
          </button>
          <button
            type="button"
            onClick={() => {
              setIsRegister(true);
              setError("");
            }}
            className={`py-2 text-sm font-bold ${
              isRegister ? "bg-[#141413] text-white" : "bg-[#FAF7F2]"
            }`}
          >
            Register
          </button>
        </div>

        <form onSubmit={submit} className="space-y-4">
          {isRegister && (
            <div>
              <label className="block font-mono text-xs uppercase mb-1">Full Name</label>
              <input
                required
                minLength={2}
                value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
                className="w-full px-3 py-2 border-2 border-[#141413] bg-[#FAF7F2]"
              />
            </div>
          )}

          <div>
            <label className="block font-mono text-xs uppercase mb-1">Email</label>
            <input
              type="email"
              required
              value={form.email}
              onChange={(e) => setForm({ ...form, email: e.target.value })}
              className="w-full px-3 py-2 border-2 border-[#141413] bg-[#FAF7F2]"
            />
          </div>

          <div>
            <label className="block font-mono text-xs uppercase mb-1">Password</label>
            <input
              type="password"
              required
              minLength={6}
              value={form.password}
              onChange={(e) => setForm({ ...form, password: e.target.value })}
              className="w-full px-3 py-2 border-2 border-[#141413] bg-[#FAF7F2]"
            />
          </div>

          {isRegister && (
            <label className="flex items-center gap-2 text-xs font-mono cursor-pointer">
              <input
                type="checkbox"
                checked={form.is_admin}
                onChange={(e) => setForm({ ...form, is_admin: e.target.checked })}
                className="w-4 h-4 accent-[#E04F33]"
              />
              Register as Admin
            </label>
          )}

          {isRegister && form.is_admin && (
            <div>
              <label className="block font-mono text-xs uppercase mb-1">
                Admin Invite Code
              </label>
              <input
                required
                type="password"
                value={form.admin_invite_code}
                onChange={(e) => setForm({ ...form, admin_invite_code: e.target.value })}
                className="w-full px-3 py-2 border-2 border-[#141413] bg-[#FAF7F2]"
              />
            </div>
          )}

          {error && (
            <p className="text-xs font-mono text-[#E04F33] bg-[#FFADAD]/30 p-2 border border-[#E04F33]">
              {error}
            </p>
          )}

          <button
            type="submit"
            disabled={loading}
            className="w-full py-2.5 bg-[#E04F33] text-white font-bold border-2 border-[#141413] shadow-stub-sm hover:translate-x-[1px] hover:translate-y-[1px] transition"
          >
            {loading ? "Please wait..." : isRegister ? "Create Account" : "Sign In"}
          </button>
        </form>

        {!isRegister && (
          <div className="mt-6 pt-4 border-t border-dashed border-[#141413]/30">
            <p className="font-mono text-[11px] uppercase text-[#141413]/60 mb-2">
              Quick Fill (Seeded Local Accounts)
            </p>
            <div className="grid grid-cols-2 gap-2">
              <button
                type="button"
                onClick={() =>
                  setForm({ ...form, email: "user@events.local", password: "user1234" })
                }
                className="text-xs font-mono py-1.5 px-2 border border-[#141413] bg-[#FAF7F2] hover:bg-[#CAFFBF] transition"
              >
                Demo User
              </button>
              <button
                type="button"
                onClick={() =>
                  setForm({ ...form, email: "admin@events.local", password: "admin123" })
                }
                className="text-xs font-mono py-1.5 px-2 border border-[#141413] bg-[#FAF7F2] hover:bg-[#F4D35E] transition"
              >
                Demo Admin
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
