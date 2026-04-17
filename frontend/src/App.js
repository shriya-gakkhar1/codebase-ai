import React, { useEffect, useRef, useState } from "react";
import TreeView from "./TreeView";
import "./App.css";

function App() {
  // 🔹 User query
  const [query, setQuery] = useState("");

  // 🔹 Chat messages
  const [messages, setMessages] = useState([]);

  // 🔹 Repo URL input
  const [repoUrl, setRepoUrl] = useState("");

  // 🔹 Track repo state
  const [isRepoLoaded, setIsRepoLoaded] = useState(false);

  // 🔹 NEW: Loading state (VERY IMPORTANT)
  const [isLoadingRepo, setIsLoadingRepo] = useState(false);

  // 🔹 Asking state
  const [isAsking, setIsAsking] = useState(false);

  // 🔹 Toggle structure view
  const [showStructure, setShowStructure] = useState(false);

  // 🔹 Error state
  const [errorMessage, setErrorMessage] = useState("");

  // 🔹 Auto-scroll chat
  const chatEndRef = useRef(null);

  // =========================================
  // 🔥 LOAD REPO (calls /embed)
  // =========================================
  const handleLoadRepo = async () => {
    if (!repoUrl) {
      setErrorMessage("Please enter a repository URL.");
      return;
    }

    setErrorMessage("");
    setIsLoadingRepo(true); // ⏳ Start loading

    try {
      const res = await fetch(
        `http://127.0.0.1:8000/embed?repo_url=${repoUrl}`,
        { method: "POST" }
      );

      const data = await res.json();

      console.log("Embed response:", data);

      if (!res.ok) {
        throw new Error(data?.detail || "Failed to embed repo");
      }

      // ✅ Mark as loaded if embedding succeeded or reused cached index
      if (typeof data.files_processed === "number") {
        setIsRepoLoaded(true);
      }

    } catch (err) {
      console.error(err);
      setIsRepoLoaded(false);
      setErrorMessage("Failed to load repo. Check the URL or backend logs.");
    }

    setIsLoadingRepo(false); // ⏳ Stop loading
  };

  // =========================================
  // 🔥 ASK QUESTION (calls /ask)
  // =========================================
  const handleAsk = async () => {
    if (!query) return;

    // ❗ Prevent asking before loading repo
    if (!isRepoLoaded) {
      setErrorMessage("Please load a repository before asking questions.");
      return;
    }

    setErrorMessage("");
    setIsAsking(true);

    const newMessages = [...messages, { type: "user", text: query }];
    setMessages(newMessages);

    try {
      const res = await fetch(
        `http://127.0.0.1:8000/ask?query=${query}`,
        { method: "POST" }
      );

      const data = await res.json();

      if (!res.ok) {
        throw new Error(data?.detail || "Failed to get answer");
      }

      setMessages([
        ...newMessages,
        { type: "bot", text: data.answer },
      ]);
    } catch (err) {
      console.error(err);
      setMessages([
        ...newMessages,
        { type: "bot", text: "❌ Error connecting to backend" },
      ]);
    }

    setQuery("");
    setIsAsking(false);
  };

  useEffect(() => {
    if (chatEndRef.current) {
      chatEndRef.current.scrollIntoView({ behavior: "smooth" });
    }
  }, [messages]);

  // =========================================
  // UI
  // =========================================
  return (
    <div className="app-shell">
      <header className="app-header">
        <div>
          <p className="app-kicker">Codebase Intelligence</p>
          <h1 className="app-title">Codebase AI Assistant</h1>
          <p className="app-subtitle">
            Load a repo, ask questions, and explore file relationships.
          </p>
        </div>
        <button
          className={`toggle-btn ${showStructure ? "active" : ""}`}
          onClick={() => setShowStructure((prev) => !prev)}
          disabled={!isRepoLoaded || isLoadingRepo}
        >
          {showStructure ? "Hide Structure" : "Show Structure"}
        </button>
      </header>

      {/* ========================================= */}
      {/* 🔹 REPO INPUT */}
      {/* ========================================= */}
      <section className="panel repo-panel">
        <div className="repo-row">
          <input
            value={repoUrl}
            onChange={(e) => setRepoUrl(e.target.value)}
            placeholder="Enter GitHub repo URL..."
            className="repo-input"
          />
          <button
            onClick={handleLoadRepo}
            disabled={isLoadingRepo}
            className="primary-btn"
          >
            {isLoadingRepo ? "Embedding..." : "Load Repo"}
          </button>
        </div>

        <div className="repo-status">
          {isLoadingRepo && <span className="status warn">Embedding repo...</span>}
          {isRepoLoaded && !isLoadingRepo && (
            <span className="status ok">Repo ready</span>
          )}
        </div>

        {errorMessage && (
          <div className="status error">{errorMessage}</div>
        )}
      </section>

      {/* ========================================= */}
      {/* 🔹 QUERY INPUT */}
      {/* ========================================= */}
      <section className="panel chat-panel">
        <div className="chat-input-row">
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Ask about your code..."
            className="chat-input"
            disabled={!isRepoLoaded || isLoadingRepo}
          />
          <button
            onClick={handleAsk}
            disabled={!isRepoLoaded || isLoadingRepo || isAsking}
            className="secondary-btn"
          >
            {isAsking ? "Thinking..." : "Ask"}
          </button>
        </div>

      {/* ========================================= */}
      {/* 🔹 CHAT DISPLAY */}
      {/* ========================================= */}
        <div className="chat-history">
          {messages.length === 0 && (
            <div className="chat-empty">
              Ask a question to start a conversation.
            </div>
          )}
          {messages.map((msg, index) => (
            <div
              key={index}
              className={`chat-row ${msg.type === "user" ? "right" : "left"}`}
            >
              <div className={`chat-bubble ${msg.type}`}>
                <span className="chat-label">
                  {msg.type === "user" ? "You" : "AI"}
                </span>
                {msg.type === "bot" ? (
                  <pre className="chat-pre">{msg.text}</pre>
                ) : (
                  <p className="chat-text">{msg.text}</p>
                )}
              </div>
            </div>
          ))}
          <div ref={chatEndRef} />
        </div>
      </section>

      {showStructure && (
        <section className="panel structure-panel">
          <TreeView repoUrl={repoUrl} isRepoLoaded={isRepoLoaded} />
        </section>
      )}
    </div>
  );
}

export default App;