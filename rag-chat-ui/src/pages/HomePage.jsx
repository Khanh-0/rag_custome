export default function HomePage() {
  return (
    <div className="home-page">
      <div className="welcome-banner">
        <h1>🤖 Chào mừng đến với RAG Chatbot</h1>
        <p>
          Trợ lý thông minh chuyên về Luật Giao Thông Đường bộ Việt Nam.
          Hỏi tôi bất kỳ câu hỏi nào về quy định giao thông, phạt nguội,
          bằng lái xe và các thủ tục liên quan!
        </p>
      </div>

      <div className="features">
        <div className="feature-card">
          <i className="fas fa-brain"></i>
          <h3>AI Thông Minh</h3>
          <p>Sử dụng RAG để trả lời chính xác từ nguồn luật chính thức.</p>
        </div>
        <div className="feature-card">
          <i className="fas fa-search"></i>
          <h3>Tìm Kiếm Nhanh</h3>
          <p>Hybrid retrieval: BM25 + vector search.</p>
        </div>
        <div className="feature-card">
          <i className="fas fa-shield-alt"></i>
          <h3>Thông Tin Chính Xác</h3>
          <p>Trích xuất từ văn bản luật, giảm hallucination.</p>
        </div>
        <div className="feature-card">
          <i className="fas fa-comments"></i>
          <h3>Giao Diện Thân Thiện</h3>
          <p>Chat trực quan với gợi ý câu hỏi phổ biến.</p>
        </div>
        <div className="feature-card">
          <i className="fas fa-lock"></i>
          <h3>Bảo Mật Dữ Liệu</h3>
          <p>Dữ liệu trao đổi được bảo vệ (tùy cấu hình backend).</p>
        </div>
        <div className="feature-card">
          <i className="fas fa-sync-alt"></i>
          <h3>Cập Nhật Liên Tục</h3>
          <p>Hệ thống được cập nhật văn bản luật mới nhất.</p>
        </div>
      </div>
    </div>
  );
}
