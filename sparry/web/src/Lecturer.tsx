import { useCallback, useEffect, useState } from "react";
import { api, LABEL, type Decisions, type Idea, type Report, type Rubric } from "./api";
import { CodeInput, KeyWarning, Topics, useSetup } from "./Setup";

type Row = { id: string; status: string; created: number; concepts: string[]; exits: number | null; rechecked: boolean | null };
const STATUS: Record<string, string> = { open: "Chưa làm xong", done: "Chờ chấm", void: "Đã hủy", released: "Đã công bố" };
const when = (t: number) => new Date(t * 1000).toLocaleString("vi-VN", { dateStyle: "short", timeStyle: "short" });

export function LecturerHome() {
  const { setup, error } = useSetup();
  const [rows, setRows] = useState<Row[]>([]);
  const [rubric, setRubric] = useState<Rubric>();
  const [chosen, setChosen] = useState(["overriding", "polymorphism"]);
  const [points, setPoints] = useState<Record<string, Record<string, number>>>({});
  const [limit, setLimit] = useState(3);
  const [code, setCode] = useState<string>();
  const [link, setLink] = useState("");
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState("");
  const load = useCallback(() => { api<Row[]>("/lecturer/sessions").then(setRows, () => undefined); }, []);
  useEffect(() => { load(); api<Rubric>("/lecturer/rubric").then(setRubric, () => undefined); }, [load]);
  if (!setup || !rubric) return <p className="note">{error || "Đang tải…"}</p>;
  const text = code ?? setup.code;
  const worth = (c: string, i: { id: string; points: number }) => points[c]?.[i.id] ?? i.points;
  const total = chosen.flatMap((c) => rubric[c].ideas.map((i) => worth(c, i))).reduce((a, b) => a + b, 0);

  async function create() {
    setBusy(true); setProblem(""); setLink("");
    try {
      const all = Object.fromEntries(chosen.map((c) => [c, Object.fromEntries(rubric![c].ideas.map((i) => [i.id, worth(c, i)]))]));
      const s = await api<{ id: string }>("/sessions", { mode: "assessment", concepts: chosen, code: text, exit_limit: limit, points: all });
      setLink(`${location.origin}/#/s/${s.id}`); load();
    } catch (e) { setProblem((e as Error).message); }
    setBusy(false);
  }

  return (
    <div className="setup">
      <div className="intro"><h1>Bài kiểm tra vấn đáp</h1><p>AI đề xuất điểm kèm bằng chứng. Giảng viên là người quyết định.</p></div>
      <KeyWarning setup={setup} />
      <section>
        <h2>Bài đã tạo</h2>
        {rows.length === 0 ? <p className="note">Chưa có bài nào. Tạo bài đầu tiên ở bên dưới.</p> : (
          <table><thead><tr><th>Thời gian</th><th>Chủ đề</th><th>Rời màn hình</th><th>Trạng thái</th><th /></tr></thead>
            <tbody>{rows.map((r) => (
              <tr key={r.id}><td>{when(r.created)}</td><td>{r.concepts.join(", ")}</td><td>{r.exits ?? ""}</td><td>{STATUS[r.status]}</td>
                <td>{r.status !== "open" && <a href={`#/gv/${r.id}`}>Xem bài</a>}</td></tr>))}</tbody></table>)}
      </section>
      <div className="columns">
        <section>
          <h2>Tạo bài mới</h2>
          <Topics setup={setup} chosen={chosen} onChange={setChosen} />
        </section>
        <section>
          <div className="row between"><h2>Ý chính và điểm</h2><span>Tổng {total} điểm</span></div>
          {chosen.map((c) => (
            <fieldset key={c}><legend>{setup.concepts.find((x) => x.id === c)?.name}</legend>
              {rubric[c].ideas.map((i) => (
                <label key={i.id} className="point"><span>{i.text}</span>
                  <input type="number" min={0} max={100} step={0.5} value={worth(c, i)} onChange={(e) => setPoints({ ...points, [c]: { ...points[c], [i.id]: Math.max(0, Number(e.target.value)) } })} /></label>))}
            </fieldset>))}
          <label className="point"><span>Số lần được rời màn hình</span><input type="number" min={0} max={20} value={limit} onChange={(e) => setLimit(Math.max(0, Math.round(Number(e.target.value))))} /></label>
          <p className="source">{setup.source}</p>
        </section>
      </div>
      <CodeInput value={text} sample={setup.code} onChange={setCode} />
      <div className="bar">
        <p>{problem ? <span className="bad-text" role="alert">{problem}</span> : link ? <>Đường dẫn cho sinh viên: <a href={link}>{link}</a></> : "Mỗi đường dẫn dùng cho một sinh viên."}</p>
        <button className="primary" disabled={!chosen.length || busy} onClick={create}>{busy ? "Đang tạo…" : "Tạo bài"}</button>
      </div>
    </div>
  );
}

type Detail = { id: string; status: string; created: number; report: Report; decisions: Decisions; timeline: any[] };

