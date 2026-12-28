
import React from "react";
import {
  GraduationCap,
  MessageSquare,
  BookOpen,
  Wallet,
  Award,
  FileText,
  Languages,
  PanelLeftClose,
  PanelLeftOpen
} from "lucide-react";

function Sidebar({
  language,
  setLanguage,
  sidebarOpen,
  setSidebarOpen,
  activeSection,
  setActiveSection
}) {
  const menuItems = [
    { name: "AI Assistant", icon: MessageSquare },
    { name: "Explore Programs", icon: BookOpen },
    { name: "Fee Structure", icon: Wallet },
    { name: "Scholarships", icon: Award },
    { name: "Admission Guide", icon: FileText }
  ];

  if (!sidebarOpen) {
    return (
      <button
        className="sidebar-expand"
        onClick={() => setSidebarOpen(true)}
        aria-label="Open sidebar"
      >
        <PanelLeftOpen size={21} />
      </button>
    );
  }

  return (
    <aside className="sidebar">
      <div className="brand">
        <div className="brand-icon">
          <GraduationCap size={27} />
        </div>

        <div>
          <h2>GRD <span>AI</span></h2>
          <p>ADMISSION INTELLIGENCE</p>
        </div>

        <button
          className="collapse-btn"
          onClick={() => setSidebarOpen(false)}
          aria-label="Collapse sidebar"
        >
          <PanelLeftClose size={19} />
        </button>
      </div>

      <div className="sidebar-section">
        <p className="section-label">MAIN MENU</p>

        {menuItems.map((item) => {
          const Icon = item.icon;

          return (
            <button
              key={item.name}
              className={`nav-item ${
                activeSection === item.name ? "active" : ""
              }`}
              onClick={() => setActiveSection(item.name)}
            >
              <Icon size={18} />
              <span>{item.name}</span>
            </button>
          );
        })}
      </div>

      <div className="language-box">
        <div className="language-heading">
          <Languages size={18} />
          <span>Conversation Language</span>
        </div>

        <select
          value={language}
          onChange={(e) => setLanguage(e.target.value)}
        >
          <option>English</option>
          <option>Hindi</option>
          <option>Hinglish</option>
        </select>

        <p>Choose your preferred language.</p>
      </div>

      <div className="sidebar-footer">
        <div className="status-dot"></div>
        <span>AI SYSTEM INTERFACE</span>
        <span className="version">v1.0</span>
      </div>
    </aside>
  );
}

export default Sidebar;
