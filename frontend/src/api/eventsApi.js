import api from "./client";

export const getEvents = () =>
  api.get("/api/events").then((res) => res.data);

export const searchEvents = (params) =>
  api.get("/api/events/search", { params }).then((res) => res.data);

export const createEvent = (payload) =>
  api.post("/api/events", payload).then((res) => res.data);

export const updateEvent = (id, payload) =>
  api.put(`/api/events/${id}`, payload).then((res) => res.data);

export const deleteEvent = (id) =>
  api.delete(`/api/events/${id}`);
