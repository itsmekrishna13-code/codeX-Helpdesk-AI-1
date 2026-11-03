export interface Notice {
  id: string | number;
  title: string;
  title_hi?: string | null; // optional translated titles (if the backend provides them)
  title_mr?: string | null;
  link?: string | null;
  date: string; // ISO
  category: string;
}

export interface AnalyticsData {
  total_questions: number;
  unanswered_rate: number; // 0..1  ("pata nahi" rate)
  feedback_up: number;
  feedback_down: number;
  eval_accuracy?: number | null; // 0..1
  avg_latency_ms?: number | null;
  daily: { date: string; count: number }[];
  by_category: { category: string; count: number }[];
}
