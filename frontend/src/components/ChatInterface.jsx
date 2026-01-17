import { useState, useEffect, useRef } from 'react';
import ReactMarkdown from 'react-markdown';
import {
    Send,
    FileText,
    Loader2,
    MessageSquare,
    AlertCircle
} from 'lucide-react';
import { chatApi } from '../api/client';

function ChatInterface({ sessionId, onSessionCreated, llmStatus }) {
    const [messages, setMessages] = useState([]);
    const [input, setInput] = useState('');
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState(null);
    const chatContainerRef = useRef(null);
    const inputRef = useRef(null);

    // Load session messages when sessionId changes
    useEffect(() => {
        if (sessionId) {
            loadSession(sessionId);
        } else {
            setMessages([]);
        }
    }, [sessionId]);

    // Auto-scroll to bottom on new messages
    useEffect(() => {
        if (chatContainerRef.current) {
            chatContainerRef.current.scrollTop = chatContainerRef.current.scrollHeight;
        }
    }, [messages]);

    const loadSession = async (id) => {
        try {
            const session = await chatApi.getSession(id);
            setMessages(session.messages || []);
        } catch (err) {
            console.error('Failed to load session:', err);
        }
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        if (!input.trim() || isLoading) return;

        const userMessage = input.trim();
        setInput('');
        setError(null);

        // Add user message immediately
        const tempUserMsg = {
            id: Date.now(),
            role: 'user',
            content: userMessage,
            created_at: new Date().toISOString()
        };
        setMessages(prev => [...prev, tempUserMsg]);

        setIsLoading(true);

        try {
            const response = await chatApi.send(userMessage, sessionId);

            // If this was a new session, notify parent
            if (!sessionId && response.session_id) {
                onSessionCreated(response.session_id);
            }

            // Add assistant message
            const assistantMsg = {
                id: Date.now() + 1,
                role: 'assistant',
                content: response.answer,
                sources: response.sources,
                created_at: new Date().toISOString()
            };
            setMessages(prev => [...prev, assistantMsg]);
        } catch (err) {
            setError(err.response?.data?.detail || 'Failed to get response');
            // Remove the user message on error
            setMessages(prev => prev.slice(0, -1));
        } finally {
            setIsLoading(false);
            inputRef.current?.focus();
        }
    };

    const handleKeyDown = (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            handleSubmit(e);
        }
    };

    if (messages.length === 0 && !isLoading) {
        return (
            <div className="main-content">
                <Header llmStatus={llmStatus} />
                <div className="empty-state">
                    <div className="empty-state-icon">
                        <MessageSquare size={36} />
                    </div>
                    <h2 className="empty-state-title">Start a conversation</h2>
                    <p className="empty-state-subtitle">
                        Ask questions about your uploaded documents. I'll provide answers with source citations.
                    </p>
                </div>
                <ChatInput
                    input={input}
                    setInput={setInput}
                    isLoading={isLoading}
                    onSubmit={handleSubmit}
                    onKeyDown={handleKeyDown}
                    inputRef={inputRef}
                />
            </div>
        );
    }

    return (
        <div className="main-content">
            <Header llmStatus={llmStatus} />

            <div className="chat-container" ref={chatContainerRef}>
                {messages.map((msg, idx) => (
                    <Message key={msg.id || idx} message={msg} />
                ))}

                {isLoading && (
                    <div className="message assistant">
                        <div className="message-avatar">
                            <FileText size={20} />
                        </div>
                        <div className="message-content">
                            <div className="message-bubble">
                                <Loader2 className="spinner" size={20} />
                                <span style={{ marginLeft: 12 }}>Thinking...</span>
                            </div>
                        </div>
                    </div>
                )}

                {error && (
                    <div className="message assistant">
                        <div className="message-avatar" style={{ background: 'var(--error)' }}>
                            <AlertCircle size={20} />
                        </div>
                        <div className="message-content">
                            <div className="message-bubble" style={{ borderColor: 'var(--error)' }}>
                                {error}
                            </div>
                        </div>
                    </div>
                )}
            </div>

            <ChatInput
                input={input}
                setInput={setInput}
                isLoading={isLoading}
                onSubmit={handleSubmit}
                onKeyDown={handleKeyDown}
                inputRef={inputRef}
            />
        </div>
    );
}

function Header({ llmStatus }) {
    return (
        <header className="header">
            <h1 className="header-title">Chat</h1>
            <div className="connection-status">
                <span
                    className={`status-dot ${llmStatus?.is_connected ? '' : 'disconnected'} ${llmStatus === null ? 'loading' : ''}`}
                />
                <span>{llmStatus?.model || 'Checking...'}</span>
            </div>
        </header>
    );
}

function Message({ message }) {
    const isUser = message.role === 'user';

    return (
        <div className={`message ${message.role}`}>
            <div className="message-avatar">
                {isUser ? '👤' : <FileText size={20} />}
            </div>
            <div className="message-content">
                <div className="message-bubble">
                    {isUser ? (
                        message.content
                    ) : (
                        <ReactMarkdown>{message.content}</ReactMarkdown>
                    )}
                </div>

                {message.sources && message.sources.length > 0 && (
                    <div className="sources">
                        {message.sources.map((source, idx) => (
                            <SourceCard key={idx} source={source} />
                        ))}
                    </div>
                )}
            </div>
        </div>
    );
}

function SourceCard({ source }) {
    return (
        <div className="source-card">
            <div className="source-icon">
                <FileText size={18} color="white" />
            </div>
            <div className="source-info">
                <div className="source-name">{source.document_name}</div>
                <div className="source-meta">
                    {source.page && <span>Page {source.page}</span>}
                    <span className="source-score">
                        {Math.round(source.relevance_score * 100)}% match
                    </span>
                </div>
            </div>
        </div>
    );
}

function ChatInput({ input, setInput, isLoading, onSubmit, onKeyDown, inputRef }) {
    return (
        <div className="chat-input-container">
            <form className="chat-input-wrapper" onSubmit={onSubmit}>
                <textarea
                    ref={inputRef}
                    className="chat-input"
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    onKeyDown={onKeyDown}
                    placeholder="Ask anything about your documents..."
                    rows={1}
                    disabled={isLoading}
                />
                <button
                    type="submit"
                    className="send-button"
                    disabled={!input.trim() || isLoading}
                >
                    {isLoading ? <Loader2 className="spinner" size={20} /> : <Send size={20} />}
                </button>
            </form>
        </div>
    );
}

export default ChatInterface;
