import api from "./client";

export const bookEvent = (eventId, seatNumbers, groupCode) =>
  api
    .post(`/api/events/${eventId}/book`, {
      tickets: seatNumbers.length,
      seat_numbers: seatNumbers,
      ...(groupCode ? { group_code: groupCode } : {}),
    })
    .then((res) => res.data);

export const getAvailableSeats = (eventId) =>
  api.get(`/api/events/${eventId}/seats`).then((res) => res.data);

export const addEventSeats = (eventId, seats) =>
  api.post(`/api/events/${eventId}/add-seats`, { seats }).then((res) => res.data);

export const getMyBookings = () =>
  api.get("/api/bookings/me").then((res) => res.data);

export const cancelBooking = (bookingId) =>
  api.post(`/api/bookings/${bookingId}/cancel`).then((res) => res.data);
