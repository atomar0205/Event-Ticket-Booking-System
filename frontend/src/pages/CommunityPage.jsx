import { useEffect, useState } from "react";
import { getEvents } from "../api/eventsApi";
import {
  createGroupPlan,
  deleteGroupPlan,
  getGroupPlans,
  joinGroupPlan,
} from "../api/communityApi";
import ConfirmModal from "../components/ConfirmModal";

export default function CommunityPage({ user, onNotify, onBookGroup }) {
  const [events, setEvents] = useState([]);
  const [groups, setGroups] = useState([]);
  const [loading, setLoading] = useState(true);
  const [pageError, setPageError] = useState("");
  const [groupForm, setGroupForm] = useState({ event_id: "", seats_goal: 4 });
  const [inviteCode, setInviteCode] = useState(() => new URLSearchParams(window.location.search).get("group") || "");
  const [busyKey, setBusyKey] = useState("");
  const [deleteTarget, setDeleteTarget] = useState(null);
  const [deleting, setDeleting] = useState(false);

  const loadData = async () => {
    setLoading(true);
    setPageError("");
    try {
      const [eventData, groupData] = await Promise.all([getEvents(), getGroupPlans()]);
      setEvents(eventData);
      setGroups(groupData);
      if (!groupForm.event_id && eventData.length) {
        setGroupForm((current) => ({ ...current, event_id: String(eventData[0].id) }));
      }
    } catch (err) {
      setPageError(err.response?.data?.detail || "Could not load the community hub");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const act = async (key, action, successMessage) => {
    setBusyKey(key);
    try {
      await action();
      await loadData();
      if (successMessage) onNotify?.(successMessage, "success");
    } catch (err) {
      onNotify?.(err.response?.data?.detail || "That action could not be completed", "error");
    } finally {
      setBusyKey("");
    }
  };

  const submitGroup = async (e) => {
    e.preventDefault();
    await act("group", async () => {
      await createGroupPlan({ event_id: Number(groupForm.event_id), seats_goal: Number(groupForm.seats_goal) });
    }, "Group plan created — copy its invite link below");
  };

  const submitJoin = async (e) => {
    e.preventDefault();
    if (!inviteCode.trim()) return;
    await act("join", async () => {
      await joinGroupPlan(inviteCode.trim());
      setInviteCode("");
      if (new URLSearchParams(window.location.search).has("group")) {
        window.history.replaceState({}, "", window.location.pathname);
      }
    }, "You joined the group plan");
  };

  const confirmDelete = async () => {
    if (!deleteTarget) return;
    setDeleting(true);
    try {
      await deleteGroupPlan(deleteTarget.id);
      setDeleteTarget(null);
      await loadData();
      onNotify?.("Group plan deleted", "success");
    } catch (err) {
      onNotify?.(err.response?.data?.detail || "Could not delete this item", "error");
    } finally {
      setDeleting(false);
    }
  };

  const copyInvite = async (group) => {
    const link = `${window.location.origin}/?group=${encodeURIComponent(group.invite_code)}`;
    try {
      await navigator.clipboard.writeText(link);
      onNotify?.("Invite link copied", "success");
    } catch {
      window.prompt("Copy this group invite link", link);
    }
  };

  return (
    <main className="max-w-6xl mx-auto px-4 sm:px-6 py-8 space-y-10">
      <header>
        <p className="font-mono text-xs uppercase text-[#E04F33] font-semibold">Community features</p>
        <h1 className="font-display font-extrabold text-3xl sm:text-4xl mt-1">Community Lab</h1>
        <p className="text-sm text-[#141413]/70 mt-2">Make plans with friends and book together.</p>
      </header>

      {pageError && <div className="border-2 border-[#E04F33] bg-[#FFADAD]/30 p-3 font-mono text-xs">{pageError}</div>}
      {loading && <p className="font-mono text-sm">Refreshing community activity…</p>}

      <section className="grid lg:grid-cols-[0.9fr_1.1fr] gap-5">
        <div className="space-y-4">
          <form onSubmit={submitGroup} className="bg-white border-2 border-[#141413] shadow-stub p-5 space-y-3">
            <div><p className="font-mono text-xs uppercase text-[#E04F33]">Group plan links</p><h2 className="font-display font-bold text-xl">Make it a night out</h2></div>
            <select required value={groupForm.event_id} onChange={(e) => setGroupForm({ ...groupForm, event_id: e.target.value })} className="w-full px-3 py-2 border-2 border-[#141413] bg-[#FAF7F2] text-sm"><option value="">Choose an event</option>{events.map((event) => <option key={event.id} value={event.id}>{event.name}</option>)}</select>
            <label className="block text-xs font-mono">Group size goal<input type="number" min={2} max={20} required value={groupForm.seats_goal} onChange={(e) => setGroupForm({ ...groupForm, seats_goal: e.target.value })} className="mt-1 w-full px-3 py-2 border-2 border-[#141413] bg-[#FAF7F2]" /></label>
            <button disabled={busyKey === "group" || events.length === 0} className="w-full bg-[#E04F33] text-white border-2 border-[#141413] py-2 font-bold">Create shareable group plan</button>
          </form>
          <form onSubmit={submitJoin} className="bg-white border-2 border-[#141413] p-4 flex gap-2">
            <input placeholder="Paste a group invite code" value={inviteCode} onChange={(e) => setInviteCode(e.target.value)} className="min-w-0 flex-1 px-3 py-2 border border-[#141413] text-sm" />
            <button disabled={busyKey === "join" || !inviteCode.trim()} className="bg-[#141413] text-white px-3 text-xs font-bold">Join</button>
          </form>
        </div>
        <div className="space-y-3">
          {groups.length === 0 ? <div className="bg-white border-2 border-dashed border-[#141413]/40 p-6 text-sm">No group plans yet. Create one and share the invite link.</div> : groups.map((group) => {
            const booked = group.members.reduce((sum, member) => sum + member.booked_tickets, 0);
            return <article key={group.id} className="bg-white border-2 border-[#141413] p-4">
              <p className="font-mono text-[11px] uppercase text-[#E04F33]">{new Date(group.event_date_time).toLocaleString()}</p>
              <h3 className="font-display font-bold text-lg">{group.event_name}</h3>
              <p className="font-mono text-xs mt-1">{group.members.length}/{group.seats_goal} joined · {booked} tickets booked</p>
              <div className="mt-3 flex flex-wrap gap-2">{group.members.map((member) => <span key={member.user_id} className={`px-2 py-1 border border-[#141413] text-[11px] font-mono ${member.booked_tickets ? "bg-[#CAFFBF]" : "bg-[#FAF7F2]"}`}>{member.name} {member.booked_tickets ? `· seats ${member.booked_seats.join(", ")}` : "· planning"}</span>)}</div>
              <div className="mt-3 flex flex-wrap gap-2">
                <button onClick={() => copyInvite(group)} className="border border-[#141413] px-3 py-1.5 text-xs font-bold">Copy invite link</button>
                {!group.is_member && <button onClick={() => act(`join-${group.id}`, () => joinGroupPlan(group.invite_code), "You joined the group plan")} className="border border-[#141413] px-3 py-1.5 text-xs font-bold hover:bg-[#CAFFBF]">Join this plan</button>}
                {group.is_member && <button onClick={() => onBookGroup?.(group)} className="bg-[#E04F33] border-2 border-[#141413] text-white px-3 py-1.5 text-xs font-bold">Book my group seat</button>}
                {user?.is_admin && <button onClick={() => setDeleteTarget({ type: "group", id: group.id, name: group.event_name })} className="border border-[#E04F33] px-3 py-1.5 text-xs font-bold text-[#E04F33] hover:bg-[#FFADAD]/30">Delete plan</button>}
              </div>
            </article>;
          })}
        </div>
      </section>

      <ConfirmModal
        open={Boolean(deleteTarget)}
        title="Delete Group Plan"
        message={`Delete the group plan for "${deleteTarget?.name}"? Existing tickets will remain, but will no longer be linked to this plan.`}
        confirmLabel="Delete"
        busy={deleting}
        onCancel={() => setDeleteTarget(null)}
        onConfirm={confirmDelete}
      />
    </main>
  );
}
