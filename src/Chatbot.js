import React, { useEffect, useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';

function Chatbot() {
  const navigate = useNavigate();
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const chatEndRef = useRef(null);

  const userId = localStorage.getItem("user_id");

  // Redirect if not logged in
  useEffect(() => {
    if (!userId) {
      navigate('/');
    } else {
      setMessages([
        {
          from: "bot",
          text: `👋 Welcome to the HR Assistant Chatbot, ${userId}! How can I help you today?`
        }
      ]);
    }
  }, [navigate, userId]);

  // Auto-scroll to bottom
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const sendMessage = async (message) => {
    if (!message.trim()) return;

    setMessages((prev) => [...prev, { from: "user", text: message }]);

    try {
      const res = await fetch("http://localhost:5005/webhooks/rest/webhook", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          sender: userId,
          message: message
        }),
      });

      const data = await res.json();
      const botReplies = data.map((resp) => ({
        from: "bot",
        text: resp.text
      }));

      setMessages((prev) => [...prev, ...botReplies]);
    } catch (error) {
      setMessages((prev) => [...prev, {
        from: "bot",
        text: "❌ Failed to connect to bot."
      }]);
      console.error("Chat error:", error);
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    sendMessage(input);
    setInput('');
  };

  return (
    <div style={styles.page}>
      <header style={styles.header}>
        <div style={styles.headerTitle}>👩‍💼 HR Assistant Chatbot</div>
      </header>

      <main style={styles.chatContainer}>
        <div style={styles.messages}>
          {messages.map((msg, idx) => (
            <div
              key={idx}
              style={{
                ...styles.message,
                alignSelf: msg.from === 'user' ? 'flex-end' : 'flex-start',
                backgroundColor: msg.from === 'user' ? '#0b93f6' : '#e5e5ea',
                color: msg.from === 'user' ? '#fff' : '#000',
              }}
            >
              {msg.text}
            </div>
          ))}
          <div ref={chatEndRef} />
        </div>
      </main>

      <form onSubmit={handleSubmit} style={styles.inputArea}>
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Type your message..."
          style={styles.input}
        />
        <button type="submit" style={styles.sendButton}>➤</button>
      </form>
    </div>
  );
}

const styles = {
  page: {
    height: '100vh',
    width: '100vw',
    display: 'flex',
    flexDirection: 'column',
    backgroundColor: '#f7f8fa',
    fontFamily: 'Segoe UI, sans-serif',
  },
  header: {
    padding: '1rem 2rem',
    backgroundColor: '#fff',
    borderBottom: '1px solid #e0e0e0',
    boxShadow: '0 2px 4px rgba(0,0,0,0.05)',
    zIndex: 10
  },
  headerTitle: {
    fontSize: '1.25rem',
    fontWeight: 600
  },
  chatContainer: {
    flex: 1,
    overflowY: 'auto',
    padding: '2rem',
    display: 'flex',
    flexDirection: 'column',
  },
  messages: {
    display: 'flex',
    flexDirection: 'column',
    gap: '1rem',
    maxWidth: '800px',
    margin: '0 auto',
    width: '100%',
  },
  message: {
    padding: '0.75rem 1rem',
    borderRadius: '20px',
    maxWidth: '80%',
    lineHeight: 1.4,
    fontSize: '1rem',
    whiteSpace: 'pre-wrap',
    wordWrap: 'break-word',
    boxShadow: '0 1px 2px rgba(0,0,0,0.1)',
  },
  inputArea: {
    display: 'flex',
    padding: '1rem 2rem',
    borderTop: '1px solid #ddd',
    backgroundColor: '#fff',
  },
  input: {
    flex: 1,
    padding: '0.75rem 1rem',
    fontSize: '1rem',
    borderRadius: '999px',
    border: '1px solid #ccc',
    outline: 'none',
    marginRight: '1rem',
  },
  sendButton: {
    backgroundColor: '#0b93f6',
    color: '#fff',
    border: 'none',
    borderRadius: '999px',
    padding: '0.75rem 1.25rem',
    fontSize: '1.25rem',
    cursor: 'pointer',
    transition: 'background-color 0.2s ease-in-out',
  }
};

export default Chatbot;
