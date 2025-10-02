import { useState } from "react";

export default function FeedbackPage() {
  const [form, setForm] = useState({ name:'', email:'', type:'feedback', message:'' });
  const [submitted, setSubmitted] = useState(false);

  const handleChange = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  const handleSubmit = (e) => {
    e.preventDefault();
    console.log("Feedback:", form);
    setSubmitted(true);
    setTimeout(()=> { setSubmitted(false); setForm({ name:'', email:'', type:'feedback', message:'' }) }, 2500);
  };

  if (submitted) return (
    <div style={{textAlign:'center', padding:40}}>
      <div style={{background:'linear-gradient(45deg,#667eea,#764ba2)', color:'white', padding:30, borderRadius:12}}>
        <i className="fas fa-check-circle" style={{fontSize:48, marginBottom:12}}></i>
        <h2>Cảm ơn bạn!</h2>
        <p>Phản hồi của bạn đã được gửi.</p>
      </div>
    </div>
  );

  return (
    <div>
      <div style={{textAlign:'center', marginBottom:20}}>
        <h2 style={{color:'#333'}}>📝 Phản Hồi & Góp Ý</h2>
        <p style={{color:'#666'}}>Chia sẻ ý kiến để cải thiện chatbot</p>
      </div>

      <form className="feedback-form" onSubmit={handleSubmit}>
        <div className="form-group">
          <label>Họ và tên:</label>
          <input name="name" value={form.name} onChange={handleChange} required />
        </div>
        <div className="form-group">
          <label>Email:</label>
          <input name="email" type="email" value={form.email} onChange={handleChange} required />
        </div>
        <div className="form-group">
          <label>Loại phản hồi:</label>
          <select name="type" value={form.type} onChange={handleChange}>
            <option value="feedback">Góp ý cải thiện</option>
            <option value="bug">Báo lỗi</option>
            <option value="feature">Đề xuất tính năng</option>
            <option value="general">Khác</option>
          </select>
        </div>
        <div className="form-group">
          <label>Nội dung:</label>
          <textarea name="message" value={form.message} onChange={handleChange} required />
        </div>
        <button type="submit" className="submit-button">
          <i className="fas fa-paper-plane" style={{marginRight:8}}></i> Gửi Phản Hồi
        </button>
      </form>
    </div>
  );
}
