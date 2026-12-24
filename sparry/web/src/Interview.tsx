import { useCallback, useEffect, useRef, useState } from "react";
import { Mic, Player } from "./audio";

type Line = { key: string; who: "sparry" | "student"; text: string; answer?: number; sureness?: number | null };
type Ready = { mode: "learning" | "assessment"; phase: string; code: string; concepts: { id: string; name: string }[]; exits: number; limit: number; epoch: number; answers: { id: number; text: string; question: string }[] };

const KEYWORDS = /\b(import|class|extends|implements|interface|private|public|protected|static|void|new|return|this|super|if|else|for|while|int|double|boolean|final|abstract)\b/;

function Code({ code, lines }: { code: string; lines: number[] | null }) {
  const box = useRef<HTMLDivElement>(null);
  useEffect(() => {
    box.current?.querySelector(".hot")?.scrollIntoView({ block: "center", behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
  }, [lines]);
  return (
    <div className="code" ref={box} tabIndex={0} aria-label="Code đang được hỏi">
      {code.split("\n").map((row, i) => (
        <div key={i} className={lines && i + 1 >= lines[0] && i + 1 <= lines[1] ? "hot" : undefined}>
          <span className="n">{i + 1}</span>
          <code>{row.split(/("(?:[^"\\]|\\.)*"|\/\/.*$|@\w+|\b\w+\b)/).map((t, k) =>
            t.startsWith('"') ? <i key={k} className="str">{t}</i> : t.startsWith("//") ? <i key={k} className="com">{t}</i>
              : t.startsWith("@") ? <i key={k} className="ann">{t}</i> : KEYWORDS.test(t) ? <b key={k}>{t}</b> : t)}{row ? "" : " "}</code>
        </div>
      ))}
    </div>
  );
}

export default function Interview({ id }: { id: string }) {
  const ws = useRef<WebSocket | null>(null);
  const mic = useRef<Mic | null>(null);
  const player = useRef<Player | null>(null);
  const running = useRef(false);
  const meter = useRef<HTMLSpanElement>(null);
  const feed = useRef<HTMLDivElement>(null);

  const [ready, setReady] = useState<Ready>();
  const [stage, setStage] = useState<"check" | "live" | "done" | "void" | "gone">("check");
  const [micState, setMicState] = useState<"off" | "on" | "denied">("off");
  const [noFull, setNoFull] = useState(false);
  const [agreed, setAgreed] = useState(false);
  const [lines, setLines] = useState<Line[]>([]);
  const [partial, setPartial] = useState("");
  const [rating, setRating] = useState<number | null>(null);
  const [status, setStatus] = useState<"listening" | "speaking" | "thinking">("listening");
  const [concept, setConcept] = useState<{ id: string; name: string; lines: number[] | null; done: string[] }>();
  const [exits, setExits] = useState(0);
  const [away, setAway] = useState(false);
  const [ears, setEars] = useState("ready");
  const [online, setOnline] = useState(true);
  const [typed, setTyped] = useState("");
  const [editing, setEditing] = useState<{ id: number; text: string } | null>(null);
  const [times, setTimes] = useState<Record<string, number>>({});

  const send = useCallback((msg: object) => {
    if (ws.current?.readyState === WebSocket.OPEN) ws.current.send(JSON.stringify(msg));
  }, []);

  useEffect(() => {
    let closed = false;
    let retry = 0;
    let finished = false;
    const p = new Player(send, (on) => setStatus((s) => (on ? "speaking" : s === "speaking" ? "listening" : s)));
    player.current = p;

    const handle = (m: any) => {
      switch (m.type) {
        case "ready":
          setReady(m); setExits(m.exits); p.epoch = m.epoch;
          if (m.phase !== "idle") {
            running.current = true; setStage("live");
            setLines((l) => l.length ? l : m.answers.flatMap((a: any) => [{ key: `q${a.id}`, who: "sparry", text: a.question }, { key: `a${a.id}`, who: "student", text: a.text, answer: a.id }]));
          }
          break;
        case "say":
          p.begin(m.utt, m.epoch);
          if (m.text) setLines((l) => {
            const key = `u${m.utt}`;
            return l.some((x) => x.key === key) ? l.map((x) => (x.key === key ? { ...x, text: m.text } : x)) : [...l, { key, who: "sparry", text: m.text }];
          });
          break;
        case "said": p.complete(m.utt, "x".repeat(60)); break;
        case "stop": p.stop(m.epoch); break;
        case "partial": setPartial(m.text); break;
        case "answer":
          setPartial("");
          setLines((l) => l.some((x) => x.answer === m.id) ? l.map((x) => (x.answer === m.id ? { ...x, text: m.text } : x)) : [...l, { key: `a${m.id}`, who: "student", text: m.text, answer: m.id }]);
          break;
        case "reopen": setRating(null); setEditing(null); setLines((l) => l.filter((x) => x.answer !== m.id)); break;
        case "ask_sureness": setRating(m.id); break;
        case "sureness": setRating(null); setLines((l) => l.map((x) => (x.answer === m.id ? { ...x, sureness: m.value } : x))); break;
        case "deciding": setRating(null); setEditing(null); setStatus((s) => (s === "listening" ? "thinking" : s)); break;
        case "concept": setConcept(m); break;
        case "exits": setExits(m.count); break;
        case "ears": setEars(m.status); break;
        case "latency": setTimes((t) => ({ ...t, [m.name]: m.ms })); break;
        case "finished": finished = true; running.current = false; setStage("done"); mic.current?.close(); mic.current = null; break;
        case "void": finished = true; running.current = false; setStage("void"); mic.current?.close(); mic.current = null; break;
      }
    };

    const connect = () => {
      const s = new WebSocket(`${location.protocol === "https:" ? "wss" : "ws"}://${location.host}/ws/${id}`);
      s.binaryType = "arraybuffer";
      ws.current = s;
      s.onopen = () => { retry = 0; setOnline(true); };
      s.onmessage = (e) => (typeof e.data === "string" ? handle(JSON.parse(e.data)) : p.push(e.data));
      s.onclose = (e) => {
        if (closed || finished) return;
        if (e.code === 4404 || (e.code === 1006 && retry > 6)) { running.current = false; setStage("gone"); return; }
        setOnline(false);
        setTimeout(connect, Math.min(4000, 400 * 2 ** retry++));
      };
    };
    connect();
    return () => { closed = true; ws.current?.close(); p.close(); mic.current?.close(); mic.current = null; };
  }, [id, send]);

  // Assessment: count every time the student leaves the screen.
  const exam = ready?.mode === "assessment";
  useEffect(() => {
    if (!exam || stage !== "live") return;
    const left = () => { if (running.current) { send({ type: "exit" }); setAway(true); } };
    const full = () => { if (!document.fullscreenElement) left(); };
    const hidden = () => { if (document.hidden) left(); };
    document.addEventListener("fullscreenchange", full);
    document.addEventListener("visibilitychange", hidden);
    addEventListener("blur", left);
    return () => { document.removeEventListener("fullscreenchange", full); document.removeEventListener("visibilitychange", hidden); removeEventListener("blur", left); };
  }, [exam, stage, send]);

  useEffect(() => { if (stage !== "live" && document.fullscreenElement) void document.exitFullscreen(); }, [stage]);
  useEffect(() => { feed.current?.scrollTo({ top: feed.current.scrollHeight }); }, [lines, partial, rating]);

  async function openMic() {
    try {
      await player.current?.resume();
      mic.current = await Mic.open((pcm, rms) => {
        player.current?.hear(rms);
        if (meter.current) meter.current.style.transform = `scaleX(${Math.min(1, rms * 9)})`;
        if (running.current && ws.current?.readyState === WebSocket.OPEN) ws.current.send(pcm);
      });
      setMicState("on");
    } catch { setMicState("denied"); }
  }

  async function begin() {
    await player.current?.resume();
    // The microphone prompt has already been answered, so it cannot count as leaving the screen.
    if (exam) { try { await Promise.race([document.documentElement.requestFullscreen(), new Promise((_, no) => setTimeout(no, 2000))]); setNoFull(false); } catch { setNoFull(true); return; } }
    running.current = true;
    setStage("live");
    send({ type: "start" });
  }

  function submit(e: React.FormEvent) {
    e.preventDefault();
    if (!typed.trim()) return;
    send({ type: "text", text: typed });
    setTyped("");
  }

  if (stage === "gone") return <Panel title="Không mở được phiên này"><p>Phiên đã kết thúc hoặc đường dẫn không đúng.</p><a className="primary" href="#/">Về trang chủ</a></Panel>;
  if (!ready) return <Panel title="Đang kết nối…"><p>Sparry đang mở phiên vấn đáp.</p></Panel>;

  if (stage === "check") return (
    <Panel title={exam ? "Trước khi kiểm tra" : "Sẵn sàng nói chuyện?"}>
      {exam && (
        <>
          <ul className="rules">
            <li>Bài chạy toàn màn hình. Không chuyển tab hay mở ứng dụng khác.</li>
            <li>Được rời màn hình tối đa {ready.limit} lần. Quá số đó, lượt làm bị hủy.</li>
            <li>Sparry không gợi ý và không báo đúng sai. Giảng viên quyết định điểm.</li>
            <li>Lời nói được gửi tới AssemblyAI và OpenAI để nhận dạng và phân tích.</li>
          </ul>
          <label className="agree"><input type="checkbox" checked={agreed} onChange={(e) => setAgreed(e.target.checked)} /> Em đã đọc và đồng ý. Không đồng ý thì bài tính là không đạt.</label>
        </>
      )}
      <div className="mic-check">
        {micState === "on" ? <><p>Micro đang bật. Em nói thử vài chữ.</p><span className="meter"><span ref={meter} /></span></>
          : <><p>{micState === "denied" ? "Trình duyệt chưa cho dùng micro. Em bật lại trong cài đặt trang, hoặc trả lời bằng cách gõ." : "Bật micro để trả lời bằng giọng nói. Nên đeo tai nghe để Sparry không nghe nhầm giọng của chính mình."}</p>
            <button onClick={openMic}>Bật micro</button></>}
      </div>
      {!exam && <p className="source">Lời nói được gửi tới AssemblyAI và OpenAI để nhận dạng và phân tích.</p>}
      {noFull && <p className="note bad" role="alert">Trình duyệt này không mở được toàn màn hình nên chưa thể bắt đầu. Em mở đường dẫn bằng Chrome hoặc Edge trên máy tính nhé. Lượt làm chưa bị tính.</p>}
      <button className="primary" disabled={(exam && !agreed) || !online} onClick={begin}>{micState === "on" ? "Bắt đầu" : "Bắt đầu, trả lời bằng cách gõ"}</button>
    </Panel>
  );

  if (stage === "void") return <Panel title="Lượt làm đã bị hủy"><p>Em đã rời màn hình {exits} lần, quá giới hạn {ready.limit} lần. Giảng viên đã được ghi nhận và có thể khôi phục nếu đây là nhầm lẫn.</p></Panel>;
  if (stage === "done" && exam) return <Panel title="Em đã hoàn thành bài vấn đáp"><p>Giảng viên sẽ xem lại câu trả lời và quyết định điểm. Kết quả hiện ở đây sau khi được công bố.</p><a className="primary" href={`#/r/${id}`}>Xem trạng thái</a></Panel>;

  const total = ready.concepts.length;
  const at = Math.min(total, (concept?.done.length ?? 0) + 1);
  const STATUS = { listening: micState === "on" ? "Đang nghe em" : "Chờ em gõ", speaking: "Sparry đang nói", thinking: "Sparry đang nghĩ" };
  return (
    <div className="room">
      <header className="room-top">
        <strong className="brand">Sparry</strong>
        <span>{concept?.name}{concept && ` (${at}/${Math.max(total, at)})`}</span>
        <span className="grow" />
        {exam && <span className={exits ? "exits used" : "exits"}>Rời màn hình {exits}/{ready.limit}</span>}
        {stage === "done" ? <a className="primary small" href={`#/r/${id}`}>Xem bản đồ mức hiểu</a> : <button className="small" onClick={() => confirm("Kết thúc buổi vấn đáp ngay bây giờ?") && send({ type: "end" })}>Kết thúc</button>}
      </header>
      {!online && <p className="banner" role="alert">Mất kết nối. Đang nối lại, câu trả lời đã lưu vẫn còn.</p>}
      {online && micState === "on" && ears !== "ready" && stage === "live" && <p className="banner" role="alert">{ears === "failed" ? "Không nhận dạng được giọng nói. Em trả lời bằng cách gõ nhé." : "Đang nối lại phần nghe giọng nói. Em có thể gõ trong lúc chờ."}</p>}
      <div className="room-body">
        <Code code={ready.code} lines={concept?.lines ?? null} />
        <section className="talk">
          <div className="feed" ref={feed} aria-live="polite">
            {lines.map((l) => (
              <div key={l.key} className={`line ${l.who}`}>
                {editing && l.answer === editing.id ? (
                  <form onSubmit={(e) => { e.preventDefault(); send({ type: "edit", id: editing.id, text: editing.text }); setLines((x) => x.map((y) => (y.answer === editing.id ? { ...y, text: editing.text } : y))); setEditing(null); }}>
                    <textarea autoFocus aria-label="Sửa câu trả lời" value={editing.text} onChange={(e) => setEditing({ ...editing, text: e.target.value })} />
                    <button className="small">Lưu</button>
                  </form>
                ) : <p>{l.text}</p>}
                {l.answer && l.answer === rating && !editing && <button className="link" onClick={() => setEditing({ id: l.answer!, text: l.text })}>Nghe nhầm? Sửa chữ</button>}
                {l.sureness && <small>Chắc {l.sureness}/5</small>}
              </div>
            ))}
            {partial && <div className="line student now"><p>{partial}</p></div>}
          </div>
          <div className="dock">
            {rating !== null && (
              <div className="sure" role="group" aria-label="Em chắc mấy phần?">
                <span>Em chắc mấy phần?</span>
                {[1, 2, 3, 4, 5].map((n) => <button key={n} onClick={() => send({ type: "sureness", value: n })}>{n}</button>)}
                <small>1 là đoán, 5 là rất chắc</small>
              </div>
            )}
            <div className="state">
              <span className={`dot ${status}`} />
              <span>{stage === "done" ? "Đã xong" : STATUS[status]}</span>
              {micState === "on" && <span className="meter"><span ref={meter} /></span>}
              <span className="grow" />
              <button disabled={!partial} onClick={() => send({ type: "done" })}>Xong</button>
            </div>
            <form className="type" onSubmit={submit}>
              <input value={typed} onChange={(e) => setTyped(e.target.value)} placeholder="Hoặc gõ câu trả lời" aria-label="Gõ câu trả lời" disabled={stage === "done"} />
              <button disabled={!typed.trim() || stage === "done"}>Gửi</button>
            </form>
            {Object.keys(times).length > 0 && (
              <p className="times" title="Đo trực tiếp trong phiên này">
                {times.reply !== undefined && <span>Đáp lại {times.reply} ms</span>}
                {times.next !== undefined && <span>Câu tiếp {times.next} ms</span>}
                {times.duck !== undefined && <span>Nhường lời {times.duck} ms</span>}
              </p>
            )}
          </div>
        </section>
      </div>
      {away && stage === "live" && (
        <div className="overlay" role="alertdialog" aria-label="Đã rời màn hình">
          <div><h2>Em vừa rời màn hình</h2><p>Đã ghi nhận {exits} lần. {exits < ready.limit ? `Còn ${ready.limit - exits} lần.` : "Đây là lần cuối. Rời thêm một lần nữa, lượt làm bị hủy."}</p>
            <button className="primary" autoFocus onClick={() => { document.documentElement.requestFullscreen().then(() => setAway(false), () => undefined); }}>Quay lại bài</button></div>
        </div>
      )}
    </div>
  );
}

function Panel({ title, children }: { title: string; children: React.ReactNode }) {
  return <main className="panel"><strong className="brand">Sparry</strong><h1>{title}</h1>{children}</main>;
}
