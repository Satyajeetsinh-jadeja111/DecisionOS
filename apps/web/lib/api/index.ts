import { auth } from "./auth";
import { openRunStream } from "./events";
import {
  billing,
  claims,
  decisions,
  evidence,
  org,
  outcomes,
  reports,
  runs,
} from "./resources";

export const api = {
  auth,
  decisions,
  runs,
  evidence,
  claims,
  reports,
  outcomes,
  org,
  billing,
  openRunStream,
};

export { ApiError, API_BASE } from "./client";
export { getToken, setToken, subscribeToken } from "./token";
export * from "./types";
export type { StreamState } from "./events";
export type { PublicReport } from "./resources";
