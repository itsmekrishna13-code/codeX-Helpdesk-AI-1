export type Lang = "en" | "hi" | "mr";

export interface Source {
  title: string;
  link?: string | null;
  category?: string | null;
  last_updated?: string | null;
  page?: number | null;
}

export type Rating = "up" | "down";

export interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  createdAt: number;
  pending?: boolean;
  error?: string | null; // ApiErrorCode
  sources?: Source[];
  confidence?: number;
  followUps?: string[];
  chatLogId?: string | number | null;
  isFallback?: boolean;
  rating?: Rating;
}

export interface Conversation {
  id: string; // also used as session_id for the backend
  title: string;
  createdAt: number;
  updatedAt: number;
  messages: Message[];
}

export type ChatStatus = "idle" | "loading" | "streaming";
