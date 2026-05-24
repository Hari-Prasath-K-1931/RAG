"use client";

import { useEffect, useState } from "react";
import ChatMessage from "../components/ChatMessage";
import DocumentIngest from "../components/DocumentIngest";

interface Message {
  role: "user" | "assistant";
  content: string;
}

export default function Home() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [ingestStatus, setIngestStatus] = useState("");

  useEffect(() => {
    fetchHistory();
  }, []);

  async function fetchHistory() {
    try {
      const response = await fetch("http://localhost:8000/api/history");
      if (!response.ok) {
        throw new Error("Could not load chat history.");
      }
      const data = await response.json();
      const loadedMessages: Message[] = data.history.flatMap((item: any) => [
        { role: "user", content: item.question },
        { role: "assistant", content: item.answer },
      ]);
      setMessages(loadedMessages);
    } catch (err) {
      setError("Unable to load previous chats.");
    }
  }

  async function sendQuestion() {
    if (!question.trim()) {
      setError("Please enter a question.");
      return;
    }
    setError("");
    setLoading(true);
    const outgoingMessages = [...messages, { role: "user", content: question }, { role: "assistant", content: "Thinking..." }];
    setMessages(outgoingMessages);

    try {
      const response = await fetch("http://localhost:8000/api/query", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question }),
      });

      if (!response.ok) {
        throw new Error("Query failed.");
      }
      const data = await response.json();
      setMessages((prev) => {
        const updated = [...prev];
        updated[updated.length - 1] = { role: "assistant", content: data.answer };
        return updated;
      });
      setQuestion("");
    } catch (err) {
      setError("Unable to query the assistant. Make sure the backend is running.");
      setMessages((prev) => {
        const updated = [...prev];
        updated[updated.length - 1] = { role: "assistant", content: "I couldn't answer that right now." };
        return updated;
      });
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="page-shell">
      <header className="topbar">
        <div>
          <p className="eyebrow">Local RAG Chatbot</p>
          <h1>Retrieve & answer from your documents locally</h1>
        </div>
      </header>

      <section className="workspace-grid">
        <DocumentIngest
          onStatus={setIngestStatus}
          onError={setError}
          onSuccess={() => {
            setIngestStatus("Ingestion complete. You can now ask questions.");
          }}
        />

        <div className="chat-card">
          <div className="chat-header">
            <div>
              <h2>Chat</h2>
              <p>Ask questions and receive answers from your ingested documents.</p>
            </div>
          </div>

          <div className="message-window">
            {messages.length === 0 && <div className="placeholder">No chat history yet. Ingest documents first and ask a question.</div>}
            {messages.map((message, index) => (
              <ChatMessage key={index} role={message.role} content={message.content} />
            ))}
          </div>

          <div className="status-bar">
            {ingestStatus && <span className="status success">{ingestStatus}</span>}
            {error && <span className="status error">{error}</span>}
          </div>

          <div className="composer">
            <textarea
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              placeholder="Type a question from your documents..."
              rows={3}
              disabled={loading}
            />
            <button onClick={sendQuestion} disabled={loading}>
              {loading ? "Sending..." : "Send"}
            </button>
          </div>
        </div>
      </section>
    </main>
  );
}
