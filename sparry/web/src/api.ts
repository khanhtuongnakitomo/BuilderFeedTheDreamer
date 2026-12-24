export type Concept = { id: string; name: string; importance: number; needs: string[] };
export type Setup = { source: string; code: string; exit_limit: number; mock: boolean; keys: { openai: boolean; assembly: boolean }; concepts: Concept[] };
export type Idea = {
  id: string; text: string; explain: string; first: string | null; final: string | null; quote: string | null;
  points: number; suggested: number | null; second: string | null; disagree?: boolean;
};
export type AnswerRow = { id: number; question: string; original: string; text: string; sureness: number | null; intent: string };
export type ConceptReport = {
  id: string; name: string; source: string; question: string | null; level: "alone" | "needs_hints" | "not_yet" | "not_enough";
  hints: number; explained: boolean; ideas: Idea[]; answers: AnswerRow[];
};
export type Report = { concepts: ConceptReport[]; exits: number; limit: number; rechecked: boolean; recheck_failed?: boolean };
export type Decisions = Record<string, { points: number; reason: string }>;
export type Rubric = Record<string, { question: string; ideas: { id: string; text: string; points: number }[] }>;

export async function api<T>(path: string, body?: unknown): Promise<T> {
  const r = await fetch("/api" + path, body === undefined ? undefined : {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  const data = await r.json().catch(() => null);
  if (!r.ok) throw new Error(typeof data?.detail === "string" ? data.detail : "Có lỗi xảy ra. Bạn thử lại nhé.");
  return data as T;
}

export const LABEL: Record<string, string> = {
  correct: "Đúng", too_complicated: "Đúng, còn rườm rà", wrong_words: "Đúng ý, sai từ", partly_right: "Đúng một phần",
  words_only: "Chỉ nêu thuật ngữ", wrong: "Sai", not_mentioned: "Chưa nhắc tới", unsure: "AI không chắc",
};
