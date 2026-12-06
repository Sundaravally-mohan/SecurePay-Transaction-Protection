
import { useState } from "react";

export default function AICopilot() {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([
    {
      role: "ai",
      text: "Hi! I'm SecurePay AI Copilot. Ask me about transaction security, fraud risks or investigations."
    }
  ]);
  const [loading, setLoading] = useState(false);

  async function sendMessage(e) {
    e.preventDefault();
    if (!question.trim() || loading) return;

    const currentQuestion = question.trim();
    setQuestion("");
    setMessages(prev => [...prev, { role: "user", text: currentQuestion }]);
    setLoading(true);

    try {
      const response = await fetch("http://127.0.0.1:8000/ai/copilot", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          question: currentQuestion,
          transaction_context: {}
        })
      });

      const data = await response.json();

      setMessages(prev => [
        ...prev,
        {
          role: "ai",
          text: data.answer || "I couldn't generate an answer."
        }
      ]);
    } catch {
      setMessages(prev => [
        ...prev,
        { role: "ai", text: "AI service unavailable. Check the backend." }
      ]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <section style={{
      maxWidth: 650,
      margin: "24px auto",
      padding: 20,
      borderRadius: 18,
      background: "#101b2d",
      color: "white",
      fontFamily: "Arial, sans-serif"
    }}>
      <h2>✨ SecurePay AI Copilot</h2>
      <p style={{ color: "#aab8ca" }}>
        Your intelligent transaction security assistant
      </p>

      <div style={{
        height: 300,
        overflowY: "auto",
        padding: 12,
        background: "#17253a",
        borderRadius: 12
      }}>
        {messages.map((message, index) => (
          <div key={index} style={{
            textAlign: message.role === "user" ? "right" : "left",
            marginBottom: 14
          }}>
            <span style={{
              display: "inline-block",
              padding: 12,
              borderRadius: 12,
              maxWidth: "85%",
              background: message.role === "user" ? "#176b87" : "#293b53"
            }}>
              {message.text}
            </span>
          </div>
        ))}
        {loading && <p>Thinking...</p>}
      </div>

      <form onSubmit={sendMessage} style={{
        display: "flex",
        gap: 8,
        marginTop: 14
      }}>
        <input
          value={question}
          onChange={e => setQuestion(e.target.value)}
          placeholder="Ask SecurePay anything..."
          style={{
            flex: 1,
            minWidth: 0,
            padding: 13,
            borderRadius: 10,
            border: "1px solid #43536b"
          }}
        />
        <button disabled={loading} style={{
          padding: "12px 18px",
          border: 0,
          borderRadius: 10,
          background: "#20b8a5",
          color: "#071b25",
          fontWeight: "bold",
          cursor: "pointer"
        }}>
          Send
        </button>
      </form>
    </section>
  );
}
