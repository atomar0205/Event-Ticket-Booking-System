import { useEffect, useState } from "react";
import { X } from "lucide-react";

export default function AddSeatsModal({ event, onClose, onConfirm }) {
  const [seats, setSeats] = useState(25);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    setSeats(25);
    setError("");
  }, [event]);

  if (!event) return null;

  const submit = async (e) => {
    e.preventDefault();
    const count = Number(seats);
    if (!Number.isInteger(count) || count < 1) {
      setError("Enter a whole number of at least 1 seat");
      return;
    }

    setError("");
    setSaving(true);
    try {
      await onConfirm(event.id, count);
      onClose();
    } catch (err) {
      setError(err.response?.data?.detail || "Could not add seats");
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center p-4 z-50">
      <div className="bg-[#FAF7F2] border-2 border-[#141413] shadow-stub max-w-md w-full p-6">
        <div className="flex items-start justify-between mb-4">
          <div>
            <span className="font-mono text-xs text-[#E04F33] font-semibold">
              #{event.event_code}
            </span>
            <h2 className="font-display font-bold text-xl">Add Seats</h2>
            <p className="text-xs font-mono text-[#141413]/70 mt-0.5">
              {event.name} · Currently {event.seats_available} available
            </p>
          </div>
          <button
            onClick={onClose}
            aria-label="Close add seats modal"
            className="p-1 border border-[#141413]"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        <form onSubmit={submit} className="space-y-4">
          <div>
            <label htmlFor="seats-input" className="block text-xs font-mono uppercase mb-1">
              Seats to Add
            </label>
            <input
              id="seats-input"
              type="number"
              min={1}
              step={1}
              required
              value={seats}
              onChange={(e) => setSeats(e.target.value)}
              className="w-full px-3 py-2 bg-white border-2 border-[#141413] font-mono"
            />
          </div>

          {error && (
            <p className="text-xs font-mono text-[#E04F33] bg-[#FFADAD]/30 p-2 border border-[#E04F33]">
              {error}
            </p>
          )}

          <button
            type="submit"
            disabled={saving}
            className="w-full py-2.5 bg-[#141413] text-[#FAF7F2] font-bold border-2 border-[#141413] hover:bg-[#E04F33] transition"
          >
            {saving ? "Updating Inventory..." : "Add Seats"}
          </button>
        </form>
      </div>
    </div>
  );
}
