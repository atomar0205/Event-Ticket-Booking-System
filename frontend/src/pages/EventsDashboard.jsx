import { useEffect, useState } from "react";
import { Search, RotateCcw } from "lucide-react";
import { deleteEvent, getEvents, searchEvents } from "../api/eventsApi";
import { addEventSeats, bookEvent } from "../api/bookingsApi";
import { useAuth } from "../context/AuthContext";
import EventTicketCard from "../components/EventTicketCard";
import BookModal from "../components/BookModal";
import AddSeatsModal from "../components/AddSeatsModal";
import ConfirmModal from "../components/ConfirmModal";

const EMPTY_FILTERS = {
  name: "",
  venue: "",
  category: "",
  min_price: "",
  max_price: "",
  start_date: "",
  end_date: "",
};

export default function EventsDashboard({ refreshKey, onEditEvent, onNotify, groupBookingIntent, onGroupBookingComplete }) {
  const { user } = useAuth();
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState("");
  const [bookingEvent, setBookingEvent] = useState(null);
  const [seatsEvent, setSeatsEvent] = useState(null);
  const [eventToDelete, setEventToDelete] = useState(null);
  const [deleting, setDeleting] = useState(false);
  const [filters, setFilters] = useState(EMPTY_FILTERS);

  const loadEvents = async (active = filters) => {
    setLoading(true);
    setLoadError("");
    try {
      const params = {};
      if (active.name) params.name = active.name;
      if (active.venue) params.venue = active.venue;
      if (active.category) params.category = active.category;
      if (active.min_price !== "") params.min_price = active.min_price;
      if (active.max_price !== "") params.max_price = active.max_price;
      if (active.start_date) params.start_date = new Date(active.start_date).toISOString();
      if (active.end_date) {
        const end = new Date(active.end_date);
        end.setHours(23, 59, 59, 999);
        params.end_date = end.toISOString();
      }

      const data =
        Object.keys(params).length > 0
          ? await searchEvents(params)
          : await getEvents();
      setEvents(data);
    } catch (err) {
      setLoadError(err.response?.data?.detail || "Could not load events");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadEvents();
  }, [refreshKey]);

  useEffect(() => {
    if (!groupBookingIntent || loading) return;
    const targetEvent = events.find((event) => event.id === groupBookingIntent.eventId);
    if (targetEvent) {
      setBookingEvent(targetEvent);
    } else {
      onNotify?.("This group event is no longer available to book", "error");
      onGroupBookingComplete?.();
    }
  }, [groupBookingIntent, loading, events]);

  const handleBook = async (eventId, seatNumbers) => {
    const groupCode = groupBookingIntent?.eventId === eventId ? groupBookingIntent.code : undefined;
    const booked = await bookEvent(eventId, seatNumbers, groupCode);
    onNotify?.(
      `Booked ${seatNumbers.length} ticket(s) for ${booked.event.name}${groupCode ? " with your group" : ""} — seats ${booked.seat_numbers.join(", ")}`,
      "success"
    );
    await loadEvents();
  };

  const handleAddSeats = async (eventId, seats) => {
    const updated = await addEventSeats(eventId, seats);
    onNotify?.(`Added ${seats} seats to ${updated.name}`, "success");
    await loadEvents();
  };

  const handleDeleteConfirm = async () => {
    if (!eventToDelete) return;
    setDeleting(true);
    try {
      await deleteEvent(eventToDelete.id);
      onNotify?.(`Deleted "${eventToDelete.name}"`, "success");
      setEventToDelete(null);
      await loadEvents();
    } catch (err) {
      onNotify?.(err.response?.data?.detail || "Could not delete event", "error");
      setEventToDelete(null);
    } finally {
      setDeleting(false);
    }
  };

  const resetFilters = () => {
    setFilters(EMPTY_FILTERS);
    loadEvents(EMPTY_FILTERS);
  };

  return (
    <main className="max-w-6xl mx-auto px-4 sm:px-6 py-8">
      <div className="mb-8">
        <p className="font-mono text-xs uppercase text-[#E04F33] font-semibold">
          Upcoming Schedule
        </p>
        <h1 className="font-display font-extrabold text-3xl sm:text-4xl mt-1">
          Now Booking
        </h1>
      </div>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          loadEvents();
        }}
        className="bg-white border-2 border-[#141413] shadow-stub-sm p-4 mb-8 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3"
      >
        <input
          placeholder="Event name..."
          value={filters.name}
          onChange={(e) => setFilters({ ...filters, name: e.target.value })}
          className="px-3 py-2 border border-[#141413] bg-[#FAF7F2] text-sm"
        />
        <input
          placeholder="Venue..."
          value={filters.venue}
          onChange={(e) => setFilters({ ...filters, venue: e.target.value })}
          className="px-3 py-2 border border-[#141413] bg-[#FAF7F2] text-sm"
        />
        <select
          value={filters.category}
          onChange={(e) => setFilters({ ...filters, category: e.target.value })}
          className="px-3 py-2 border border-[#141413] bg-[#FAF7F2] text-sm"
        >
          <option value="">All Categories</option>
          <option value="concert">Concert</option>
          <option value="conference">Conference</option>
          <option value="sports">Sports</option>
          <option value="theatre">Theatre</option>
        </select>
        <div className="grid grid-cols-2 gap-2">
          <input
            type="number"
            min={0}
            placeholder="Min ₹"
            value={filters.min_price}
            onChange={(e) => setFilters({ ...filters, min_price: e.target.value })}
            className="px-2.5 py-2 border border-[#141413] bg-[#FAF7F2] text-sm font-mono"
          />
          <input
            type="number"
            min={0}
            placeholder="Max ₹"
            value={filters.max_price}
            onChange={(e) => setFilters({ ...filters, max_price: e.target.value })}
            className="px-2.5 py-2 border border-[#141413] bg-[#FAF7F2] text-sm font-mono"
          />
        </div>
        <input
          type="date"
          aria-label="Start date"
          value={filters.start_date}
          onChange={(e) => setFilters({ ...filters, start_date: e.target.value })}
          className="px-3 py-2 border border-[#141413] bg-[#FAF7F2] text-sm"
        />
        <input
          type="date"
          aria-label="End date"
          value={filters.end_date}
          onChange={(e) => setFilters({ ...filters, end_date: e.target.value })}
          className="px-3 py-2 border border-[#141413] bg-[#FAF7F2] text-sm"
        />
        <div className="sm:col-span-2 flex gap-2">
          <button
            type="submit"
            className="flex-1 inline-flex items-center justify-center gap-1.5 bg-[#141413] text-white text-sm font-semibold px-3 py-2"
          >
            <Search className="w-4 h-4" /> Search
          </button>
          <button
            type="button"
            onClick={resetFilters}
            className="px-3 border border-[#141413] hover:bg-[#FAF7F2] inline-flex items-center gap-1 text-sm"
          >
            <RotateCcw className="w-4 h-4" /> Reset
          </button>
        </div>
      </form>

      {loadError && (
        <div className="mb-6 bg-[#FFADAD]/40 border-2 border-[#E04F33] p-4 font-mono text-xs text-[#141413]">
          {loadError}
        </div>
      )}

      {loading ? (
        <p className="font-mono text-sm">Loading events...</p>
      ) : events.length === 0 ? (
        <div className="bg-white border-2 border-[#141413] p-10 text-center">
          <p className="font-display font-bold text-xl">No matching events found</p>
          <p className="text-sm text-[#141413]/70 mt-1">
            Adjust your filters or check back later.
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {events.map((ev) => (
            <EventTicketCard
              key={ev.id}
              event={ev}
              isAdmin={user?.is_admin}
              onBook={setBookingEvent}
              onEdit={onEditEvent}
              onDelete={setEventToDelete}
              onAddSeats={setSeatsEvent}
            />
          ))}
        </div>
      )}

      <BookModal
        event={bookingEvent}
        groupCode={groupBookingIntent && groupBookingIntent.eventId === bookingEvent?.id ? groupBookingIntent.code : undefined}
        onClose={() => {
          setBookingEvent(null);
          onGroupBookingComplete?.();
        }}
        onConfirm={handleBook}
      />

      <AddSeatsModal
        event={seatsEvent}
        onClose={() => setSeatsEvent(null)}
        onConfirm={handleAddSeats}
      />

      <ConfirmModal
        open={Boolean(eventToDelete)}
        title="Delete Event"
        message={
          eventToDelete
            ? `Delete "${eventToDelete.name}" (#${eventToDelete.event_code})? Events with active confirmed bookings cannot be deleted.`
            : ""
        }
        confirmLabel="Delete Event"
        busy={deleting}
        onCancel={() => setEventToDelete(null)}
        onConfirm={handleDeleteConfirm}
      />
    </main>
  );
}
