import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { 
  HiOutlinePaperAirplane, 
  HiOutlineChatBubbleLeftRight
} from 'react-icons/hi2';
import './Chat.css';

const API_URL = import.meta.env.PROD ? '/api' : 'http://localhost:8000/api';

interface Message {
  role: 'user' | 'assistant';
  content: string;
}

interface Session {
  id: string;
  messages: Message[];
}

interface ChatProps {
  currentSession: Session | null;
  onSessionUpdate: (session: Session) => void;
}

const Chat = ({ currentSession, onSessionUpdate }: ChatProps) => {
  const [message, setMessage] = useState('');
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    scrollToBottom();
  }, [currentSession?.messages]);

  useEffect(() => {
    adjustTextareaHeight();
  }, [message]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const adjustTextareaHeight = () => {
    const textarea = textareaRef.current;
    if (textarea) {
      textarea.style.height = 'auto';
      textarea.style.height = Math.min(textarea.scrollHeight, 200) + 'px';
    }
  };

  const handleSendMessage = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!message.trim() || !currentSession || loading) return;

    setLoading(true);
    const userMessage: Message = { role: 'user', content: message };
    
    // Optimistically update UI
    const optimisticSession = { 
      ...currentSession, 
      messages: [...currentSession.messages, userMessage] 
    };
    onSessionUpdate(optimisticSession);
    setMessage('');

    try {
      const response = await axios.post(`${API_URL}/sessions/${currentSession.id}/messages`, userMessage);
      onSessionUpdate(response.data);
    } catch (error) {
      console.error("Error sending message:", error);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage(e);
    }
  };

  return (
    <div className="chat-container">
      <div className="messages-container">
        {!currentSession?.messages.length ? (
          <div className="empty-state">
            <div className="empty-icon">
              <HiOutlineChatBubbleLeftRight />
            </div>
            <h2>How can I help you today?</h2>
            <p>Start a conversation by typing a message below.</p>
          </div>
        ) : (
          <div className="messages">
            {currentSession?.messages.map((msg, index) => (
              <div key={index} className={`message ${msg.role}`}>
                <div className="message-avatar">
                  {msg.role === 'user' ? 'You' : 'AI'}
                </div>
                <div className="message-content markdown-body">
                  <ReactMarkdown remarkPlugins={[remarkGfm]}>{msg.content}</ReactMarkdown>
                </div>
              </div>
            ))}
            {loading && (
              <div className="message assistant">
                <div className="message-avatar">AI</div>
                <div className="message-content">
                  <div className="typing-indicator">
                    <span></span>
                    <span></span>
                    <span></span>
                  </div>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>
        )}
      </div>

      <div className="input-container">
        <form onSubmit={handleSendMessage} className="message-form">
          <div className="input-wrapper">
            <textarea
              ref={textareaRef}
              value={message}
              onChange={(e) => setMessage(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Message..."
              disabled={loading}
              rows={1}
            />
            <button 
              type="submit" 
              disabled={loading || !message.trim()}
              className="send-btn"
              title="Send message"
            >
              <HiOutlinePaperAirplane />
            </button>
          </div>
          <p className="input-hint">Press Enter to send, Shift+Enter for new line</p>
        </form>
      </div>
    </div>
  );
};

export default Chat;
