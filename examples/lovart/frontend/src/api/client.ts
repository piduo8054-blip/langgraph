import axios from "axios";
import type { InterruptPayload, LovartState } from "../types";

export interface ChatResponse {
  state: LovartState;
  interrupt?: InterruptPayload;
}

const baseURL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

export const apiClient = axios.create({
  baseURL,
  withCredentials: false,
});

export async function sendChat(
  message: string,
  uploads: string[] = [],
  state?: LovartState,
): Promise<ChatResponse> {
  const response = await apiClient.post<ChatResponse>("/api/lovart/chat", {
    message,
    uploads,
    state,
  });
  return response.data;
}