export function LecturerDetail({ id }: { id: string }) {
  const [d, set] = useState<Detail>();
  const [error, setError] = useState("");
  const load = useCallback(() => { api<Detail>(`/lecturer/sessions/${id}`).then(set, (e) => setError(e.message)); }, [id]);
  useEffect(() => { load(); }, [load]);
  const waiting = d?.status === "done" && d.report && !d.report.rechecked && !d.report.recheck_failed;
  useEffect(() => { if (!waiting) return; const t = setInterval(load, 2500); return () => clearInterval(t); }, [waiting, load]);
  if (!d) return <p className="note">{error || "Đang tải…"}</p>;
  if (!d.report) return <p className="note">Bài này chưa có nội dung để xem.</p>;
  const ideas = d.report.concepts.flatMap((c) => c.ideas.map((i) => ({ key: `${c.id}/${i.id}`, points: i.points })));
  const decided = ideas.filter((i) => d.decisions[i.key]);
  const total = decided.reduce((a, i) => a + d.decisions[i.key].points, 0);
  const act = (path: string) => api(`/lecturer/sessions/${id}/${path}`, {}).then(() => { setError(""); load(); }, (e) => setError(e.message));

  return (
    <div className="result">
      <div className="intro"><a href="#/gv">Tất cả bài</a><h1>Bài ngày {when(d.created)}</h1>
        <p>{STATUS[d.status]}. Rời màn hình {d.report.exits}/{d.report.limit} lần. Đã quyết định {decided.length}/{ideas.length} ý, {total}/{ideas.reduce((a, i) => a + i.points, 0)} điểm.</p></div>
      {waiting && <p className="note">Mô hình thứ hai đang chấm lại để đối chiếu. Điểm đề xuất có thể thay đổi.</p>}
      {d.report.recheck_failed && <p className="note bad">Không đối chiếu được bằng mô hình thứ hai. Hãy đọc kỹ câu trả lời trước khi chấm.</p>}
      {d.report.concepts.map((c) => (
        <article key={c.id}>
          <h2>{c.name}</h2>
          {c.answers.length === 0 ? <p>Chưa có câu trả lời cho phần này.</p> : (
            <ol className="qa">{c.answers.map((a) => (
              <li key={a.id}><strong>{a.question}</strong><p>{a.text}</p>
                <small>{a.sureness ? `Chắc ${a.sureness}/5` : a.intent === "dont_know" ? "Không trả lời được" : "Không chọn mức chắc chắn"}{a.original !== a.text && `. Bản nghe được ban đầu: “${a.original}”`}</small></li>))}</ol>)}
          <ul className="grade">{c.ideas.map((i) => <Grade key={i.id} session={id} concept={c.id} idea={i} made={d.decisions[`${c.id}/${i.id}`]} open={d.status === "done" && !waiting} onSaved={load} />)}</ul>
        </article>
      ))}
      <details><summary>Toàn bộ diễn biến</summary>
        <ul className="timeline">{d.timeline.map((e, i) => (
          <li key={i}><time>{new Date(e.at * 1000).toLocaleTimeString("vi-VN")}</time>
            {e.kind === "sparry" ? `Sparry: ${e.text}` : e.kind === "answer" ? `Sinh viên: ${e.text}` : e.kind === "screen_exit" ? `Rời màn hình lần ${e.count}` : e.kind === "corrected" ? `Sinh viên sửa chữ: ${e.text}` : e.kind === "request" ? `Sinh viên: ${e.text}` : e.kind === "void" ? "Lượt làm bị hủy" : e.kind === "restored" ? "Giảng viên khôi phục lượt làm" : "Giảng viên công bố kết quả"}</li>))}</ul></details>
      <div className="bar"><p>{error && <span className="bad-text" role="alert">{error}</span>}</p>
        {d.status === "void" && <button onClick={() => act("restore")}>Khôi phục lượt làm</button>}
        {d.status === "done" && <button className="primary" disabled={decided.length < ideas.length} onClick={() => act("release")}>Công bố kết quả</button>}</div>
    </div>
  );
}

function Grade({ session, concept, idea, made, open, onSaved }: { session: string; concept: string; idea: Idea; made?: { points: number; reason: string }; open: boolean; onSaved: () => void }) {
  const [points, setPoints] = useState<string>();
  const [reason, setReason] = useState(made?.reason ?? "");
  const [error, setError] = useState("");
  const value = points ?? String(made?.points ?? idea.suggested ?? "");
  const changed = idea.suggested !== null && value !== "" && Number(value) !== idea.suggested;
  const save = () => api(`/lecturer/sessions/${session}/decisions`, { concept, idea: idea.id, points: Number(value), reason }).then(() => { setError(""); setPoints(undefined); onSaved(); }, (e) => setError(e.message));
  return (
    <li>
      <div>
        <strong>{idea.text}</strong>
        {idea.quote && <blockquote>“{idea.quote}”</blockquote>}
        <p className="labels"><span className={`lab ${idea.final}`}>{LABEL[idea.final ?? "unsure"]}</span>
          {idea.first && idea.first !== idea.final && <small>Lần đầu: {LABEL[idea.first]}</small>}
          {idea.disagree && <small className="bad-text">Mô hình thứ hai cho là “{LABEL[idea.second!]}”, nên không đề xuất điểm.</small>}</p>
      </div>
      <form onSubmit={(e) => { e.preventDefault(); save(); }}>
        <p>{idea.suggested === null ? "Cần giảng viên quyết định" : `AI đề xuất ${idea.suggested}/${idea.points}`}</p>
        {open ? <div className="row">
          <input type="number" aria-label="Điểm" min={0} max={idea.points} step={0.5} value={value} onChange={(e) => setPoints(e.target.value)} />
          {changed && <input aria-label="Lý do đổi điểm" placeholder="Lý do đổi điểm" value={reason} onChange={(e) => setReason(e.target.value)} />}
          <button disabled={value === "" || (changed && !reason.trim())}>{made ? "Cập nhật" : "Chốt điểm"}</button></div>
          : made && <p><strong>{made.points}/{idea.points}</strong> {made.reason}</p>}
        {made && open && points === undefined && <small>Đã chốt {made.points} điểm</small>}
        {error && <small className="bad-text">{error}</small>}
      </form>
    </li>
  );
}
