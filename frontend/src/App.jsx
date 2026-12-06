
import { useEffect, useMemo, useState } from "react";
import "./App.css";

const API = "http://127.0.0.1:8000";

const scenarios = {
  normal: { label: "Normal transaction", amount: 2500, new_device: false, new_beneficiary: false, frequency: 1, sender_id: "USER-001", account_age_days: 365, unique_recipients_24h: 1, unique_senders_24h: 1 },
  verify: { label: "Additional verification", amount: 50000, new_device: true, new_beneficiary: false, frequency: 4, sender_id: "USER-VERIFY", account_age_days: 365, unique_recipients_24h: 1, unique_senders_24h: 1 },
  review: { label: "Security review", amount: 85000, new_device: true, new_beneficiary: true, frequency: 6, sender_id: "USER-HIGH", account_age_days: 10, unique_recipients_24h: 8, unique_senders_24h: 1 },
  critical: { label: "Critical security intervention", amount: 85000, new_device: true, new_beneficiary: true, frequency: 6, sender_id: "USER-001", account_age_days: 10, unique_recipients_24h: 8, unique_senders_24h: 1 }
};

const css = `
.sp-shell{min-height:100vh;background:#f5f7fb;color:#17243a;font-family:Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif;--ink:#17243a;--muted:#748197;--line:#e7ebf2;--card:#fff;--soft:#f7f9fc;--brand:#2459d3;--mint:#eaf8f2}
.sp-shell.dark{background:#0a1220;color:#e9f0fb;color-scheme:dark;--ink:#e9f0fb;--muted:#9aabc2;--line:#263750;--card:#111e31;--soft:#0d192b;--brand:#78a7ff;--mint:#14352f}
.sp-topbar{height:72px;background:var(--card);border-bottom:1px solid var(--line);display:flex;align-items:center;justify-content:space-between;padding:0 max(5%,calc((100% - 1160px)/2));position:sticky;top:0;z-index:10}
.sp-brand{display:flex;align-items:center;gap:11px;font-weight:850;letter-spacing:-.3px;font-size:19px;color:var(--ink)}
.sp-mark{height:37px;width:37px;border-radius:12px;background:linear-gradient(145deg,#2f77ef,#20b89a);display:grid;place-items:center;color:white;font-weight:900;box-shadow:0 5px 14px #3479dc35}
.sp-brand-sub{font-size:10px;color:var(--muted);font-weight:600;letter-spacing:.2px}
.sp-actions{display:flex;align-items:center;gap:10px}
.sp-iconbtn,.sp-theme{border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:11px;padding:9px 12px;cursor:pointer;font-size:12px;font-weight:700}
.sp-theme{border-radius:999px}
.sp-container{max-width:1160px;margin:auto;padding:30px 22px 70px}
.sp-greeting{display:flex;justify-content:space-between;align-items:flex-end;gap:16px;margin-bottom:24px}
.sp-kicker{font-size:11px;font-weight:800;letter-spacing:1.2px;color:var(--muted);text-transform:uppercase}
.sp-heading{font-size:29px;letter-spacing:-.9px;margin:7px 0 5px;color:var(--ink)}
.sp-subtitle{font-size:13px;color:var(--muted);margin:0;line-height:1.6}
.sp-card{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:21px;box-shadow:0 7px 24px #14213a08}
.sp-card h2{font-size:16px;margin:0 0 5px;color:var(--ink)}
.sp-card h3{font-size:13px;color:var(--ink);margin:18px 0 10px}
.sp-muted{font-size:12px;color:var(--muted);line-height:1.55}
.sp-grid{display:grid;grid-template-columns:1.35fr .8fr;gap:18px}
.sp-grid.equal{grid-template-columns:1fr 1fr}
.sp-balance{background:linear-gradient(120deg,#173f8f,#2567d9 65%,#28a995);color:white;border-radius:18px;padding:22px;min-height:145px;display:flex;flex-direction:column;justify-content:space-between}
.sp-balance small{opacity:.8;font-size:11px}
.sp-balance strong{font-size:30px;letter-spacing:-.7px}
.sp-balance span{font-size:11px;opacity:.85}
.sp-mini-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:18px 0}
.sp-mini{padding:15px;border:1px solid var(--line);border-radius:14px;background:var(--card)}
.sp-mini small{display:block;color:var(--muted);font-size:10px}
.sp-mini strong{display:block;margin-top:7px;font-size:14px;color:var(--ink)}
.sp-field{display:grid;gap:6px}
.sp-field label{font-size:11px;color:var(--muted);font-weight:700}
.sp-input,.sp-select{width:100%;box-sizing:border-box;border:1px solid var(--line);border-radius:10px;background:var(--card);color:var(--ink);padding:11px 12px;font-size:13px;outline:none}
.sp-input:focus,.sp-select:focus{border-color:#5d8ce8;box-shadow:0 0 0 3px #5d8ce81a}
.sp-formgrid{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:17px}
.sp-methods{display:grid;grid-template-columns:repeat(3,1fr);gap:9px;margin-top:11px}
.sp-method{border:1px solid var(--line);border-radius:12px;padding:12px 9px;background:var(--card);color:var(--ink);text-align:left;cursor:pointer;min-height:69px}
.sp-method[aria-pressed=true]{border-color:#3978e8;background:#eff5ff;box-shadow:0 0 0 2px #3978e81a}
.sp-shell.dark .sp-method[aria-pressed=true]{background:#172e50}
.sp-method-icon{display:grid;place-items:center;width:30px;height:30px;border-radius:9px;background:#edf3ff;color:#2459d3;font-size:15px;font-weight:800;margin-bottom:8px}
.sp-method:hover{border-color:#3978e8;transform:translateY(-2px)}
.sp-method b{display:block;font-size:12px}
.sp-method small{display:block;color:var(--muted);font-size:10px;margin-top:4px}
.sp-primary{border:0;border-radius:11px;background:var(--brand);color:white;padding:12px 17px;font-size:12px;font-weight:800;cursor:pointer}
.sp-primary:disabled{opacity:.55;cursor:wait}
.sp-secondary{border:1px solid var(--line);border-radius:10px;background:var(--soft);color:var(--ink);padding:9px 12px;font-size:11px;font-weight:700;cursor:pointer}
.sp-row{display:flex;align-items:center;justify-content:space-between;gap:12px}
.sp-pill{display:inline-flex;border-radius:999px;padding:5px 9px;background:#edf1f6;color:#526178;font-size:9px;font-weight:800;letter-spacing:.4px}
.sp-pill.ok{background:#e7f7ef;color:#137a54}
.sp-pill.wait{background:#fff3d9;color:#946200}
.sp-pill.review{background:#fff0e7;color:#a54d18}
.sp-status{border:1px solid var(--line);background:var(--soft);padding:15px;border-radius:13px;margin-top:15px}
.sp-status h3{margin:0 0 6px}
.sp-status p{margin:0;color:var(--muted);font-size:12px;line-height:1.6}
.sp-tablewrap{overflow-x:auto;margin-top:13px}
.sp-table{width:100%;border-collapse:collapse;font-size:12px;white-space:nowrap}
.sp-table th,.sp-table td{padding:13px 10px;border-bottom:1px solid var(--line);text-align:left}
.sp-table th{font-size:9px;letter-spacing:.7px;text-transform:uppercase;color:var(--muted)}
.sp-table td{color:var(--ink)}
.sp-person{display:flex;align-items:center;gap:9px}
.sp-personmark{width:31px;height:31px;border-radius:50%;background:#e8efff;color:#315eb1;display:grid;place-items:center;font-size:10px;font-weight:800}
.sp-shell.dark .sp-personmark{background:#1b3151;color:#c5d9ff}
.sp-profile{position:relative}
.sp-profile-pop{position:absolute;right:0;top:48px;width:260px;background:var(--card);border:1px solid var(--line);border-radius:15px;padding:16px;box-shadow:0 16px 45px #0c19332b;z-index:20}
.sp-profile-pop strong{font-size:13px}
.sp-profile-pop small{display:block;color:var(--muted);font-size:11px;margin-top:5px;overflow-wrap:anywhere}
.sp-notice{padding:12px 14px;border-radius:11px;background:var(--mint);color:#137353;font-size:12px;margin-bottom:14px}
.sp-error{padding:12px 14px;border-radius:11px;background:#fff0f0;color:#a32132;font-size:12px;margin-bottom:14px}
.sp-footer{font-size:10px;color:var(--muted);line-height:1.6;margin-top:24px}
.sp-modalback{position:fixed;inset:0;background:#0b173078;z-index:50;display:grid;place-items:center;padding:18px}
.sp-modal{width:min(440px,100%);background:var(--card);color:var(--ink);border:1px solid var(--line);border-radius:20px;padding:23px;box-shadow:0 24px 70px #07132955}
.sp-modal h2{font-size:18px;margin:0 0 8px}
.sp-modal p{font-size:12px;color:var(--muted);line-height:1.6}
.sp-assist-fab{position:fixed;right:25px;bottom:24px;z-index:30;border:0;border-radius:20px;padding:5px;background:linear-gradient(145deg,#9b8aff,#4d7df5 60%,#39c8bb);box-shadow:0 12px 30px #3156b955;cursor:pointer}
.sp-botface{width:51px;height:51px;border-radius:16px;background:linear-gradient(145deg,#fff,#dcecff);display:grid;place-items:center;font-size:24px;position:relative;font-weight:850;color:#2459d3}
.sp-botface:after{content:"";position:absolute;width:8px;height:8px;border-radius:50%;background:#27c28a;right:3px;bottom:3px;border:2px solid white}
.sp-chat{position:fixed;right:23px;bottom:91px;width:min(355px,calc(100vw - 30px));z-index:31;background:var(--card);color:var(--ink);border:1px solid var(--line);border-radius:19px;box-shadow:0 20px 60px #0b18353a;overflow:hidden}
.sp-chathead{padding:13px 15px;background:linear-gradient(110deg,#eef3ff,#e5fbf7);display:flex;align-items:center;gap:9px;color:#1a2c47}
.sp-shell.dark .sp-chathead{background:linear-gradient(110deg,#1b3151,#153c40);color:#f2f6ff}
.sp-chathead .sp-botface{width:37px;height:37px;font-size:17px;border-radius:12px}
.sp-chatbody{padding:13px;max-height:280px;overflow:auto;display:grid;gap:9px}
.sp-bubble{background:var(--soft);border:1px solid var(--line);border-radius:12px;padding:10px 11px;font-size:11px;line-height:1.55}
.sp-bubble.user{background:#eaf2ff;margin-left:28px}
.sp-shell.dark .sp-bubble.user{background:#1c385d}
.sp-chatform{display:flex;gap:7px;padding:11px;border-top:1px solid var(--line)}
.sp-chatform input{min-width:0;flex:1;border:1px solid var(--line);border-radius:9px;background:var(--card);color:var(--ink);padding:9px;font-size:12px}
.sp-companybar{background:#111e33;color:white;padding:14px max(5%,calc((100% - 1160px)/2));display:flex;justify-content:space-between;align-items:center}
.sp-case{width:100%;display:flex;justify-content:space-between;align-items:center;gap:12px;border:1px solid var(--line);border-radius:12px;padding:13px;background:var(--card);color:var(--ink);text-align:left;cursor:pointer;margin-top:8px}
.sp-case.active{border-color:#5386e8;background:var(--soft)}
@media(max-width:800px){.sp-grid,.sp-grid.equal{grid-template-columns:1fr}.sp-container{padding:22px 14px 60px}.sp-greeting{align-items:flex-start;flex-direction:column}.sp-topbar{padding:0 14px}.sp-mini-grid{grid-template-columns:1fr 1fr}.sp-companybar{padding:12px 14px}}
@media(max-width:480px){.sp-methods{grid-template-columns:1fr 1fr}.sp-formgrid{grid-template-columns:1fr}.sp-heading{font-size:25px}.sp-actions{gap:6px}.sp-theme{padding:8px}.sp-assist-fab{right:14px;bottom:14px}.sp-chat{right:12px;bottom:82px}}
`;

