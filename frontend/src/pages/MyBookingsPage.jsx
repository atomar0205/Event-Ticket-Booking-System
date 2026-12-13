import { useEffect, useState } from "react";
import { cancelBooking, getMyBookings } from "../api/bookingsApi";
import ConfirmModal from "../components/ConfirmModal";

export default function MyBookingsPage({ onNotify }) {
  const [bookings, setBookings] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [bookingToCancel, setBookingToCancel] = useState(null);
  const [cancelling, setCancelling] = useState(false);

  const loadBookings = async () => {
    setLoading(true);
    setError("");
    try {
      const data = await getMyBookings();
      setBookings(data);
    } catch (err) {
      setError(err.response?.data?.detail || "Could not load your bookings");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadBookings();
  }, []);

  const confirmCancel = async () => {
    if (!bookingToCancel) return;
    setCancelling(true);
    try {
      await cancelBooking(bookingToCancel.id);
      onNotify?.(
        `Cancelled ${bookingToCancel.tickets} ticket(s) for ${bookingToCancel.event.name}`,
        "success"
      );
      setBookingToCancel(null);
      await loadBookings();
    } catch (err) {
      onNotify?.(err.response?.data?.detail || "Could not cancel booking", "error");
      setBookingToCancel(null);
    } finally {
      setCancelling(false);
    }
  };

  return (
    <main className="max-w-4xl mx-auto px-4 sm:px-6 py-8">
      <div className="mb-8">
        <p className="font-mono text-xs uppercase text-[#E04F33] font-semibold">
          Pass Wallet
        </p>
        <h1 className="font-display font-extrabold text-3xl mt-1">My Bookings</h1>
      </div>

      {error && (
        <div className="mb-6 bg-[#FFADAD]/40 border-2 border-[#E04F33] p-4 font-mono text-xs">
          {error}
        </div>
      )}

      {loading ? (
        <p className="font-mono text-sm">Loading bookings...</p>
      ) : bookings.length === 0 ? (
        <div className="bg-white border-2 border-[#141413] p-10 text-center">
          <p className="font-display font-bold text-xl">No bookings yet</p>
          <p className="text-sm text-[#141413]/70 mt-1">
            Browse upcoming events to book your first pass.
          </p>
        </div>
      ) : (
        <div className="space-y-4">
          {bookings.map((b) => {
            const started = new Date(b.event.date_time) <= new Date();
            const canCancel = b.status === "confirmed" && !started;

            return (
              <div
                key={b.id}
                className="bg-white border-2 border-[#141413] shadow-stub-sm p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4"
              >
                <div>
                  <div className="flex items-center gap-2 mb-1">
                    <span className="font-mono text-xs px-2 py-0.5 border border-[#141413] bg-[#FAF7F2]">
                      #{b.event.event_code}
                    </span>
                    <span
                      className={`font-mono text-xs uppercase px-2 py-0.5 border border-[#141413] font-semibold ${
                        b.status === "confirmed" ? "bg-[#CAFFBF]" : "bg-[#FFADAD]"
                      }`}
                    >
                      {b.status}
                    </span>
                  </div>
                  <h3 className="font-display font-bold text-lg">{b.event.name}</h3>
                  <p className="text-xs font-mono text-[#141413]/75 mt-1">
                    Starts {new Date(b.event.date_time).toLocaleString()}
                    {b.event.end_date_time && ` · Ends ${new Date(b.event.end_date_time).toLocaleString()}`}
                  </p>
                  <p className="text-xs font-mono text-[#141413]/75 mt-1">
                    {b.tickets} ticket(s) · Total ₹{Number(b.total_price).toFixed(2)} · Booked{" "}
                    {new Date(b.booked_at).toLocaleString()}
                  </p>
                  {b.seat_numbers?.length > 0 && (
                    <p className="text-xs font-mono font-semibold mt-1">
                      Seats: {b.seat_numbers.join(", ")}
                    </p>
                  )}
                </div>

                {canCancel && (
                  <button
                    onClick={() => setBookingToCancel(b)}
                    className="px-4 py-2 text-xs font-mono font-bold uppercase border-2 border-[#141413] bg-[#FAF7F2] hover:bg-[#FFADAD] transition self-start sm:self-center"
                  >
                    Cancel
                  </button>
                )}
              </div>
            );
          })}
        </div>
      )}

      <ConfirmModal
        open={Boolean(bookingToCancel)}
        title="Cancel Booking"
        message={
          bookingToCancel
            ? `Cancel your ${bookingToCancel.tickets} ticket(s) for "${bookingToCancel.event.name}"? Your seats will be released back to the box office.`
            : ""
        }
        confirmLabel="Yes, Cancel"
        busy={cancelling}
        onCancel={() => setBookingToCancel(null)}
        onConfirm={confirmCancel}
      />
    </main>
  );
}
