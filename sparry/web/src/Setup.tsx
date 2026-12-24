import { useEffect, useState } from "react";
import { api, type Setup } from "./api";

export function useSetup() {
  const [setup, set] = useState<Setup>();
  const [error, setError] = useState("");
  useEffect(() => { api<Setup>("/setup").then(set, () => setError("Không kết nối được máy chủ Sparry. Hãy kiểm tra máy chủ đang chạy.")); }, []);
  return { setup, error };
}

export function Topics({ setup, chosen, onChange }: { setup: Setup; chosen: string[]; onChange: (c: string[]) => void }) {
  return (
    <ul className="topics">
      {setup.concepts.map((c) => (
        <li key={c.id}>
          <label>
            <input type="checkbox" checked={chosen.includes(c.id)}
              onChange={(e) => onChange(e.target.checked ? [...chosen, c.id] : chosen.filter((x) => x !== c.id))} />
            <span><strong>{c.name}</strong></span>
          </label>
        </li>
      ))}
    </ul>
  );
}

export function CodeInput({ value, sample, onChange }: { value: string; sample: string; onChange: (v: string) => void }) {
  return (
    <div className="code-input">
      <div className="row between">
        <label htmlFor="code"><h2>Code của em</h2></label>
        {value !== sample && <button className="link" onClick={() => onChange(sample)}>Dùng lại code mẫu</button>}
      </div>
      <textarea id="code" spellCheck={false} value={value} onChange={(e) => onChange(e.target.value)} />
    </div>
  );
}

export function KeyWarning({ setup }: { setup: Setup }) {
  if (setup.mock) return <p className="note">Đang chạy chế độ thử: không có giọng nói thật và AI chấm giả lập.</p>;
  const missing = [!setup.keys.openai && "OPENAI_KEY", !setup.keys.assembly && "ASSEMBLY_KEY"].filter(Boolean);
  return missing.length ? <p className="note bad">Thiếu {missing.join(" và ")} trong file .env.</p> : null;
}

export default function SetupPage() {
  const { setup, error } = useSetup();
  const [chosen, setChosen] = useState(["inheritance", "overriding", "polymorphism"]);
  const [code, setCode] = useState<string>();
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState("");
  if (!setup) return <p className="note">{error || "Đang tải…"}</p>;
  const text = code ?? setup.code;

  async function start() {
    setBusy(true); setProblem("");
    try {
      const s = await api<{ id: string }>("/sessions", { mode: "learning", concepts: chosen, code: text });
      location.hash = `#/s/${s.id}`;
    } catch (e) { setProblem((e as Error).message); setBusy(false); }
  }

  return (
    <div className="setup">
      <div className="intro">
        <h1>Làm xong bài mới là một nửa. Giải thích được mới là hiểu.</h1>
        <p>Sparry hỏi em về chính đoạn code này. Em trả lời bằng giọng nói hoặc gõ, và có thể ngắt lời bất cứ lúc nào.</p>
      </div>
      <KeyWarning setup={setup} />
      <div className="columns">
        <section>
          <h2>Chủ đề Java OOP</h2>
          <Topics setup={setup} chosen={chosen} onChange={setChosen} />
          <p className="source">{setup.source}</p>
        </section>
        <section><CodeInput value={text} sample={setup.code} onChange={setCode} /></section>
      </div>
      <div className="bar">
        <p>{problem ? <span className="bad-text" role="alert">{problem}</span> : chosen.length ? `${chosen.length} chủ đề, khoảng ${chosen.length * 2}–${chosen.length * 3} phút` : "Chọn ít nhất một chủ đề"}</p>
        <button className="primary" disabled={!chosen.length || busy || !text.trim()} onClick={start}>{busy ? "Đang chuẩn bị câu hỏi…" : "Vào vấn đáp"}</button>
      </div>
    </div>
  );
}