const loginCss = `
.sp-login-page{min-height:100vh;padding:0 7%;display:flex;flex-direction:column;overflow:hidden;background:radial-gradient(ellipse at 12% 45%,rgba(39,103,220,.12),transparent 38%),radial-gradient(ellipse at 85% 15%,rgba(78,117,220,.10),transparent 32%),var(--sp-bg,#f7f9fd)}
.sp-login-nav{width:100%;max-width:1440px;margin:0 auto;padding:28px 0;display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid rgba(125,145,180,.18)}
.sp-login-brand-name{font-size:25px;font-weight:800;letter-spacing:-1.2px;color:var(--sp-text,#15233b)}
.sp-login-brand-name span,.sp-login-copy h1 span{color:#3978ed}
.sp-login-brand-caption{margin-top:4px;font-size:9px;font-weight:700;letter-spacing:2px;color:#8492a9}
.sp-login-nav-actions{display:flex;align-items:center;gap:18px}
.sp-demo-label{padding:8px 12px;border:1px solid rgba(56,116,225,.25);border-radius:6px;color:#3978ed;font-size:10px;font-weight:800;letter-spacing:1.2px}
.sp-login-page .sp-theme{padding:9px 15px;border-radius:7px;border:1px solid rgba(130,150,180,.3);background:transparent;color:var(--sp-text,#15233b);font-size:12px;font-weight:700;cursor:pointer}
.sp-login-hero{width:100%;max-width:1280px;margin:auto;padding:75px 0;display:grid;grid-template-columns:1.1fr .9fr;align-items:center;gap:90px}
.sp-login-copy{max-width:590px}
.sp-login-eyebrow,.sp-login-kicker{color:#3978ed;font-size:10px;font-weight:800;letter-spacing:2px}
.sp-login-copy h1{margin:25px 0 22px;color:var(--sp-text,#15233b);font-size:clamp(48px,6vw,76px);line-height:1.04;letter-spacing:-4px;font-weight:800}
.sp-login-description{max-width:490px;color:var(--sp-muted,#738198);font-size:15px;line-height:1.9}
.sp-login-features{display:grid;gap:23px;margin-top:38px}
.sp-login-feature{display:flex;align-items:center;gap:15px}
.sp-feature-line{width:3px;height:36px;border-radius:5px;background:#3978ed}
.sp-login-feature strong{display:block;color:var(--sp-text,#15233b);font-size:13px}
.sp-login-feature small{display:block;margin-top:4px;color:var(--sp-muted,#8492a9);font-size:11px}
.sp-login-trust-note{margin-top:40px;color:#8492a9;font-size:11px}
.sp-login-panel{padding:38px;border:1px solid rgba(130,150,180,.22);border-radius:20px;background:var(--sp-card,#fff);box-shadow:0 25px 80px rgba(28,51,91,.10)}
.sp-login-panel-top h2{margin:13px 0 9px;color:var(--sp-text,#15233b);font-size:27px;letter-spacing:-.8px}
.sp-login-panel-top p{margin:0 0 20px;color:var(--sp-muted,#8492a9);font-size:12px;line-height:1.7}
.sp-login-disclosure{margin-top:25px;padding:16px;border-radius:9px;background:rgba(55,113,215,.06)}
.sp-disclosure-heading{color:var(--sp-text,#15233b);font-size:10px;font-weight:800;letter-spacing:1px}
.sp-login-disclosure p{margin:7px 0 0;color:var(--sp-muted,#8492a9);font-size:10px;line-height:1.8}
.sp-login-footer{width:100%;max-width:1440px;margin:0 auto;padding:20px 0;display:flex;justify-content:space-between;gap:15px;border-top:1px solid rgba(125,145,180,.18);color:#8492a9;font-size:9px;font-weight:700;letter-spacing:1px}
.sp-shell.dark.sp-login-page{--sp-bg:#0b1220;--sp-card:#121e30;--sp-text:#edf3ff;--sp-muted:#9aaac2;background:radial-gradient(ellipse at 12% 45%,rgba(39,103,220,.16),transparent 38%),radial-gradient(ellipse at 85% 15%,rgba(78,117,220,.12),transparent 32%),#0b1220}
.sp-shell.dark .sp-login-panel{border-color:rgba(140,165,205,.15);box-shadow:0 25px 80px rgba(0,0,0,.25)}
.sp-login-role-switch{display:grid;grid-template-columns:1fr 1fr;gap:6px;padding:5px;border-radius:11px;background:rgba(120,140,170,.10);margin:20px 0}
.sp-login-role-switch button{border:0;padding:11px;border-radius:8px;color:var(--sp-muted,#8492a9);background:transparent;font-size:12px;font-weight:750;cursor:pointer}
.sp-login-role-switch button.active{background:var(--sp-card,#fff);color:#3978ed;box-shadow:0 2px 8px rgba(20,40,80,.09)}
.sp-login-form{display:grid;gap:15px}
.sp-login-field{display:grid;gap:7px;color:var(--sp-text,#15233b);font-size:11px;font-weight:750}
.sp-login-field input{width:100%;min-width:0;box-sizing:border-box;padding:13px 14px;border:1px solid rgba(130,150,180,.30);border-radius:10px;outline:none;background:transparent;color:var(--sp-text,#15233b);font-size:13px}
.sp-login-field input:focus{border-color:#3978ed;box-shadow:0 0 0 3px rgba(57,120,237,.12)}
.sp-password-wrap{display:flex;align-items:center;gap:8px;border:1px solid rgba(130,150,180,.30);border-radius:10px;padding-right:12px}
.sp-password-wrap input{border:0;box-shadow:none!important}
.sp-password-wrap button{border:0;background:transparent;color:#3978ed;font-size:11px;font-weight:750;cursor:pointer}
.sp-login-submit{display:flex;justify-content:space-between;align-items:center;width:100%;margin-top:4px;padding:15px 17px;border:0;border-radius:10px;color:#fff;background:linear-gradient(110deg,#2459d3,#3978ed);font-size:12px;font-weight:800;cursor:pointer;box-shadow:0 8px 20px rgba(57,120,237,.20);transition:transform .2s,box-shadow .2s}
.sp-login-submit:hover{transform:translateY(-2px);box-shadow:0 12px 25px rgba(57,120,237,.28)}
.sp-login-submit:disabled{opacity:.65;cursor:wait}
.sp-demo-fill{width:100%;margin-top:12px;padding:10px;border:1px dashed rgba(57,120,237,.4);border-radius:9px;background:transparent;color:#3978ed;font-size:11px;font-weight:750;cursor:pointer}
.sp-login-error{padding:11px;border-radius:9px;color:#b42336;background:#fff0f1;font-size:11px;line-height:1.5}
.sp-shell.dark .sp-login-error{color:#ffb7c0;background:#45212b}
@media(max-width:900px){.sp-login-hero{grid-template-columns:1fr;gap:45px;max-width:620px;padding:55px 0}.sp-login-copy h1{font-size:58px}}
@media(max-width:560px){.sp-login-page{padding:0 20px}.sp-login-nav{padding:20px 0;gap:12px}.sp-login-brand-name{font-size:21px}.sp-login-brand-caption{font-size:7px;letter-spacing:1px}.sp-login-nav-actions{gap:8px}.sp-demo-label{display:none}.sp-login-copy h1{font-size:47px;letter-spacing:-2.5px}.sp-login-description{font-size:13px}.sp-login-panel{padding:22px}.sp-login-panel-top h2{font-size:23px}.sp-login-footer{flex-direction:column;gap:9px}}
`;

