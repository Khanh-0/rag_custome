import { Link, useLocation } from "react-router-dom";

export default function Sidebar() {
  const location = useLocation();
  const menu = [
    { to: "/", icon: "fas fa-home", label: "Trang Chủ" },
    { to: "/chat", icon: "fas fa-comments", label: "Trò Chuyện" },
    { to: "/faq", icon: "fas fa-question-circle", label: "FAQ" },
    { to: "/feedback", icon: "fas fa-edit", label: "Phản Hồi" },
  ];

  return (
    <aside className={`sidebar`}>
      <div className="logo">
        <h1>🤖 RAG Chatbot</h1>
        <p>Luật Giao Thông VN</p>
      </div>

      <div className="nav-menu">
        {menu.map((m) => (
          <Link
            key={m.to}
            to={m.to}
            className={`nav-item ${location.pathname === m.to ? "active" : ""}`}
          >
            <i className={m.icon}></i>
            <span>{m.label}</span>
          </Link>
        ))}
      </div>
    </aside>
  );
}
