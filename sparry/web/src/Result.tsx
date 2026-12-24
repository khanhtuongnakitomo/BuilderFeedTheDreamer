import { useEffect, useState } from "react";
import { api, LABEL, type Decisions, type Report } from "./api";

const LEVEL = {
  alone: ["Tự giải thích được", "Em nói rõ mọi ý mà không cần gợi ý."],
  needs_hints: ["Cần gợi ý", "Em nắm được sau khi có gợi ý hoặc lời giảng. Nên ôn lại sau vài ngày."],
  not_yet: ["Chưa nắm", "Còn ít nhất một ý chưa vững."],
  not_enough: ["Chưa đủ bằng chứng", "Chưa hỏi tới, hoặc câu trả lời chưa đủ rõ để kết luận."],
} as const;

export default function Result({ id }: { id: string }) {
  const [data, set] = useState<{ mode: string; status: string; report: Report | null; decisions?: Decisions }>();
  const [error, setError] = useState("");
  useEffect(() => { api<typeof data>(`/sessions/${id}/result`).then(set, (e) => setError(e.message)); }, [id]);
  if (error) return <p className="note bad">{error}</p>;
  if (!data) return <p className="note">Đang tải…</p>;
  if (!data.report) return (
    <div className="intro"><h1>{data.status === "void" ? "Lượt làm đã bị hủy" : data.status === "open" ? "Bài chưa hoàn thành" : "Đang chờ giảng viên"}</h1>
      <p>{data.status === "done" ? "Giảng viên đang xem lại bài. Kết quả sẽ hiện ở đây sau khi công bố." : "Em liên hệ giảng viên nếu cần hỗ trợ."}</p></div>
  );

  if (data.mode === "assessment") {
    const got = data.report.concepts.flatMap((c) => c.ideas.map((i) => data.decisions?.[`${c.id}/${i.id}`]?.points ?? 0)).reduce((a, b) => a + b, 0);
    const max = data.report.concepts.flatMap((c) => c.ideas.map((i) => i.points)).reduce((a, b) => a + b, 0);
    return (
      <div className="result">
        <div className="intro"><h1>Kết quả: {got}/{max} điểm</h1><p>Giảng viên đã quyết định điểm này.</p></div>
        {data.report.concepts.map((c) => (
          <article key={c.id}><h2>{c.name}</h2>
            <ul className="ideas">{c.ideas.map((i) => {
              const d = data.decisions?.[`${c.id}/${i.id}`];
              return <li key={i.id}><div><strong>{i.text}</strong>{d && d.points < i.points && <p>{i.explain}</p>}{d?.reason && <p className="source">Giảng viên: {d.reason}</p>}</div><span>{d?.points ?? 0}/{i.points}</span></li>;
            })}</ul></article>
        ))}
      </div>
    );
  }

  const weak = data.report.concepts.filter((c) => c.level === "not_yet" || c.level === "needs_hints");
  return (
    <div className="result">
      <div className="intro">
        <h1>Bản đồ mức hiểu</h1>
        <p>{weak.length ? `Nên ôn trước: ${weak.map((c) => c.name).join(", ")}.` : "Chưa có phần nào cần ôn gấp."}</p>
      </div>
      {data.report.concepts.map((c) => (
        <article key={c.id} className={`level ${c.level}`}>
          <header><h2>{c.name}</h2><strong className="tag">{LEVEL[c.level][0]}</strong></header>
          <p>{LEVEL[c.level][1]}</p>
          {c.answers.length > 0 && (
            <ul className="ideas">{c.ideas.map((i) => (
              <li key={i.id}>
                <div><strong>{i.text}</strong>
                  {i.quote && <blockquote>“{i.quote}”</blockquote>}
                  {i.final !== "correct" && <p>{i.explain}</p>}</div>
                <span className={`lab ${i.final}`}>{LABEL[i.final ?? "unsure"]}</span>
              </li>
            ))}</ul>
          )}
        </article>
      ))}
      <p className="source">{data.report.concepts[0]?.source}. AI có thể nhầm: nếu một nhãn không đúng, em hỏi lại giảng viên nhé.</p>
      <a className="primary" href="#/">Vấn đáp tiếp</a>
    </div>
  );
}