async function api(path, options = {}) {
  const res = await fetch(`${API}${path}`, {
    ...options,
    headers: { "Content-Type": "application/json", ...(options.headers || {}) }
  });
  const raw = await res.text();
  let data;
  try { data = raw ? JSON.parse(raw) : null; } catch { data = raw; }
  if (!res.ok) throw new Error(data?.detail || data?.message || raw || `HTTP ${res.status}`);
  return data;
}

const arr = (v) => Array.isArray(v) ? v : Array.isArray(v?.transactions) ? v.transactions : Array.isArray(v?.items) ? v.items : Array.isArray(v?.data) ? v.data : [];
const idOf = (v) => v?.transaction_id || v?.id || v?.case_id || "";
const money = (v) => new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 0 }).format(Number(v || 0));
const counterparty = (tx, i) => tx?.receiver_name || ["Ananya Iyer", "Rahul Menon", "Meera Krishnan", "Arjun Nair", "Kavya Raman"][i % 5];

function ThemeButton({ theme, toggle }) {
  return <button className="sp-theme" onClick={toggle} type="button">{theme === "dark" ? "Light mode" : "Dark mode"}</button>;
}

function Assistant({ context }) {
  const [open, setOpen] = useState(false);
  const [q, setQ] = useState("");
  const [busy, setBusy] = useState(false);
  const [messages, setMessages] = useState([
    { role: "bot", text: context === "company" ? "Hello! I'm SecurePay Intelligence. Ask me about transaction risks, evidence and investigation." : "Hi! I'm your SecurePay assistant. Ask me about payments, transaction status or account safety." }
  ]);

  async function send(e) {
    e.preventDefault();
    const question = q.trim();
    if (!question || busy) return;
    setMessages(m => [...m, { role: "user", text: question }]);
    setQ("");
    setBusy(true);
    try {
      const data = await api("/ai/copilot", {
        method: "POST",
        body: JSON.stringify({ question, transaction_context: { portal: context } })
      });
      setMessages(m => [...m, { role: "bot", text: data.answer || "AI response unavailable." }]);
    } catch {
      setMessages(m => [...m, { role: "bot", text: "SecurePay AI is temporarily unavailable. Please try again." }]);
    } finally {
      setBusy(false);
    }
  }

  return <>
    <button className="sp-assist-fab" onClick={() => setOpen(!open)} aria-label="Open SecurePay AI">
      <span className="sp-botface">AI</span>
    </button>
    {open && <section className="sp-chat">
      <div className="sp-chathead">
        <span className="sp-botface">AI</span>
        <div><strong style={{ fontSize: 12 }}>SecurePay AI Copilot</strong><div style={{ fontSize: 10, opacity: .7 }}>{busy ? "Thinking..." : "AI assistant - Demo"}</div></div>
        <button className="sp-secondary" style={{ marginLeft: "auto" }} onClick={() => setOpen(false)}>Close</button>
      </div>
      <div className="sp-chatbody">
        {messages.map((m, i) => <div key={i} className={m.role === "user" ? "sp-bubble user" : "sp-bubble"}>{m.text}</div>)}
        {busy && <div className="sp-bubble">Analysing your question...</div>}
      </div>
      <form className="sp-chatform" onSubmit={send}>
        <input value={q} onChange={e => setQ(e.target.value)} placeholder="Ask SecurePay AI..." disabled={busy} />
        <button className="sp-primary" disabled={busy}>Send</button>
      </form>
    </section>}
  </>;
}

