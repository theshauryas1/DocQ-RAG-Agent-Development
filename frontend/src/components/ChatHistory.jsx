import { MessageSquare, Trash2, Plus } from 'lucide-react';
import { chatApi } from '../api/client';

function ChatHistory({ sessions, activeSessionId, onSelectSession, onNewChat, onRefresh }) {

    const handleDelete = async (e, sessionId) => {
        e.stopPropagation();
        try {
            await chatApi.deleteSession(sessionId);
            onRefresh();
            if (activeSessionId === sessionId) {
                onSelectSession(null);
            }
        } catch (err) {
            console.error('Failed to delete session:', err);
        }
    };

    const formatDate = (dateStr) => {
        const date = new Date(dateStr);
        const now = new Date();
        const diffDays = Math.floor((now - date) / (1000 * 60 * 60 * 24));

        if (diffDays === 0) return 'Today';
        if (diffDays === 1) return 'Yesterday';
        if (diffDays < 7) return `${diffDays} days ago`;
        return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
    };

    return (
        <>
            {/* New Chat Button */}
            <button className="new-chat-btn" onClick={onNewChat}>
                <Plus size={20} />
                <span>New Chat</span>
            </button>

            {/* Session List */}
            <div className="session-list">
                <div className="session-list-header">
                    <span>Recent Chats</span>
                </div>

                {sessions.length === 0 ? (
                    <div style={{
                        padding: '24px 16px',
                        textAlign: 'center',
                        color: 'var(--text-muted)',
                        fontSize: '0.85rem'
                    }}>
                        No conversations yet
                    </div>
                ) : (
                    sessions.map(session => (
                        <div
                            key={session.id}
                            className={`session-item ${activeSessionId === session.id ? 'active' : ''}`}
                            onClick={() => onSelectSession(session.id)}
                        >
                            <MessageSquare size={18} />
                            <span className="session-title">{session.title}</span>
                            <button
                                className="session-delete"
                                onClick={(e) => handleDelete(e, session.id)}
                                title="Delete chat"
                            >
                                <Trash2 size={14} />
                            </button>
                        </div>
                    ))
                )}
            </div>
        </>
    );
}

export default ChatHistory;
