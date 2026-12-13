import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import MyBookingsPage from "../pages/MyBookingsPage";
import * as bookingsApi from "../api/bookingsApi";

vi.mock("../api/bookingsApi");

const futureIso = new Date(Date.now() + 86400000 * 2).toISOString();
const pastIso = new Date(Date.now() - 3600000).toISOString();

describe("MyBookingsPage", () => {
  it("shows Cancel button only for confirmed upcoming bookings and cancels via modal", async () => {
    const user = userEvent.setup();
    bookingsApi.getMyBookings.mockResolvedValue([
      {
        id: 10,
        tickets: 2,
        total_price: 1200,
        booked_at: new Date().toISOString(),
        status: "confirmed",
        event: { event_code: "LIVE-1", name: "Upcoming Show", date_time: futureIso },
      },
      {
        id: 11,
        tickets: 1,
        total_price: 500,
        booked_at: new Date().toISOString(),
        status: "cancelled",
        event: { event_code: "LIVE-2", name: "Already Cancelled", date_time: futureIso },
      },
      {
        id: 12,
        tickets: 1,
        total_price: 500,
        booked_at: new Date().toISOString(),
        status: "confirmed",
        event: { event_code: "OLD-1", name: "Past Show", date_time: pastIso },
      },
    ]);
    bookingsApi.cancelBooking.mockResolvedValue({ id: 10, status: "cancelled" });

    render(<MyBookingsPage onNotify={vi.fn()} />);

    await waitFor(() => {
      expect(screen.getByText("Upcoming Show")).toBeInTheDocument();
    });

    const cancelButtons = screen.getAllByRole("button", { name: "Cancel" });
    expect(cancelButtons).toHaveLength(1);

    await user.click(cancelButtons[0]);
    await user.click(screen.getByRole("button", { name: "Yes, Cancel" }));

    await waitFor(() => {
      expect(bookingsApi.cancelBooking).toHaveBeenCalledWith(10);
    });
  });
});