function Header({ theme, toggle, profile, setProfile, company = false, onLogout }) {
  return <header className="sp-topbar">
    <div className="sp-brand">
      <div className="sp-mark">{company ? "S" : "N"}</div>
      <div><div>{company ? "SecurePay Console" : "Northstar Finance"}</div><div className="sp-brand-sub">{company ? "Transaction protection intelligence" : "Banking made simple"}</div></div>
    </div>
    <div className="sp-actions">
      <ThemeButton theme={theme} toggle={toggle} />
      <button className="sp-iconbtn" type="button" onClick={onLogout}>Sign out</button>
      <div className="sp-profile">
        <button className="sp-iconbtn" onClick={() => setProfile(!profile)} aria-label="Open profile">{company ? "Analyst" : "Profile"}</button>
        {profile && <div className="sp-profile-pop">
          <strong>{company ? "SecurePay Security Team" : "Sundaravally"}</strong>
          <small>{company ? "Analyst workspace - Demo" : "sundaravally@example.demo"}</small>
          <small>{company ? "Role: Security Analyst" : "Account ending 0001"}</small>
        </div>}
      </div>
    </div>
  </header>;
}

function LoginScreen({ theme, toggle, onEnter }) {
  const [role, setRole] = useState("customer");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const demoAccounts = {
    customer: { email: "customer@securepay.demo", password: "SecurePay@123" },
    company: { email: "analyst@securepay.demo", password: "SecurePay@123" }
  };

  function fillDemo() {
    setEmail(demoAccounts[role].email);
    setPassword(demoAccounts[role].password);
    setError("");
  }

  function handleLogin(event) {
    event.preventDefault();
    setError("");
    if (!email.trim() || !password) {
      setError("Enter your email address and password.");
      return;
    }
    const account = demoAccounts[role];
    if (email.trim().toLowerCase() !== account.email || password !== account.password) {
      setError("The demonstration credentials are incorrect. Try the demo credentials below.");
      return;
    }
    setLoading(true);
    window.setTimeout(() => {
      setLoading(false);
      onEnter(role);
    }, 300);
  }

  return (
    <main className={`sp-shell ${theme === "dark" ? "dark" : ""} sp-login-page`}>
      <nav className="sp-login-nav">
        <div><div className="sp-login-brand-name">SecurePay<span>.</span></div><div className="sp-login-brand-caption">EXPLAINABLE TRANSACTION PROTECTION</div></div>
        <div className="sp-login-nav-actions"><span className="sp-demo-label">DEMO ENVIRONMENT</span><ThemeButton theme={theme} toggle={toggle} /></div>
      </nav>
      <section className="sp-login-hero">
        <div className="sp-login-copy">
          <div className="sp-login-eyebrow">INTELLIGENT FINANCIAL SECURITY</div>
          <h1>Trust every<br /><span>transaction.</span></h1>
          <p className="sp-login-description">SecurePay analyses transaction behaviour, explains suspicious signals and recommends proportionate protection before payment authorisation.</p>
          <div className="sp-login-features">
            <div className="sp-login-feature"><span className="sp-feature-line" /><div><strong>Explainable AI</strong><small>Understand why a transaction is flagged.</small></div></div>
            <div className="sp-login-feature"><span className="sp-feature-line" /><div><strong>Risk-adaptive intelligence</strong><small>Evaluate behavioural and contextual signals.</small></div></div>
            <div className="sp-login-feature"><span className="sp-feature-line" /><div><strong>Preventive protection</strong><small>Allow, verify, hold or block based on risk.</small></div></div>
          </div>
          <div className="sp-login-trust-note">A project prototype for safer digital transactions.</div>
        </div>

        <div className="sp-login-panel">
          <div className="sp-login-panel-top"><div className="sp-login-kicker">WELCOME BACK</div><h2>Sign in to SecurePay</h2><p>Access your financial security workspace.</p></div>
          <div className="sp-login-role-switch" role="tablist" aria-label="Choose workspace">
            <button type="button" role="tab" aria-selected={role === "customer"} className={role === "customer" ? "active" : ""} onClick={() => { setRole("customer"); setError(""); }}>Customer</button>
            <button type="button" role="tab" aria-selected={role === "company"} className={role === "company" ? "active" : ""} onClick={() => { setRole("company"); setError(""); }}>Analyst</button>
          </div>
          <form className="sp-login-form" onSubmit={handleLogin}>
            <label className="sp-login-field"><span>Email address</span><input type="email" value={email} onChange={e => setEmail(e.target.value)} placeholder="Enter your email" autoComplete="username" required /></label>
            <label className="sp-login-field"><span>Password</span><div className="sp-password-wrap"><input type={showPassword ? "text" : "password"} value={password} onChange={e => setPassword(e.target.value)} placeholder="Enter your password" autoComplete="current-password" required /><button type="button" onClick={() => setShowPassword(v => !v)}>{showPassword ? "Hide" : "Show"}</button></div></label>
            {error && <div className="sp-login-error" role="alert">{error}</div>}
            <button className="sp-login-submit" type="submit" disabled={loading}><span>{loading ? "Signing in..." : "Sign in securely"}</span><span aria-hidden="true">&#8594;</span></button>
          </form>
          <button className="sp-demo-fill" type="button" onClick={fillDemo}>Fill demonstration credentials</button>
          <div className="sp-login-disclosure"><div className="sp-disclosure-heading">PROTOTYPE ACCESS</div><p>This is a demonstration login using sample credentials. It is not connected to a bank's authentication system. Do not enter real banking passwords, UPI PINs or card credentials.</p></div>
        </div>
      </section>
      <footer className="sp-login-footer"><span>SECUREPAY</span><span>EXPLAINABLE RISK INTELLIGENCE</span><span>PROJECT DEMONSTRATION</span></footer>
    </main>
  );
}

