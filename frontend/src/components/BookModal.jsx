import { useEffect, useState } from "react";
import { Armchair, X } from "lucide-react";
import { getAvailableSeats } from "../api/bookingsApi";

export default function BookModal({ event, onClose, onConfirm, groupCode }) {
  const [availableSeats, setAvailableSeats] = useState([]);
  const [selectedSeats, setSelectedSeats] = useState([]);
  const [loadingSeats, setLoadingSeats] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const availableCount = availableSeats.length;

  useEffect(() => {
    let cancelled = false;
    setAvailableSeats([]);
    setSelectedSeats([]);
    setError("");

    if (!event) return undefined;

    setLoadingSeats(true);
    getAvailableSeats(event.id)
      .then((seats) => {
        if (!cancelled) setAvailableSeats(seats);
      })
      .catch((err) => {
        if (!cancelled) {
          setError(err.response?.data?.detail || "Could not load available seats");
        }
      })
      .finally(() => {
        if (!cancelled) setLoadingSeats(false);
      });

    return () => {
      cancelled = true;
    };
  }, [event]);

  if (!event) return null;

  const toggleSeat = (seat) => {
    setError("");
    setSelectedSeats((current) =>
      current.includes(seat)
        ? current.filter((selected) => selected !== seat)
        : [...current, seat]
    );
  };

  const submit = async (e) => {
    e.preventDefault();
    if (selectedSeats.length < 1 || selectedSeats.length > availableCount) {
      setError(`Select between 1 and ${availableCount} available seats`);
      return;
    }

    setError("");
    setLoading(true);
    try {
      await onConfirm(event.id, selectedSeats, groupCode);
      onClose();
    } catch (err) {
      setError(err.response?.data?.detail || "Could not complete booking");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center p-4 z-50">
      <div className="bg-[#FAF7F2] border-2 border-[#141413] shadow-stub max-w-lg w-full max-h-[90vh] overflow-y-auto p-6">
        <div className="flex items-start justify-between mb-4">
          <div>
            <span className="font-mono text-xs text-[#E04F33] font-semibold">
              #{event.event_code}
            </span>
            <h2 className="font-display font-bold text-xl">{event.name}</h2>
            <p className="mt-1 font-mono text-xs text-[#141413]/70">
              Starts {new Date(event.date_time).toLocaleString()}
            </p>
            {event.end_date_time && (
              <p className="font-mono text-xs text-[#141413]/70">
                Ends {new Date(event.end_date_time).toLocaleString()}
              </p>
            )}
            <p className="mt-1 font-mono text-xs text-[#141413]/65">
              {loadingSeats ? "Loading seats…" : `${availableCount} seats currently available`}
            </p>
          </div>
          <button
            onClick={onClose}
            aria-label="Close booking modal"
            className="p-1 border border-[#141413]"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        <form onSubmit={submit} className="space-y-4">
          {groupCode && (
            <p className="border border-[#141413] bg-[#F4D35E]/40 p-2 font-mono text-xs">
              Booking as part of group <strong>{groupCode}</strong>. Share seats with your friends so you can sit together.
            </p>
          )}
          <section aria-label="Available seats" className="bg-white border-2 border-[#141413] p-4">
            <div className="mx-auto mb-5 max-w-xs border-2 border-[#141413] bg-[#141413] py-1.5 text-center font-mono text-xs tracking-[0.25em] text-white">
              STAGE
            </div>

            {loadingSeats ? (
              <p className="py-6 text-center font-mono text-sm">Loading available seats…</p>
            ) : availableSeats.length ? (
              <div className="grid grid-cols-5 sm:grid-cols-8 gap-2">
                {availableSeats.map((seat) => {
                  const selected = selectedSeats.includes(seat);
                  return (
                    <button
                      key={seat}
                      type="button"
                      aria-pressed={selected}
                      aria-label={`Seat ${seat}${selected ? ", selected" : ", available"}`}
                      onClick={() => toggleSeat(seat)}
                      className={`min-h-11 flex flex-col items-center justify-center border-2 text-[10px] font-mono transition ${
                        selected
                          ? "border-[#141413] bg-[#E04F33] text-white"
                          : "border-[#141413]/30 bg-[#FAF7F2] text-[#141413] hover:border-[#141413] hover:bg-[#F4D35E]"
                      }`}
                    >
                      <Armchair className="h-4 w-4" aria-hidden="true" />
                      {seat}
                    </button>
                  );
                })}
              </div>
            ) : (
              <p className="py-6 text-center font-mono text-sm text-[#E04F33]">
                No seats are currently available.
              </p>
            )}

            <div className="mt-4 flex flex-wrap items-center justify-center gap-x-5 gap-y-2 font-mono text-[11px]">
              <span className="inline-flex items-center gap-1.5">
                <span className="h-3 w-3 border border-[#141413]/30 bg-[#FAF7F2]" /> Available
              </span>
              <span className="inline-flex items-center gap-1.5">
                <span className="h-3 w-3 border border-[#141413] bg-[#E04F33]" /> Selected
              </span>
            </div>
          </section>

          <div className="bg-white border border-[#141413] p-3 flex justify-between font-mono text-sm">
            <span>{selectedSeats.length} seat(s) selected</span>
            <span className="font-bold">
              ₹{(Number(event.ticket_price) * selectedSeats.length).toFixed(2)}
            </span>
          </div>

          {error && (
            <p className="text-xs font-mono text-[#E04F33] bg-[#FFADAD]/30 p-2 border border-[#E04F33]">
              {error}
            </p>
          )}

          <button
            type="submit"
            disabled={loading || loadingSeats || selectedSeats.length === 0}
            className="w-full py-2.5 bg-[#141413] text-[#FAF7F2] font-bold border-2 border-[#141413] hover:bg-[#E04F33] disabled:cursor-not-allowed disabled:opacity-50 transition"
          >
            {loading ? "Booking..." : "Confirm Booking"}
          </button>
        </form>
      </div>
    </div>
  );
}
