import api from "./client";

export const registerUser = (payload) =>
  api.post("/api/auth/register", payload).then((res) => res.data);

export const loginUser = (payload) =>
  api.post("/api/auth/login", payload).then((res) => res.data);
