// src/App.js
import React, { useEffect, useRef, useState } from "react";
import "./App.css";

const API = process.env.REACT_APP_API_URL || "http://localhost:5000";

const FIELDS = [
  { label: "Describe the environment:", name: "scene", placeholder: "e.g., desert bunker", required: true },
  { label: "Mood or emotion:", name: "mood", placeholder: "e.g., tense, silent" },
  { label: "Time of day:", name: "timeOfDay", placeholder: "e.g., dawn, dusk" },
  { label: "Art style:", name: "style", placeholder: "e.g., infrared, blueprint" },
  { label: "Specific items:", name: "details", placeholder: "e.g., drone, radio tower" },
];

async function postJSON(path, body) {
  const res = await fetch(API + path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error || "Server error: " + res.status);
  return data;
}

function ImageGenerator() {
  const [answers, setAnswers] = useState({ scene: "", mood: "", timeOfDay: "", style: "", details: "" });
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setAnswers((prev) => ({ ...prev, [name]: value }));
  };

  // Build prompt string from the survey answers
  const buildPrompt = () => {
    const { scene, mood, timeOfDay, style, details } = answers;
    const parts = [];
    if (scene.trim()) parts.push(scene.trim());
    if (mood.trim()) parts.push(`with a ${mood.trim()} mood`);
    if (timeOfDay.trim()) parts.push(`during ${timeOfDay.trim()}`);
    if (style.trim()) parts.push(`in a ${style.trim()} style`);
    if (details.trim()) parts.push(`featuring ${details.trim()}`);
    return parts.length ? parts.join(", ") + "." : "";
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    const prompt = buildPrompt();
    if (!prompt) {
      setError("Prompt cannot be empty.");
      return;
    }
    setError(null);
    setResult(null);
    setLoading(true);
    try {
      const data = await postJSON("/generate-image", { prompt });
      setResult({ ...data, url: API + data.image_url, prompt });
    } catch (err) {
      setError(err.message || "Unexpected error occurred");
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      <form onSubmit={handleSubmit} className="form">
        {FIELDS.map(({ label, name, placeholder, required }) => (
          <label key={name} className="label">
            {label}
            <input
              type="text"
              name={name}
              value={answers[name]}
              onChange={handleChange}
              placeholder={placeholder}
              className="input"
              required={required}
            />
          </label>
        ))}
        <button type="submit" className="button" disabled={loading}>
          {loading ? "Processing..." : "Generate Intelligence Image"}
        </button>
      </form>

      {error && <p className="error">Error: {error}</p>}

      {result && (
        <div className="image-container">
          <img src={result.url} alt={result.prompt} className="image" />
          <p className="meta">
            {result.engine} · {result.latency_ms} ms
          </p>
        </div>
      )}
    </>
  );
}

function Chat() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const endRef = useRef(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  const send = async (e) => {
    e.preventDefault();
    const text = input.trim();
    if (!text || loading) return;
    const next = [...messages, { role: "user", content: text }];
    setMessages(next);
    setInput("");
    setError(null);
    setLoading(true);
    try {
      const data = await postJSON("/chat", { messages: next });
      setMessages([...next, { role: "assistant", content: data.reply, meta: `${data.model} · ${data.latency_ms} ms` }]);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="chat">
      <div className="chat-log">
        {messages.length === 0 && (
          <p className="hint">Offline chat with your local Ollama model. Nothing leaves this machine.</p>
        )}
        {messages.map((m, i) => (
          <div key={i} className={`bubble ${m.role}`}>
            <span className="who">{m.role === "user" ? "you" : "ghost"}</span>
            <p>{m.content}</p>
            {m.meta && <span className="meta">{m.meta}</span>}
          </div>
        ))}
        {loading && <div className="bubble assistant typing">ghost is thinking...</div>}
        <div ref={endRef} />
      </div>
      {error && <p className="error">Error: {error}</p>}
      <form onSubmit={send} className="chat-form">
        <input
          className="input"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask the ghost..."
        />
        <button className="button small" disabled={loading || !input.trim()}>
          Send
        </button>
        {messages.length > 0 && (
          <button type="button" className="button small ghost" onClick={() => setMessages([])}>
            Clear
          </button>
        )}
      </form>
    </div>
  );
}

function AuditLog() {
  const [entries, setEntries] = useState([]);
  const [error, setError] = useState(null);

  const load = async () => {
    try {
      const res = await fetch(API + "/audit-log?limit=100");
      const data = await res.json();
      setEntries(data.entries || []);
      setError(null);
    } catch (err) {
      setError("Could not reach the backend. Is app.py running?");
    }
  };

  useEffect(() => {
    load();
  }, []);

  return (
    <div className="audit">
      <div className="audit-head">
        <span>{entries.length} most recent events</span>
        <button className="button small ghost" onClick={load}>
          Refresh
        </button>
      </div>
      {error && <p className="error">{error}</p>}
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Time (UTC)</th>
              <th>API</th>
              <th>Engine</th>
              <th>Prompt</th>
              <th>ms</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {entries.map((e, i) => (
              <tr key={i}>
                <td>{e.timestamp.replace("T", " ").replace("+00:00", "")}</td>
                <td>{e.api}</td>
                <td>{e.engine}</td>
                <td title={e.result}>{e.prompt}</td>
                <td>{e.latency_ms}</td>
                <td className={e.status === "ok" ? "ok" : "bad"}>{e.status}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

const TABS = [
  { id: "image", label: "Scene Generator", Component: ImageGenerator },
  { id: "chat", label: "Offline Chat", Component: Chat },
  { id: "audit", label: "Audit Log", Component: AuditLog },
];

export default function App() {
  const [tab, setTab] = useState("image");
  const Active = TABS.find((t) => t.id === tab).Component;

  return (
    <div className="container">
      <h1 className="title">GhostMachine Lab</h1>
      <p className="subtitle">Air-gapped AI workstation</p>
      <nav className="tabs">
        {TABS.map((t) => (
          <button key={t.id} className={`tab ${tab === t.id ? "active" : ""}`} onClick={() => setTab(t.id)}>
            {t.label}
          </button>
        ))}
      </nav>
      <Active />
    </div>
  );
}
