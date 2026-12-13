import { Calendar, MapPin, Pencil, Trash2, PlusCircle } from "lucide-react";

const CATEGORY_BG = {
  concert: "bg-[#F4D35E]",
  conference: "bg-[#9BF6FF]",
  sports: "bg-[#CAFFBF]",
  theatre: "bg-[#FFADAD]",
};

export default function EventTicketCard({
  event,
  isAdmin,
  onBook,
  onEdit,
  onDelete,
  onAddSeats,
}) {
  const eventDate = new Date(event.date_time);
  const started = eventDate <= new Date();
  const soldOut = event.seats_available <= 0;
  const cantBook = started || soldOut;
  const tagBg = CATEGORY_BG[event.category.toLowerCase()] || "bg-[#E5E0D8]";

  return (
    <article className="bg-white border-2 border-[#141413] shadow-stub flex flex-col sm:flex-row overflow-hidden">
      <div className="p-5 flex-1 flex flex-col justify-between">
        <div>
          <div className="flex items-center justify-between gap-2 mb-3">
            <span
              className={`text-xs font-mono uppercase font-semibold px-2.5 py-0.5 border border-[#141413] ${tagBg}`}
            >
              {event.category}
            </span>
            <span className="font-mono text-xs text-[#141413]/70">
              #{event.event_code}
            </span>
          </div>

          <h3 className="font-display font-bold text-xl leading-snug mb-3">
            {event.name}
          </h3>

          <div className="space-y-1.5 text-sm text-[#141413]/80">
            <p className="flex items-center gap-2">
              <MapPin className="w-4 h-4 shrink-0 text-[#E04F33]" />
              <span>{event.venue}</span>
            </p>
            <p className="flex items-center gap-2 font-mono text-xs">
              <Calendar className="w-4 h-4 shrink-0 text-[#E04F33]" />
              <span>
                Starts {eventDate.toLocaleString("en-IN", {
                  weekday: "short",
                  day: "numeric",
                  month: "short",
                  year: "numeric",
                  hour: "2-digit",
                  minute: "2-digit",
                })}
              </span>
            </p>
            {event.end_date_time && (
              <p className="flex items-center gap-2 font-mono text-xs">
                <span className="w-4 shrink-0" />
                <span>
                  Ends {new Date(event.end_date_time).toLocaleString("en-IN", {
                    weekday: "short",
                    day: "numeric",
                    month: "short",
                    year: "numeric",
                    hour: "2-digit",
                    minute: "2-digit",
                  })}
                </span>
              </p>
            )}
          </div>
        </div>

        {isAdmin && (
          <div className="mt-4 pt-3 border-t border-dashed border-[#141413]/30 flex flex-wrap gap-2">
            <button
              onClick={() => onAddSeats(event)}
              className="inline-flex items-center gap-1 text-xs font-mono px-2.5 py-1 border border-[#141413] bg-[#FAF7F2] hover:bg-[#F4D35E] transition"
            >
              <PlusCircle className="w-3.5 h-3.5" /> +Seats
            </button>
            <button
              onClick={() => onEdit(event)}
              className="inline-flex items-center gap-1 text-xs font-mono px-2.5 py-1 border border-[#141413] bg-[#FAF7F2] hover:bg-[#9BF6FF] transition"
            >
              <Pencil className="w-3.5 h-3.5" /> Edit
            </button>
            <button
              onClick={() => onDelete(event)}
              className="inline-flex items-center gap-1 text-xs font-mono px-2.5 py-1 border border-[#141413] bg-[#FAF7F2] hover:bg-[#FFADAD] transition"
            >
              <Trash2 className="w-3.5 h-3.5" /> Delete
            </button>
          </div>
        )}
      </div>

      <div className="sm:w-44 bg-[#FAF7F2] border-t-2 sm:border-t-0 sm:border-l-2 border-dashed border-[#141413] p-5 flex sm:flex-col items-center justify-between sm:justify-center text-center">
        <div>
          <p className="text-xs font-mono uppercase text-[#141413]/60">Admit One</p>
          <p className="font-display font-extrabold text-2xl mt-0.5">
            ₹{Number(event.ticket_price).toFixed(0)}
          </p>
          <p className="font-mono text-xs mt-1">
            {soldOut ? (
              <span className="text-[#E04F33] font-semibold">SOLD OUT</span>
            ) : (
              <span>{event.seats_available} seats left</span>
            )}
          </p>
        </div>

        <button
          disabled={cantBook}
          onClick={() => onBook(event)}
          className={`mt-0 sm:mt-4 w-32 py-2 px-3 text-sm font-bold border-2 border-[#141413] transition ${
            cantBook
              ? "bg-gray-200 text-gray-500 border-gray-400 cursor-not-allowed"
              : "bg-[#E04F33] text-white shadow-stub-sm hover:translate-x-[1px] hover:translate-y-[1px]"
          }`}
        >
          {started ? "Started" : soldOut ? "Sold Out" : "Book"}
        </button>
      </div>
    </article>
  );
}
