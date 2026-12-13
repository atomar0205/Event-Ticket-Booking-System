import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";
import CommunityPage from "../pages/CommunityPage";

const api = vi.hoisted(() => ({
  getEvents: vi.fn(),
  createGroupPlan: vi.fn(),
  deleteGroupPlan: vi.fn(),
  getGroupPlans: vi.fn(),
  joinGroupPlan: vi.fn(),
}));

vi.mock("../api/eventsApi", () => ({ getEvents: api.getEvents }));
vi.mock("../api/communityApi", () => ({
  createGroupPlan: api.createGroupPlan,
  deleteGroupPlan: api.deleteGroupPlan,
  getGroupPlans: api.getGroupPlans,
  joinGroupPlan: api.joinGroupPlan,
}));

const group = {
  id: 12,
  event_id: 5,
  event_name: "A Night at the Museum",
  event_date_time: "2027-04-08T19:00:00Z",
  seats_goal: 4,
  invite_code: "museum-plan",
  is_member: true,
  members: [{ user_id: 8, name: "Sam", booked_tickets: 0, booked_seats: [] }],
};

describe("CommunityPage", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    api.getEvents.mockResolvedValue([{ id: 5, name: group.event_name }]);
    api.getGroupPlans.mockResolvedValue([group]);
    api.deleteGroupPlan.mockResolvedValue({ deleted: true });
  });

  it("shows group plan deletion only to admins and confirms before deleting", async () => {
    const user = userEvent.setup();
    const onNotify = vi.fn();
    const { rerender } = render(
      <CommunityPage user={{ is_admin: false }} onNotify={onNotify} />
    );

    await screen.findByRole("heading", { name: "A Night at the Museum" });
    expect(screen.queryByRole("button", { name: "Delete plan" })).not.toBeInTheDocument();
    expect(screen.queryByText("Give the crowd a goal")).not.toBeInTheDocument();

    rerender(<CommunityPage user={{ is_admin: true }} onNotify={onNotify} />);
    await waitFor(() => {
      expect(screen.getByRole("button", { name: "Delete plan" })).toBeInTheDocument();
    });

    await user.click(screen.getByRole("button", { name: "Delete plan" }));
    expect(screen.getByText(/Existing tickets will remain/)).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Delete" }));

    await waitFor(() => {
      expect(api.deleteGroupPlan).toHaveBeenCalledWith(12);
    });
  });
});
