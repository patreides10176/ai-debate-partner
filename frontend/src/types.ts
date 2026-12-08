export type Source = {
  id: string;
  title: string;
  publisher: string;
  locator: string;
  snippet: string;
  is_mock: boolean;
};

export type Message = {
  id: string;
  role: "user" | "assistant";
  content: string;
  citations: Source[];
  turn_index: number;
  created_at: string;
};

export type Fallacy = {
  name: string;
  explanation: string;
  excerpt: string;
};

export type Analysis = {
  id: string;
  session_id: string;
  strongest_points: string[];
  weakest_points: string[];
  fallacies: Fallacy[];
  suggested_improvements: string[];
  style_observations: string[];
  session_summary: string;
  created_at: string;
};

export type Debate = {
  id: string;
  user_id: string;
  topic: string;
  user_stance: string;
  opponent_stance: string;
  status: "active" | "completed";
  summary: string | null;
  created_at: string;
  updated_at: string;
  messages: Message[];
  analysis: Analysis | null;
};

export type DebateSummary = {
  id: string;
  user_id: string;
  topic: string;
  user_stance: string;
  opponent_stance: string;
  status: "active" | "completed";
  summary: string | null;
  created_at: string;
  updated_at: string;
};

export type TurnResult = {
  debate: Debate;
  user_message: Message;
  assistant_message: Message;
};

export type User = {
  id: string;
  display_name: string;
  created_at: string;
};

export type CountedLabel = {
  label: string;
  count: number;
};

export type Profile = {
  user_id: string;
  strengths: CountedLabel[];
  weaknesses: CountedLabel[];
  recurring_fallacies: CountedLabel[];
  style_traits: CountedLabel[];
  session_count: number;
  updated_at: string | null;
};
