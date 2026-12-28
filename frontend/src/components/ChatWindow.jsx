
import React, { useState, useEffect } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import {
  Send,
  Sparkles,
  Bot,
  User,
  Menu,
  GraduationCap,
  BookOpen,
  Wallet,
  Award
} from "lucide-react";

// Backend API configuration
const API_BASE_URL =
  import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

function ChatWindow({
  language,
  messages,
  setMessages,
  sidebarOpen,
  setSidebarOpen,
  activeSection
}) {
  const [input, setInput] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  const welcome = {
    English: "Hello! Welcome to GRD Uttarakhand University. I'm your AI Admission Assistant. Ask me about courses, eligibility, fees, scholarships or the admission process.",
    Hindi: "नमस्ते! GRD उत्तराखंड विश्वविद्यालय में आपका स्वागत है। मैं आपका AI Admission Assistant हूँ। आप कोर्स, योग्यता, फीस और एडमिशन के बारे में पूछ सकते हैं।",
    Hinglish: "Hello! GRD Uttarakhand University mein aapka welcome hai. Main aapka AI Admission Assistant hoon. Aap courses, eligibility, fees aur scholarships ke baare mein pooch sakte hain."
  };

  const suggestions = {
    English: [
      "What courses are available?",
      "Tell me about B.Tech admission",
      "What scholarships are available?",
      "How can I apply?"
    ],
    Hindi: [
      "कौन-कौन से कोर्स उपलब्ध हैं?",
      "B.Tech में एडमिशन कैसे मिलेगा?",
      "स्कॉलरशिप की जानकारी दें",
      "आवेदन कैसे करें?"
    ],
    Hinglish: [
      "University mein kaun se courses hain?",
      "B.Tech admission kaise milega?",
      "Scholarship kaise milegi?",
      "Apply kaise kar sakte hain?"
    ]
  };

  const sectionQuestions = {
    English: {
      "Explore Programs":
        "Show me the available courses and programs at GRD Uttarakhand University, including eligibility.",

      "Fee Structure":
        "Explain the available course-wise fee structure. Do not guess missing fees.",

      "Scholarships":
        "Explain the scholarships available at GRD Uttarakhand University, including eligibility and application details.",

      "Admission Guide":
        "Explain the admission process and required documents at GRD Uttarakhand University."
    },

    Hindi: {
      "Explore Programs":
        "GRD University mein available courses aur unki eligibility bataiye.",

      "Fee Structure":
        "GRD University ki available course-wise fees ki jankari dijiye. Fees guess mat kijiye.",

      "Scholarships":
        "GRD University mein available scholarships, eligibility aur application process samjhaiye.",

      "Admission Guide":
        "GRD University ka admission process aur required documents samjhaiye."
    },

    Hinglish: {
      "Explore Programs":
        "GRD University mein available courses aur unki eligibility batao.",

      "Fee Structure":
        "GRD University ki course-wise fee details batao. Agar verified fees available nahi hai toh clearly mention karo.",

      "Scholarships":
        "GRD University mein available scholarships aur unki eligibility batao.",

      "Admission Guide":
        "GRD University mein admission lene ka process aur required documents batao."
    }
  };

  // Send message to backend
  const sendMessage = async (text = input) => {
    const message = text.trim();

    if (!message || isLoading) return;

    setMessages((previous) => [
      ...previous,
      {
        role: "user",
        content: message
      }
    ]);

    setInput("");
    setIsLoading(true);

    try {
      const response = await fetch(
        `${API_BASE_URL}/api/chat`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Accept: "application/json"
          },
          body: JSON.stringify({
            message: message,
            language: language
          })
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Unable to get AI response."
        );
      }

      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          content: data.answer
        }
      ]);

    } catch (error) {
      console.error("Chat API Error:", error);

      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          content:
            "Sorry, something went wrong. Please check your backend connection and try again."
        }
      ]);

    } finally {
      setIsLoading(false);
    }
  };

  // Handle sidebar navigation
  useEffect(() => {
    if (activeSection === "AI Assistant") {
      return;
    }

    const question =
      sectionQuestions[language]?.[activeSection];

    if (question) {
      sendMessage(question);
    }
  }, [activeSection, language]);

  return (
    <main className="chat-main">

      <header className="topbar">

        <button
          className="menu-btn"
          onClick={() => setSidebarOpen(!sidebarOpen)}
        >
          <Menu size={21} />
        </button>

        <div className="topbar-title">
          <span className="online-indicator"></span>

          <div>
            <h3>
              {activeSection === "AI Assistant"
                ? "GRD AI Assistant"
                : activeSection}
            </h3>

            <p>Smart University Admission Support</p>
          </div>
        </div>

        <div className="topbar-badge">
          <Sparkles size={15} />
          <span>AI POWERED</span>
        </div>

      </header>

      <section className="chat-content">

        <div className="chat-scroll">

          <div className="welcome-section">

            <div className="welcome-icon">
              <GraduationCap size={36} />
              <span className="icon-glow"></span>
            </div>

            <p className="welcome-tag">
              YOUR FUTURE STARTS HERE
            </p>

            <h1>
              Explore Your Future
              <br />
              With <span>GRD AI.</span>
            </h1>

            <p className="welcome-description">
              Your intelligent admission companion.
              Get information about university programs,
              eligibility, fees and scholarships.
            </p>

          </div>

          {messages.length === 0 && (
            <div className="suggestion-section">

              <p className="suggestion-heading">
                <Sparkles size={15} />
                QUICK QUESTIONS
              </p>

              <div className="suggestion-grid">

                {suggestions[language].map((question, index) => {
                  const icons = [
                    BookOpen,
                    GraduationCap,
                    Award,
                    Wallet
                  ];

                  const Icon = icons[index];

                  return (
                    <button
                      key={question}
                      className="suggestion-card"
                      onClick={() => sendMessage(question)}
                      disabled={isLoading}
                    >
                      <Icon size={20} />
                      <span>{question}</span>
                    </button>
                  );
                })}

              </div>
            </div>
          )}

          <div className="messages-list">

            {messages.map((message, index) => (
              <div
                key={index}
                className={`message-row ${message.role}`}
              >

                <div className="message-avatar">
                  {message.role === "assistant" ? (
                    <Bot size={19} />
                  ) : (
                    <User size={19} />
                  )}
                </div>

                <div className="message-bubble">

                  <div className="markdown-content">
                    <ReactMarkdown remarkPlugins={[remarkGfm]}>
                      {message.content}
                    </ReactMarkdown>
                  </div>

                </div>

              </div>
            ))}

            {isLoading && (
              <div className="message-row assistant">

                <div className="message-avatar">
                  <Bot size={19} />
                </div>

                <div className="message-bubble">
                  <p>GRD AI is thinking...</p>
                </div>

              </div>
            )}

          </div>

        </div>

      </section>

      <footer className="chat-footer">

        <form
          className="chat-input-wrapper"
          onSubmit={(e) => {
            e.preventDefault();
            sendMessage();
          }}
        >

          <input
            type="text"
            placeholder="Ask anything about GRD University..."
            value={input}
            onChange={(e) => setInput(e.target.value)}
            disabled={isLoading}
          />

          <button
            type="submit"
            disabled={!input.trim() || isLoading}
          >
            <Send size={19} />
          </button>

        </form>

        <p className="disclaimer">
          GRD AI can make mistakes. Verify important admission
          information with the official university department.
        </p>

      </footer>

    </main>
  );
}

export default ChatWindow;
