import type { Analysis, Debate, DebateSummary, Profile, TurnResult, User } from "./types";

export class ApiError extends Error {
  constructor(message: string) {
    super(message);
    this.name = "ApiError";
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(path, {
    ...init,
    headers: {
      Accept: "application/json",
      ...(init?.body ? { "Content-Type": "application/json" } : {}),
      ...init?.headers,
    },
  });
  if (!response.ok) {
    let detail = `${response.status} ${response.statusText}`;
    try {
      const body = (await response.json()) as { detail?: unknown };
      if (typeof body.detail === "string" && body.detail) {
        detail = body.detail;
      }
    } catch {
      // The body was not JSON. Keep the status text.
    }
    throw new ApiError(detail);
  }
  return (await response.json()) as T;
}

export const api = {
  createUser(displayName: string): Promise<User> {
    return request("/api/users", {
      method: "POST",
      body: JSON.stringify({ display_name: displayName }),
    });
  },
  getUser(userId: string): Promise<User> {
    return request(`/api/users/${userId}`);
  },
  getProfile(userId: string): Promise<Profile> {
    return request(`/api/users/${userId}/profile`);
  },
  listDebates(userId: string): Promise<DebateSummary[]> {
    return request(`/api/users/${userId}/debates`);
  },
  createDebate(input: { user_id: string; topic: string; user_stance: string }): Promise<Debate> {
    return request("/api/debates", {
      method: "POST",
      body: JSON.stringify(input),
    });
  },
  getDebate(debateId: string): Promise<Debate> {
    return request(`/api/debates/${debateId}`);
  },
  postTurn(debateId: string, content: string): Promise<TurnResult> {
    return request(`/api/debates/${debateId}/turns`, {
      method: "POST",
      body: JSON.stringify({ content }),
    });
  },
  analyze(debateId: string): Promise<Analysis> {
    return request(`/api/debates/${debateId}/analysis`, { method: "POST" });
  },
};

export function errorMessage(error: unknown): string {
  if (error instanceof Error && error.message) {
    return error.message;
  }
  return "Something went wrong.";
}
