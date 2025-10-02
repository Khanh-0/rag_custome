
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import rehypeSanitize from "rehype-sanitize";



// --- phần đầu: imports & config ---
import { useState, useRef, useEffect } from "react";
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000"; 
// <- sửa thành host/back-end bạn chạy. Bạn cũng có thể dùng Vite proxy.

export default function ChatPage() {
  const [messages, setMessages] = useState([]);       // danh sách message hiển thị
  const [inputValue, setInputValue] = useState("");   // nội dung input hiện tại
  const [isLoading, setIsLoading] = useState(false);  // loading spinner khi chờ server
  const messagesEndRef = useRef(null);
  const currentControllerRef = useRef(null); // để abort request nếu cần

  useEffect(() => {
    // scroll xuống cuối mỗi khi messages thay đổi
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isLoading]);

  // --- phần gợi ý câu hỏi (UI) ---
  const suggestionQuestions = [ /* ... */ ];

  // --- Hàm gửi message: nơi gọi FastAPI ---
  const sendMessage = async (message = inputValue) => {
    if (!message || !message.trim()) return;

    // 1) Thêm message user vào UI ngay
    const userMsg = { id: Date.now(), type: "user", content: message };
    setMessages((p) => [...p, userMsg]);
    setInputValue("");
    setIsLoading(true);

    // 2) Nếu có request cũ, huỷ nó (AbortController)
    if (currentControllerRef.current) {
      try { currentControllerRef.current.abort(); } catch {}
      currentControllerRef.current = null;
    }
    const controller = new AbortController();
    currentControllerRef.current = controller;

    try {
      // ======= <-- đây là chỗ gửi request tới FastAPI -->
      const res = await fetch(`${API_BASE_URL}/ask`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query: message }), // <--- body gửi query tới backend
        signal: controller.signal,
      });
      // ======= end send

      // 3) Kiểm tra status, parse JSON
      if (!res.ok) {
        // cố gắng parse message lỗi để show user
        let errText = `Server trả lỗi ${res.status}`;
        try {
          const errJson = await res.json();
          errText = errJson.detail || JSON.stringify(errJson);
        } catch {
          const txt = await res.text();
          if (txt) errText = txt;
        }
        throw new Error(errText);
      }

      // 4) parse response JSON và lấy answer
      const data = await res.json();
      const botContent = data?.answer ?? "Xin lỗi, không có câu trả lời.";
      // 5) Thêm message bot vào UI
      setMessages((p) => [...p, { id: Date.now() + 1, type: "bot", content: botContent }]);
    } catch (err) {
      // handle abort vs lỗi thực sự
      if (err.name === "AbortError") {
        console.warn("Request bị huỷ");
      } else {
        console.error("Lỗi khi gọi API:", err);
        setMessages((p) => [...p, { id: Date.now() + 2, type: "bot", content: "❌ Lỗi: " + (err.message || "Kết nối") }]);
      }
    } finally {
      setIsLoading(false);
      currentControllerRef.current = null;
    }
  };

  // Phần UI: render messages + input (không thay đổi logic)
  return (
    <div className="chat-container">
      {/* suggestions shown when no messages */}
      {messages.length === 0 && (
        <div className="chat-suggestions">
          {suggestionQuestions.map((s, i) => (
            <div key={i} className="suggestion-card" onClick={() => sendMessage(s.question)}>
              <h4>{s.title}</h4>
              <p>{s.description}</p>
            </div>
          ))}
        </div>
      )}

      {/* messages list */}
      <div className="chat-messages" aria-live="polite">
        {messages.map((m) => (
        <div key={m.id} className={`message ${m.type === "user" ? "user" : "bot"}`}>
        <div className="message-avatar">{m.type === "user" ? "U" : "🤖"}</div>
        <div className="message-content">
            {m.type === "bot" ? (
                <ReactMarkdown
                remarkPlugins={[remarkGfm]}
                rehypePlugins={[rehypeSanitize]}
                components={{
                    p: ({ node, ...props }) => <p className="whitespace-pre-wrap" {...props} />,
                }}
                >
                {m.content}
                </ReactMarkdown>
            ) : (
                <div style={{ whiteSpace: "pre-wrap" }}>{m.content}</div>
            )}</div>
        </div>
        ))}

        {isLoading && (
          <div className="message bot">
            <div className="message-avatar">🤖</div>
            <div className="message-content">
              <div className="loading">Đang suy nghĩ...</div>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* input area */}
      <div className="chat-input-container">
        <input
          className="chat-input"
          placeholder="Nhập câu hỏi về luật giao thông..."
          value={inputValue}
          onChange={(e) => setInputValue(e.target.value)}
          onKeyDown={(e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); sendMessage(); } }}
          disabled={isLoading}
        />
        <button
          className="send-button"
          onClick={() => sendMessage()}
          disabled={isLoading || !inputValue.trim()}
        >
          <i className="fas fa-paper-plane"></i>
        </button>
      </div>
    </div>
  );
}
