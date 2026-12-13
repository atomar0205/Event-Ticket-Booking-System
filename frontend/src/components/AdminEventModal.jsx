import { useEffect, useState } from "react";
import { X } from "lucide-react";

const INITIAL = {
  event_code: "",
  name: "",
  venue: "",
  category: "concert",
  date_time: "",
  end_date_time: "",
  ticket_price: "",
  seats_available: "",
};

export default function AdminEventModal({ open, eventToEdit, onClose, onSave }) {
  const [form, setForm] = useState(INITIAL);
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (eventToEdit) {
      const dt = new Date(eventToEdit.date_time);
      const toLocalValue = (date) => new Date(date.getTime() - date.getTimezoneOffset() * 60000)
        .toISOString()
        .slice(0, 16);
      const localValue = toLocalValue(dt);
      const endDate = eventToEdit.end_date_time
        ? new Date(eventToEdit.end_date_time)
        : new Date(dt.getTime() + 2 * 60 * 60 * 1000);
      setForm({
        event_code: eventToEdit.event_code,
        name: eventToEdit.name,
        venue: eventToEdit.venue,
        category: eventToEdit.category,
        date_time: localValue,
        end_date_time: toLocalValue(endDate),
        ticket_price: eventToEdit.ticket_price,
        seats_available: eventToEdit.seats_available,
      });
    } else {
      setForm(INITIAL);
    }
    setError("");
  }, [eventToEdit, open]);

  if (!open) return null;

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    if (new Date(form.end_date_time) <= new Date(form.date_time)) {
      setError("End date and time must be after the start");
      return;
    }
    setSaving(true);
    try {
      await onSave(
        {
          ...form,
          date_time: new Date(form.date_time).toISOString(),
          end_date_time: new Date(form.end_date_time).toISOString(),
          ticket_price: Number(form.ticket_price),
          seats_available: parseInt(form.seats_available, 10),
        },
        eventToEdit?.id
      );
      onClose();
    } catch (err) {
      setError(err.response?.data?.detail || "Could not save event");
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center p-4 z-50">
      <div className="bg-[#FAF7F2] border-2 border-[#141413] shadow-stub max-w-lg w-full p-6">
        <div className="flex items-center justify-between mb-4">
          <h2 className="font-display font-bold text-xl">
            {eventToEdit ? "Edit Event" : "Add New Event"}
          </h2>
          <button
            onClick={onClose}
            aria-label="Close event modal"
            className="p-1 border border-[#141413]"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        <form onSubmit={submit} className="space-y-3 text-sm">
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block font-mono text-xs mb-1">Event Code</label>
              <input
                required
                placeholder="JAZZ-101"
                value={form.event_code}
                onChange={(e) => setForm({ ...form, event_code: e.target.value })}
                className="w-full px-3 py-2 bg-white border-2 border-[#141413] font-mono uppercase"
              />
            </div>
            <div>
              <label className="block font-mono text-xs mb-1">Category</label>
              <select
                value={form.category}
                onChange={(e) => setForm({ ...form, category: e.target.value })}
                className="w-full px-3 py-2 bg-white border-2 border-[#141413]"
              >
                <option value="concert">Concert</option>
                <option value="conference">Conference</option>
                <option value="sports">Sports</option>
                <option value="theatre">Theatre</option>
              </select>
            </div>
          </div>

          <div>
            <label className="block font-mono text-xs mb-1">Event Name</label>
            <input
              required
              value={form.name}
              onChange={(e) => setForm({ ...form, name: e.target.value })}
              className="w-full px-3 py-2 bg-white border-2 border-[#141413]"
            />
          </div>

          <div>
            <label className="block font-mono text-xs mb-1">Venue</label>
            <input
              required
              value={form.venue}
              onChange={(e) => setForm({ ...form, venue: e.target.value })}
              className="w-full px-3 py-2 bg-white border-2 border-[#141413]"
            />
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block font-mono text-xs mb-1">Start date & time</label>
              <input
                type="datetime-local"
                required
                value={form.date_time}
                onChange={(e) => setForm({ ...form, date_time: e.target.value })}
                className="w-full px-2.5 py-2 bg-white border-2 border-[#141413] text-xs"
              />
            </div>
            <div>
              <label className="block font-mono text-xs mb-1">End date & time</label>
              <input
                type="datetime-local"
                required
                value={form.end_date_time}
                onChange={(e) => setForm({ ...form, end_date_time: e.target.value })}
                className="w-full px-2.5 py-2 bg-white border-2 border-[#141413] text-xs"
              />
            </div>
            <div>
              <label className="block font-mono text-xs mb-1">Price (₹)</label>
              <input
                type="number"
                min={0}
                step="0.01"
                required
                value={form.ticket_price}
                onChange={(e) => setForm({ ...form, ticket_price: e.target.value })}
                className="w-full px-3 py-2 bg-white border-2 border-[#141413] font-mono"
              />
            </div>
            <div>
              <label className="block font-mono text-xs mb-1">
                {eventToEdit ? "Seats available" : "Starting seats"}
              </label>
              <input
                type="number"
                min={0}
                required
                value={form.seats_available}
                onChange={(e) => setForm({ ...form, seats_available: e.target.value })}
                className="w-full px-3 py-2 bg-white border-2 border-[#141413] font-mono"
              />
              {!eventToEdit && (
                <p className="mt-1 text-[10px] leading-snug text-[#141413]/65">
                  Attendees will see this many available seats in the seat picker.
                </p>
              )}
            </div>
          </div>

          {error && (
            <p className="text-xs font-mono text-[#E04F33] bg-[#FFADAD]/30 p-2 border border-[#E04F33]">
              {error}
            </p>
          )}

          <button
            type="submit"
            disabled={saving}
            className="w-full py-2.5 bg-[#E04F33] text-white font-bold border-2 border-[#141413] shadow-stub-sm"
          >
            {saving ? "Saving..." : eventToEdit ? "Update Event" : "Create Event"}
          </button>
        </form>
      </div>
    </div>
  );
}
