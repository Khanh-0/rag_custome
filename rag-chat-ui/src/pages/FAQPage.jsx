import { useState } from "react";

export default function FAQPage() {
  const [open, setOpen] = useState(null);
  const faqData = [
    { q: "RAG Chatbot này hoạt động như thế nào?", a: "RAG (Retrieval-Augmented Generation) kết hợp tìm kiếm và LLM..." },
    { q: "Dữ liệu được lấy từ nguồn nào?", a: "Trích xuất từ văn bản Luật Giao thông Đường bộ Việt Nam..." },
    { q: "Kiến trúc hệ thống như thế nào?", a: "FastAPI backend, hybrid retrieval, cross-encoder, Gemini/GPT..." },
    { q: "Tại sao nên dùng RAG?", a: "Giảm hallucination, trả lời chính xác từ nguồn." }
  ];

  return (
    <div className="faq-container">
      <div style={{textAlign:'center', marginBottom:20}}>
        <h2 style={{color:'#333'}}>❓ Câu Hỏi Thường Gặp</h2>
        <p style={{color:'#666'}}>Tìm hiểu thêm về RAG Chatbot</p>
      </div>

      {faqData.map((f, i) => (
        <div key={i} className="faq-item">
          <div className="faq-question" onClick={() => setOpen(open === i ? null : i)}>
            <span>{f.q}</span>
            <i className={`fas fa-chevron-${open === i ? "up" : "down"}`}></i>
          </div>
          <div className={`faq-answer ${open !== i ? "hidden" : ""}`}>
            {f.a}
          </div>
        </div>
      ))}
    </div>
  );
}
