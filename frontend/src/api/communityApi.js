import api from "./client";

export const getGroupPlans = () =>
  api.get("/api/community/group-plans").then((res) => res.data);

export const createGroupPlan = (payload) =>
  api.post("/api/community/group-plans", payload).then((res) => res.data);

export const deleteGroupPlan = (id) =>
  api.delete(`/api/community/group-plans/${id}`).then((res) => res.data);

export const joinGroupPlan = (code) =>
  api.post(`/api/community/group-plans/${encodeURIComponent(code)}/join`).then((res) => res.data);
