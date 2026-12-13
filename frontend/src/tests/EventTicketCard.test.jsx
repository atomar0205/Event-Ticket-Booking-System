import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import EventTicketCard from "../components/EventTicketCard";

const futureIso = new Date(Date.now() + 86400000 * 3).toISOString();
const pastIso = new Date(Date.now() - 3600000).toISOString();

const baseEvent = {
  id: 1,
  event_code: "JAZZ-101",
  name: "Vinyl Night",
  venue: "Blue Note Loft",
  category: "concert",
  date_time: futureIso,
  ticket_price: 900,
  seats_available: 12,
};

describe("EventTicketCard", () => {
  it("enables Book button for upcoming event with seats and triggers onBook", async () => {
    const user = userEvent.setup();
    const onBook = vi.fn();

    render(<EventTicketCard event={baseEvent} isAdmin={false} onBook={onBook} />);

    const bookBtn = screen.getByRole("button", { name: "Book" });
    expect(bookBtn).toBeEnabled();
    await user.click(bookBtn);
    expect(onBook).toHaveBeenCalledWith(baseEvent);
  });

  it("disables Book button when event is sold out", () => {
    render(
      <EventTicketCard
        event={{ ...baseEvent, seats_available: 0 }}
        isAdmin={false}
      />
    );

    const btn = screen.getByRole("button", { name: "Sold Out" });
    expect(btn).toBeDisabled();
  });

  it("disables Book button when event has already started", () => {
    render(
      <EventTicketCard
        event={{ ...baseEvent, date_time: pastIso }}
        isAdmin={false}
      />
    );

    const btn = screen.getByRole("button", { name: "Started" });
    expect(btn).toBeDisabled();
  });

  it("renders admin controls only for admin users", () => {
    const { rerender } = render(
      <EventTicketCard event={baseEvent} isAdmin={false} />
    );
    expect(screen.queryByRole("button", { name: /\+Seats/i })).not.toBeInTheDocument();

    rerender(<EventTicketCard event={baseEvent} isAdmin={true} />);
    expect(screen.getByRole("button", { name: /\+Seats/i })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Edit/i })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Delete/i })).toBeInTheDocument();
  });
});