function App() {
  const [theme, setTheme] = useState(() => localStorage.getItem("securepay-theme") || "light");
  const [profile, setProfile] = useState(false);
  const [portal, setPortal] = useState(() => location.pathname === "/company" ? "company" : location.pathname === "/customer" ? "customer" : "login");

  const toggle = () => setTheme(v => v === "dark" ? "light" : "dark");

  useEffect(() => {
    localStorage.setItem("securepay-theme", theme);
  }, [theme]);

  const enterPortal = (type) => {
    localStorage.setItem("securepay-demo-portal", type);
    setPortal(type);
    window.history.pushState({}, "", type === "company" ? "/company" : "/customer");
  };

  const logout = () => {
    localStorage.removeItem("securepay-demo-portal");
    setProfile(false);
    setPortal("login");
    window.history.pushState({}, "", "/");
  };

  useEffect(() => {
    const handleBack = () => {
      const path = location.pathname;
      setPortal(path === "/company" ? "company" : path === "/customer" ? "customer" : "login");
    };
    window.addEventListener("popstate", handleBack);
    return () => window.removeEventListener("popstate", handleBack);
  }, []);

  return <>
    <style>{css + loginCss}</style>
    {portal === "login" ? <LoginScreen theme={theme} toggle={toggle} onEnter={enterPortal} /> :
      portal === "company" ? <Company theme={theme} toggle={toggle} profile={profile} setProfile={setProfile} onLogout={logout} /> :
      <Customer theme={theme} toggle={toggle} profile={profile} setProfile={setProfile} onLogout={logout} />}
  </>;
}

