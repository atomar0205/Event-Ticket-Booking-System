import { Ticket, LogOut, Plus } from "lucide-react";
import { useAuth } from "../context/AuthContext";

export default function Navbar({ page, setPage, onNewEvent }) {
  const { user, logout } = useAuth();

  return (
    <header className="border-b-2 border-[#141413] bg-[#FAF7F2] sticky top-0 z-30">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between">
        <button
          onClick={() => setPage("events")}
          className="flex items-center gap-2.5 text-left"
        >
          <span className="bg-[#E04F33] text-white p-1.5 border-2 border-[#141413] shadow-stub-sm">
            <Ticket className="w-5 h-5" />
          </span>
          <span className="font-display font-extrabold text-xl tracking-tight">
            TICKETBOX
          </span>
        </button>

        <nav className="flex items-center gap-2 sm:gap-4">
          <button
            onClick={() => setPage("events")}
            className={`px-3 py-1.5 text-sm font-semibold border-2 transition ${
              page === "events"
                ? "bg-[#141413] text-[#FAF7F2] border-[#141413]"
                : "border-transparent hover:border-[#141413]"
            }`}
          >
            Events
          </button>

          <button
            onClick={() => setPage("bookings")}
            className={`px-3 py-1.5 text-sm font-semibold border-2 transition ${
              page === "bookings"
                ? "bg-[#141413] text-[#FAF7F2] border-[#141413]"
                : "border-transparent hover:border-[#141413]"
            }`}
          >
            My Bookings
          </button>

          <button
            onClick={() => setPage("community")}
            className={`px-3 py-1.5 text-sm font-semibold border-2 transition ${
              page === "community"
                ? "bg-[#141413] text-[#FAF7F2] border-[#141413]"
                : "border-transparent hover:border-[#141413]"
            }`}
          >
            Community
          </button>

          {user?.is_admin && (
            <button
              onClick={onNewEvent}
              className="flex items-center gap-1.5 bg-[#E04F33] text-white px-3 py-1.5 text-sm font-semibold border-2 border-[#141413] shadow-stub-sm hover:translate-x-[1px] hover:translate-y-[1px] transition"
            >
              <Plus className="w-4 h-4" />
              <span className="hidden sm:inline">Add Event</span>
            </button>
          )}

          <div className="hidden md:flex items-center gap-2 pl-3 border-l-2 border-[#141413]/20 text-xs font-mono">
            <span>{user?.name}</span>
            {user?.is_admin && (
              <span className="bg-[#F4D35E] px-1.5 py-0.5 border border-[#141413] font-semibold">
                ADMIN
              </span>
            )}
          </div>

          <button
            onClick={logout}
            title="Log out"
            aria-label="Log out"
            className="p-2 border-2 border-[#141413] hover:bg-[#141413] hover:text-white transition"
          >
            <LogOut className="w-4 h-4" />
          </button>
        </nav>
      </div>
    </header>
  );
}
