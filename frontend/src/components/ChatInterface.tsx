import React, { useState, useRef, useEffect } from 'react';
import { ChatInterfaceProps } from '../types';
import { askQuestion } from '../services/api';
import LoadingSpinner from './LoadingSpinner';
import ReactMarkdown from 'react-markdown';
import toast from 'react-hot-toast';

interface Message {
  id: string;
  text: string;
  sender: 'user' | 'ai';
  timestamp: Date;
  sources?: { text: string; similarity: number }[];
}

const ChatInterface: React.FC<ChatInterfaceProps> = ({ resumeId }) => {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      text: "Hello! I'm your AI assistant. You can ask me anything about this candidate's resume. For example:\n\n• What are their top skills?\n• Do they have experience with React?\n• Where did they work before?\n• What's their education background?",
      sender: 'ai',
      timestamp: new Date(),
    },
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [sessionId, setSessionId] = useState<string>();
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim() || loading) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      text: input,
      sender: 'user',
      timestamp: new Date(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInput('');
    setLoading(true);

    try {
      const response = await askQuestion({
        question: input,
        resume_id: resumeId,
        session_id: sessionId,
      });

      setSessionId(response.session_id);

      const aiMessage: Message = {
        id: (Date.now() + 1).toString(),
        text: response.answer,
        sender: 'ai',
        timestamp: new Date(),
        sources: response.sources,
      };

      setMessages((prev) => [...prev, aiMessage]);
    } catch (error: any) {
      console.error('Chat error:', error);
      toast.error(error.response?.data?.detail || 'Failed to get response');
      
      const errorMessage: Message = {
        id: (Date.now() + 1).toString(),
        text: 'Sorry, I encountered an error. Please try again.',
        sender: 'ai',
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setLoading(false);
      inputRef.current?.focus();
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const suggestedQuestions = [
    "What are the candidate's top skills?",
    'How many years of experience do they have?',
    'Do they have any leadership experience?',
    'What is their educational background?',
    'Have they worked with cloud technologies?',
  ];

  return (
    <div className="card chat-container">
      <h3 style={{ fontSize: '1.25rem', fontWeight: 600, marginBottom: '1rem' }}>
        <i className="fas fa-comments" style={{ marginRight: '0.5rem', color: '#2563eb' }}></i>
        Chat with Resume
      </h3>
      
      <div className="chat-messages">
        {messages.map((message) => (
          <div
            key={message.id}
            className={`chat-message ${message.sender}`}
          >
            <div className="message-bubble">
              <ReactMarkdown>{message.text}</ReactMarkdown>
              
              {message.sources && message.sources.length > 0 && (
                <div className="sources-container">
                  <p className="sources-title">Sources:</p>
                  {message.sources.map((source, idx) => (
                    <div key={idx} className="source-item">
                      <p className="source-text">{source.text}</p>
                      <p className="source-relevance">
                        Relevance: {source.similarity}%
                      </p>
                    </div>
                  ))}
                </div>
              )}
              
              <p className="message-time">
                {message.timestamp.toLocaleTimeString()}
              </p>
            </div>
          </div>
        ))}
        
        {loading && (
          <div className="chat-message ai">
            <div className="message-bubble">
              <LoadingSpinner size="sm" />
            </div>
          </div>
        )}
        
        <div ref={messagesEndRef} />
      </div>

      {messages.length === 1 && (
        <div className="suggested-questions">
          <p className="suggested-title">Suggested questions:</p>
          <div className="suggested-buttons">
            {suggestedQuestions.map((q, idx) => (
              <button
                key={idx}
                onClick={() => setInput(q)}
                className="suggested-btn"
              >
                {q}
              </button>
            ))}
          </div>
        </div>
      )}

      <div className="chat-input-container">
        <input
          ref={inputRef}
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={handleKeyPress}
          placeholder="Ask about the candidate..."
          className="chat-input"
          disabled={loading}
        />
        <button
          onClick={handleSend}
          disabled={!input.trim() || loading}
          className="send-btn"
        >
          <i className="fas fa-paper-plane"></i>
        </button>
      </div>
    </div>
  );
};

export default ChatInterface;