function Customer({ theme, toggle, profile, setProfile, onLogout }) {
  const [transactions, setTransactions] = useState([]);
  const [balance, setBalance] = useState(() => {
    const saved = localStorage.getItem("securepay-demo-balance-USER-001");
    return saved === null ? 124850 : Math.max(0, Number(saved) || 0);
  });
  const [amount, setAmount] = useState("2500");
  const [recipient, setRecipient] = useState("Ananya Iyer");
  const [method, setMethod] = useState("Google Pay");
  const [scenario, setScenario] = useState("normal");
  const [showDemo, setShowDemo] = useState(false);
  const [latest, setLatest] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [prompt, setPrompt] = useState(null);
  const [promptSeen, setPromptSeen] = useState([]);
  const current = useMemo(() => scenarios[scenario], [scenario]);

  useEffect(() => {
    localStorage.setItem("securepay-demo-balance-USER-001", String(balance));
  }, [balance]);

  async function refresh() {
    const data = await api("/transactions");
    setTransactions(arr(data).filter(x => x.sender_id === "USER-001").slice(0, 20));
  }

  useEffect(() => {
    refresh().catch(e => setError(e.message));
    const timer = setInterval(() => refresh().catch(() => {}), 6000);
    return () => clearInterval(timer);
  }, []);

  useEffect(() => {
    let alive = true;
    const check = async () => {
      try {
        const data = await api("/customer-security-prompts/USER-001");
        const pending = arr(data).find(x => x.status === "PENDING" && !promptSeen.includes(x.id));
        if (alive && pending) setPrompt(pending);
      } catch {}
    };
    check();
    const timer = setInterval(check, 4000);
    return () => { alive = false; clearInterval(timer); };
  }, [promptSeen]);

  async function analyse() {
    const paymentAmount = Number(amount);
    if (!Number.isFinite(paymentAmount) || paymentAmount <= 0) {
      setError("Enter a valid payment amount.");
      return;
    }
    if (paymentAmount > balance) {
      setError("Insufficient available demo balance. Reduce the payment amount.");
      return;
    }

    setLoading(true);
    setError("");
    setNotice("");

    try {
      const p = { ...current, sender_id: "USER-001", amount: paymentAmount, receiver_id: recipient.toUpperCase().replace(/[^A-Z0-9]/g, "_") };
      delete p.label;
      const result = await api("/analyze", { method: "POST", body: JSON.stringify(p) });
      const updated = { ...result, payment_method: method, receiver_name: recipient };
      setLatest(updated);

      const transactionStatus = String([result.transaction_status, result.control_status, result.status, result.action, result.recommended_action].find(v => ["APPROVED","ALLOW","ALLOWED","COMPLETED","SUCCESS","VERIFICATION_REQUIRED","VERIFY","ON_HOLD","HOLD","BLOCKED","REJECTED"].includes(String(v || "").toUpperCase())) || result.transaction_status || result.control_status || result.status || "").toUpperCase();
      const transactionId = idOf(result);

      if (["APPROVED","ALLOW","ALLOWED","COMPLETED","SUCCESS"].includes(transactionStatus) && transactionId) {
        const processed = JSON.parse(localStorage.getItem("securepay-debited-transactions-USER-001") || "[]");
        if (!processed.includes(transactionId)) {
          const nextBalance = Math.max(0, balance - paymentAmount);
          setBalance(nextBalance);
          localStorage.setItem("securepay-demo-balance-USER-001", String(nextBalance));
          localStorage.setItem("securepay-debited-transactions-USER-001", JSON.stringify([...processed, transactionId]));
          setNotice(`${money(paymentAmount)} payment to ${recipient} approved in the demo. Your available demo balance has been updated.`);
        } else {
          setNotice("This transaction was already processed. Your demo balance was not deducted again.");
        }
      } else if (transactionStatus === "VERIFICATION_REQUIRED" || transactionStatus === "VERIFY") {
        setNotice("Additional verification is required. Your available balance has not been reduced.");
      } else if (transactionStatus === "ON_HOLD" || transactionStatus === "HOLD") {
        setNotice("This payment is under security review. Your available balance has not been reduced.");
      } else if (transactionStatus === "BLOCKED" || transactionStatus === "REJECTED") {
        setNotice("This payment could not proceed. Your available balance has not been reduced.");
      } else {
        setNotice("The transaction was analysed. No balance deduction was made because the backend did not return an APPROVED status.");
      }
      await refresh();
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  async function closePrompt() {
    if (!prompt) return;
    try {
      await api(`/customer-security-prompts/${encodeURIComponent(prompt.id)}/acknowledge`, {
        method: "POST",
        body: JSON.stringify({ acknowledged: true })
      });
    } catch {}
    setPromptSeen(s => [...s, prompt.id]);
    setPrompt(null);
  }

  const status = String(latest?.transaction_status || "").toUpperCase();

  return <div className={`sp-shell ${theme === "dark" ? "dark" : ""}`}>
    <Header theme={theme} toggle={toggle} profile={profile} setProfile={setProfile} onLogout={onLogout} />
    <main className="sp-container">
      <div className="sp-greeting">
        <div><div className="sp-kicker">Your everyday account</div><h1 className="sp-heading">Hi, Sundaravally</h1><p className="sp-subtitle">Here's your account at a glance.</p></div>
        <span className="sp-pill ok">Account active</span>
      </div>

      {error && <div className="sp-error">{error}</div>}
      {notice && <div className="sp-notice">{notice}</div>}

      <div className="sp-grid">
        <section>
          <div className="sp-balance">
            <small>Available balance - Demo account</small>
            <strong>{money(balance)}</strong>
            <span>Account ending 0001 | INR</span>
          </div>
          <div className="sp-mini-grid">
            <div className="sp-mini"><small>Account holder</small><strong>Sundaravally</strong></div>
            <div className="sp-mini"><small>Recent payments</small><strong>{transactions.length}</strong></div>
            <div className="sp-mini"><small>Payment profile</small><strong>Personal</strong></div>
          </div>
        </section>

        <section className="sp-card">
          <div className="sp-row"><div><h2>Make a payment</h2><p className="sp-muted">Choose how you would like to pay.</p></div><span className="sp-pill">SECURE CHECKOUT</span></div>
          <div className="sp-formgrid">
            <div className="sp-field"><label>Pay to</label><select className="sp-select" value={recipient} onChange={e => setRecipient(e.target.value)}><option>Ananya Iyer</option><option>Rahul Menon</option><option>Meera Krishnan</option><option>Arjun Nair</option><option>Kavya Raman</option></select></div>
            <div className="sp-field"><label>Amount (INR)</label><input className="sp-input" type="number" min="1" value={amount} onChange={e => setAmount(e.target.value)} /></div>
          </div>
          <div className="sp-field" style={{ marginTop: 15 }}>
            <label>Payment method</label>
            <div className="sp-methods">
              {[["Google Pay","UPI app"],["PhonePe","UPI app"],["BHIM UPI","UPI app"],["UPI ID","Any UPI app"],["Debit / Credit","Cards"],["Netbanking","Bank transfer"]].map(([n,d]) =>
                <button type="button" key={n} className="sp-method" aria-pressed={method === n} onClick={() => setMethod(n)}>
                  <span className="sp-method-icon">{n === "Google Pay" ? "G" : n === "PhonePe" ? "P" : n === "BHIM UPI" ? "B" : n === "UPI ID" ? "@" : n === "Debit / Credit" ? "C" : "N"}</span>
                  <b>{n}</b><small>{d}</small>
                </button>
              )}
            </div>
          </div>
          <div className="sp-row" style={{ marginTop: 17 }}>
            <span className="sp-muted">Selected: <b>{method}</b></span>
            <button className="sp-primary" onClick={analyse} disabled={loading || !Number(amount) || Number(amount) <= 0}>{loading ? "Checking..." : "Continue"}</button>
          </div>
          <p className="sp-muted" style={{ marginTop: 10 }}>Demo only: selecting a method does not open an app or initiate a real payment.</p>
          <button className="sp-secondary" onClick={() => setShowDemo(!showDemo)} style={{ marginTop: 8 }}>{showDemo ? "Hide" : "Show"} sample security scenarios</button>
          {showDemo && <div className="sp-field" style={{ marginTop: 10 }}><label>Demo risk profile (testing only)</label><select className="sp-select" value={scenario} onChange={e => { setScenario(e.target.value); setAmount(String(scenarios[e.target.value].amount)); }}><option value="normal">Normal transaction</option><option value="verify">Additional verification</option><option value="review">Security review</option><option value="critical">Critical security intervention</option></select></div>}
        </section>
      </div>

      {latest && <section className="sp-card" style={{ marginTop: 18 }}>
        <div className="sp-row"><h2>Payment request update</h2><span className={`sp-pill ${status.includes("HOLD") ? "review" : status.includes("VERIFICATION") ? "wait" : "ok"}`}>{status.includes("HOLD") ? "IN REVIEW" : status.includes("VERIFICATION") ? "ACTION REQUIRED" : "CHECK COMPLETE"}</span></div>
        <div className="sp-status">
          <h3>{status.includes("HOLD") ? "Your payment is being reviewed" : status.includes("VERIFICATION") ? "A quick confirmation is needed" : "Your payment passed the initial check"}</h3>
          <p>{status.includes("HOLD") ? "This payment is under security review. Please wait for an update and do not submit it again." : status.includes("VERIFICATION") ? "Follow the secure confirmation request when it is provided. Never share your UPI PIN or OTP with anyone." : "This was a simulated pre-payment check. No money has been transferred."}</p>
        </div>
        <p className="sp-muted" style={{ marginTop: 10 }}>Reference: {idOf(latest)} | {money(latest.amount)} - {latest.payment_method}</p>
      </section>}

      <section className="sp-card" style={{ marginTop: 18 }}>
        <div className="sp-row"><div><h2>Transaction history</h2><p className="sp-muted">Your recent account activity.</p></div><button className="sp-secondary" onClick={() => refresh().catch(e => setError(e.message))}>Refresh</button></div>
        <div className="sp-tablewrap">
          <table className="sp-table">
            <thead><tr><th>Recipient</th><th>Reference</th><th>Date</th><th>Amount</th><th>Status</th></tr></thead>
            <tbody>
              {transactions.length ? transactions.map((tx, i) => <tr key={idOf(tx)}>
                <td><div className="sp-person"><span className="sp-personmark">{counterparty(tx,i).split(" ").map(x => x[0]).join("")}</span><b>{counterparty(tx,i)}</b></div></td>
                <td>{idOf(tx)}</td><td>{String(tx.created_at || tx.timestamp || "").slice(0,10) || "Demo"}</td>
                <td>{money(tx.amount)}</td>
                <td><span className={`sp-pill ${String(tx.control_status || tx.transaction_status || tx.status || "").includes("HOLD") ? "review" : "ok"}`}>{String(tx.control_status || tx.transaction_status || tx.status || tx.action || "Recorded").replaceAll("_"," ")}</span></td>
              </tr>) : <tr><td colSpan="5" className="sp-muted">No transactions yet. Your payments will appear here.</td></tr>}
            </tbody>
          </table>
        </div>
      </section>

      <div className="sp-row" style={{ marginTop: 16, justifyContent: "flex-start", gap: 8 }}><span className="sp-muted">Payments experience by Northstar Finance - Protected by SecurePay intelligence</span></div>
      <Assistant context="customer" />
      <p className="sp-footer">Northstar Finance is a fictional demo fintech identity. SecurePay is demonstrated as its transaction-protection layer; this does not represent a live commercial partnership. Payment method selection and transaction checks are simulated. Counterparty names are synthetic demo labels, not verified customer identities. No UPI PIN, OTP or card credentials are requested.</p>
    </main>

    {prompt && <div className="sp-modalback"><div className="sp-modal">
      <div style={{ fontSize: 24, marginBottom: 8 }}>SECUREPAY</div>
      <span className="sp-pill wait">SECURITY TEAM REQUEST</span>
      <h2 style={{ marginTop: 12 }}>A quick account check is requested</h2>
      <p>{prompt.customer_message || "Our security team needs you to confirm a recent payment request. Please review the details below."}</p>
      <div className="sp-status"><b>{money(prompt.amount)}</b><p>Payment reference: {prompt.transaction_id || "-"}</p></div>
      <p>SecurePay will never ask for your UPI PIN, card PIN or password. You can acknowledge this request and follow the instructions in your payment app.</p>
      <button className="sp-primary" style={{ width: "100%" }} onClick={closePrompt}>I understand</button>
    </div></div>}
  </div>;
}

function Company({ theme, toggle, profile, setProfile, onLogout }) {
  const [cases, setCases] = useState([]);
  const [transactions, setTransactions] = useState([]);
  const [selected, setSelected] = useState(null);
  const [detail, setDetail] = useState(null);
  const [assessment, setAssessment] = useState("GENUINE");
  const [resolution, setResolution] = useState("RELEASE");
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [busy, setBusy] = useState(false);

  async function refresh() {
    const [c,t] = await Promise.all([api("/cases"), api("/transactions")]);
    setCases(arr(c));
    setTransactions(arr(t));
  }

  useEffect(() => {
    refresh().catch(e => setError(e.message));
    const timer = setInterval(() => refresh().catch(() => {}), 6000);
    return () => clearInterval(timer);
  }, []);

  async function openCase(c) {
    setSelected(c);
    try {
      const d = await api(`/transactions/${encodeURIComponent(c.transaction_id || idOf(c))}/investigation`);
      setDetail(d?.investigation || d);
    } catch (e) { setError(e.message); }
  }

  async function feedback() {
    const id = selected?.transaction_id || idOf(selected);
    setBusy(true);
    try {
      await api(`/investigations/${encodeURIComponent(id)}/feedback`, {
        method: "POST",
        body: JSON.stringify({ human_decision: assessment, notes: "Reviewed by human analyst in company console." })
      });
      setNotice("Analyst assessment recorded.");
      await refresh();
    } catch (e) { setError(e.message); }
    finally { setBusy(false); }
  }

  async function resolve() {
    const id = selected?.transaction_id || idOf(selected);
    setBusy(true);
    try {
      await api(`/investigations/${encodeURIComponent(id)}/resolution`, {
        method: "POST",
        body: JSON.stringify({ action: resolution, notes: "Human analyst resolution recorded." })
      });
      setNotice("Case resolution recorded.");
      await refresh();
    } catch (e) { setError(e.message); }
    finally { setBusy(false); }
  }

  async function requestCustomerCheck() {
    const id = selected?.transaction_id || idOf(selected);
    setBusy(true);
    try {
      await api("/customer-security-prompts", {
        method: "POST",
        body: JSON.stringify({ transaction_id: id, customer_message: "Our security team needs you to confirm this payment request. Please review the information in your account." })
      });
      setNotice("Customer security check request sent. It will appear in the customer app.");
    } catch (e) { setError(e.message); }
    finally { setBusy(false); }
  }

  const high = transactions.filter(t => ["HIGH","CRITICAL"].includes(String(t.risk_level || t.risk_category).toUpperCase())).length;
  const open = cases.filter(c => !String(c.case_status || c.status).includes("RESOLVED")).length;

  return <div className={`sp-shell ${theme === "dark" ? "dark" : ""}`}>
    <Header theme={theme} toggle={toggle} profile={profile} setProfile={setProfile} company onLogout={onLogout} />
    <div className="sp-companybar">
      <div><b style={{ fontSize: 13 }}>SecurePay Intelligence Layer</b><div style={{ fontSize: 10, opacity: .7 }}>Integrated fintech security operations - Demo workspace</div></div>
      <span className="sp-pill" style={{ background: "#243954", color: "#cfe0ff" }}>ANALYST VIEW</span>
    </div>
    <main className="sp-container">
      <div className="sp-greeting">
        <div><div className="sp-kicker">Security operations</div><h1 className="sp-heading">Transaction intelligence</h1><p className="sp-subtitle">Review signals, investigate cases and take proportionate human action.</p></div>
        <button className="sp-secondary" onClick={() => refresh().catch(e => setError(e.message))}>Refresh data</button>
      </div>

      {error && <div className="sp-error">{error}</div>}
      {notice && <div className="sp-notice">{notice}</div>}

      <div className="sp-mini-grid">
        <div className="sp-mini"><small>Total transactions</small><strong>{transactions.length}</strong></div>
        <div className="sp-mini"><small>Open security cases</small><strong>{open}</strong></div>
        <div className="sp-mini"><small>High / critical signals</small><strong>{high}</strong></div>
      </div>

      <div className="sp-grid equal">
        <section className="sp-card">
          <h2>Investigation queue</h2>
          <p className="sp-muted">Select a case to inspect its evidence.</p>
          {cases.map(c => <button className={`sp-case ${selected === c ? "active" : ""}`} key={idOf(c)} onClick={() => openCase(c)}>
            <span><b style={{ fontSize: 12 }}>{c.transaction_id || idOf(c)}</b><small className="sp-muted" style={{ display: "block", marginTop: 4 }}>{money(c.amount)} - {c.risk_level || c.priority || "Review"}</small></span>
            <span className="sp-pill review">{c.case_status || c.status || "OPEN"}</span>
          </button>)}
          {!cases.length && <p className="sp-muted">No cases are currently open.</p>}
        </section>

        <section className="sp-card">
          <h2>Human investigation</h2>
          {!selected ? <p className="sp-muted">Choose a case from the queue to review details and take action.</p> : <>
            <div className="sp-status"><b>{selected.transaction_id || idOf(selected)}</b><p>{money(selected.amount)} - {selected.risk_level || selected.priority} - {selected.case_status || selected.status}</p></div>
            <h3>Evidence summary</h3>
            <pre style={{ whiteSpace: "pre-wrap", overflowWrap: "anywhere", maxHeight: 180, overflow: "auto", background: "var(--soft)", border: "1px solid var(--line)", borderRadius: 10, padding: 12, fontSize: 10, color: "var(--ink)" }}>{JSON.stringify(detail || selected, null, 2)}</pre>
            <h3>Analyst assessment</h3>
            <div className="sp-row">
              <select className="sp-select" value={assessment} onChange={e => setAssessment(e.target.value)}><option>GENUINE</option><option>FRAUD NETWORK</option><option>MULE NETWORK</option><option>UNCERTAIN</option></select>
              <button className="sp-secondary" disabled={busy} onClick={feedback}>Record assessment</button>
            </div>
            <h3>Customer communication</h3>
            <p className="sp-muted">Send a customer-facing check only when a human analyst determines it is necessary. Risk scoring alone does not open a customer pop-up.</p>
            <button className="sp-secondary" style={{ width: "100%" }} disabled={busy} onClick={requestCustomerCheck}>Request customer security check</button>
            <h3>Resolution</h3>
            <div className="sp-row">
              <select className="sp-select" value={resolution} onChange={e => setResolution(e.target.value)}><option>RELEASE</option><option>REJECT</option><option>ESCALATE</option></select>
              <button className="sp-primary" disabled={busy} onClick={resolve}>Apply resolution</button>
            </div>
          </>}
        </section>
      </div>

      <section className="sp-card" style={{ marginTop: 18 }}>
        <h2>Transaction monitoring</h2>
        <div className="sp-tablewrap">
          <table className="sp-table">
            <thead><tr><th>Transaction</th><th>Account</th><th>Amount</th><th>Risk score</th><th>Risk level</th><th>Action</th></tr></thead>
            <tbody>{transactions.slice(0,30).map(t => <tr key={idOf(t)}>
              <td>{idOf(t)}</td><td>{t.sender_id || "-"}</td><td>{money(t.amount)}</td><td>{t.risk_score ?? "-"}</td><td>{t.risk_level || t.risk_category || "-"}</td><td>{t.action || t.recommended_action || "-"}</td>
            </tr>)}</tbody>
          </table>
        </div>
      </section>

      <Assistant context="company" />
      <p className="sp-footer">Company console is a prototype analyst workspace. Production deployment requires authenticated roles, server-side customer isolation, protected audit logs and an authorised payment-provider integration. Customer security prompts are human-initiated; the automated risk engine does not directly message customers.</p>
    </main>
  </div>;
}

export default App;
