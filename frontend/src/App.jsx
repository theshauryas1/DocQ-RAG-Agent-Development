import { useState, useEffect } from 'react';
import {
    MessageSquare,
    FileText,
    Settings,
    Sparkles
} from 'lucide-react';
import ChatInterface from './components/ChatInterface';
import ChatHistory from './components/ChatHistory';
import DocumentUpload from './components/DocumentUpload';
import SettingsPanel from './components/SettingsPanel';
import { chatApi, settingsApi } from './api/client';

function App() {
    const [activePage, setActivePage] = useState('chat');
    const [sessions, setSessions] = useState([]);
    const [activeSessionId, setActiveSessionId] = useState(null);
    const [llmStatus, setLlmStatus] = useState(null);

    useEffect(() => {
        loadSessions();
        loadLLMStatus();
    }, []);

    const loadSessions = async () => {
        try {
            const data = await chatApi.getSessions();
            setSessions(data);
        } catch (err) {
            console.error('Failed to load sessions:', err);
        }
    };

    const loadLLMStatus = async () => {
        try {
            const status = await settingsApi.getLLMSettings();
            setLlmStatus(status);
        } catch (err) {
            console.error('Failed to load LLM status:', err);
        }
    };

    const handleNewChat = () => {
        setActiveSessionId(null);
        setActivePage('chat');
    };

    const handleSelectSession = (sessionId) => {
        setActiveSessionId(sessionId);
        setActivePage('chat');
    };

    const handleSessionCreated = (sessionId) => {
        setActiveSessionId(sessionId);
        loadSessions();
    };

    const handleSettingsChange = (settings) => {
        setLlmStatus(settings);
    };

    return (
        <div className="app">
            {/* Sidebar */}
            <aside className="sidebar">
                <div className="sidebar-header">
                    <div className="logo">
                        <div className="logo-icon">
                            <Sparkles size={20} />
                        </div>
                        <span>DocQ</span>
                    </div>
                </div>

                {/* Navigation */}
                <nav className="nav">
                    <button
                        className={`nav-item ${activePage === 'chat' ? 'active' : ''}`}
                        onClick={() => setActivePage('chat')}
                    >
                        <MessageSquare size={20} />
                        <span>Chat</span>
                    </button>
                    <button
                        className={`nav-item ${activePage === 'documents' ? 'active' : ''}`}
                        onClick={() => setActivePage('documents')}
                    >
                        <FileText size={20} />
                        <span>Documents</span>
                    </button>
                    <button
                        className={`nav-item ${activePage === 'settings' ? 'active' : ''}`}
                        onClick={() => setActivePage('settings')}
                    >
                        <Settings size={20} />
                        <span>Settings</span>
                    </button>
                </nav>

                {/* Chat History (only on chat page) */}
                {activePage === 'chat' && (
                    <ChatHistory
                        sessions={sessions}
                        activeSessionId={activeSessionId}
                        onSelectSession={handleSelectSession}
                        onNewChat={handleNewChat}
                        onRefresh={loadSessions}
                    />
                )}
            </aside>

            {/* Main Content */}
            {activePage === 'chat' && (
                <ChatInterface
                    sessionId={activeSessionId}
                    onSessionCreated={handleSessionCreated}
                    llmStatus={llmStatus}
                />
            )}
            {activePage === 'documents' && <DocumentUpload />}
            {activePage === 'settings' && (
                <SettingsPanel onSettingsChange={handleSettingsChange} />
            )}
        </div>
    );
}

export default App;
