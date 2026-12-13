import { useEffect, useState } from "react";
import { createEvent, updateEvent } from "./api/eventsApi";
import { AuthProvider, useAuth } from "./context/AuthContext";
import AuthPage from "./pages/AuthPage";
import EventsDashboard from "./pages/EventsDashboard";
import MyBookingsPage from "./pages/MyBookingsPage";
import CommunityPage from "./pages/CommunityPage";
import Navbar from "./components/Navbar";
import AdminEventModal from "./components/AdminEventModal";
import Toast from "./components/Toast";

function Workspace() {
  const { user } = useAuth();
  const [page, setPage] = useState(() => new URLSearchParams(window.location.search).has("group") ? "community" : "events");
  const [refreshKey, setRefreshKey] = useState(0);
  const [groupBookingIntent, setGroupBookingIntent] = useState(null);
  const [modalOpen, setModalOpen] = useState(false);
  const [eventToEdit, setEventToEdit] = useState(null);
  const [toast, setToast] = useState(null);

  useEffect(() => {
    if (!toast) return undefined;
    const timer = setTimeout(() => setToast(null), 4000);
    return () => clearTimeout(timer);
  }, [toast]);

  const notify = (message, type = "success") => {
    setToast({ message, type });
  };

  if (!user) return <AuthPage />;

  const handleSaveEvent = async (payload, id) => {
    if (id) {
      await updateEvent(id, payload);
      notify("Event updated", "success");
    } else {
      await createEvent(payload);
      notify("New event published", "success");
    }
    setRefreshKey((k) => k + 1);
  };

  return (
    <div className="min-h-screen bg-[#FAF7F2]">
      <Navbar
        page={page}
        setPage={setPage}
        onNewEvent={() => {
          setEventToEdit(null);
          setModalOpen(true);
        }}
      />

      {page === "events" ? (
        <EventsDashboard
          refreshKey={refreshKey}
          onNotify={notify}
          groupBookingIntent={groupBookingIntent}
          onGroupBookingComplete={() => setGroupBookingIntent(null)}
          onEditEvent={(ev) => {
            setEventToEdit(ev);
            setModalOpen(true);
          }}
        />
      ) : page === "bookings" ? (
        <MyBookingsPage onNotify={notify} />
      ) : (
        <CommunityPage
          user={user}
          onNotify={notify}
          onBookGroup={(group) => {
            setGroupBookingIntent({ eventId: group.event_id, code: group.invite_code });
            setPage("events");
          }}
        />
      )}

      <AdminEventModal
        open={modalOpen}
        eventToEdit={eventToEdit}
        onClose={() => setModalOpen(false)}
        onSave={handleSaveEvent}
      />

      <Toast toast={toast} onDismiss={() => setToast(null)} />
    </div>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <Workspace />
    </AuthProvider>
  );
}
