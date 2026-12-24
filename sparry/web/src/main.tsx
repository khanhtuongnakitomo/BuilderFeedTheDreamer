import "@fontsource/be-vietnam-pro/400.css";
import "@fontsource/be-vietnam-pro/500.css";
import "@fontsource/be-vietnam-pro/600.css";
import "@fontsource/be-vietnam-pro/700.css";
import "@fontsource-variable/jetbrains-mono";
import { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import Interview from "./Interview";
import { LecturerDetail, LecturerHome } from "./Lecturer";
import Result from "./Result";
import SetupPage from "./Setup";
import "./styles.css";

function App() {
  const [hash, setHash] = useState(location.hash);
  useEffect(() => {
    const on = () => { setHash(location.hash); scrollTo(0, 0); };
    addEventListener("hashchange", on);
    return () => removeEventListener("hashchange", on);
  }, []);
  const [, page, id] = hash.split("/");
  if (page === "s" && id) return <Interview key={id} id={id} />;
  return (
    <>
      <header className="top">
        <a className="brand" href="#/">Sparry</a>
        <nav>
          <a href="#/" aria-current={!page || page === "r" ? "page" : undefined}>Học tập</a>
          <a href="#/gv" aria-current={page === "gv" ? "page" : undefined}>Giảng viên</a>
        </nav>
      </header>
      <main>
        {page === "r" && id ? <Result id={id} /> : page === "gv" ? (id ? <LecturerDetail id={id} /> : <LecturerHome />) : <SetupPage />}
      </main>
    </>
  );
}

createRoot(document.getElementById("root")!).render(<App />);
