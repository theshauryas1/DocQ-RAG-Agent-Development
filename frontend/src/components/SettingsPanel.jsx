import { useState, useEffect } from 'react';
import {
    Check,
    Loader2,
    AlertCircle,
    ExternalLink,
    Cpu,
    Cloud,
    Zap
} from 'lucide-react';
import { settingsApi } from '../api/client';

const PROVIDER_ICONS = {
    ollama: Cpu,
    huggingface: Cloud,
    openai: Zap
};

const PROVIDER_COLORS = {
    ollama: '#10b981',
    huggingface: '#f59e0b',
    openai: '#3b82f6'
};

function SettingsPanel({ onSettingsChange }) {
    const [providers, setProviders] = useState([]);
    const [currentSettings, setCurrentSettings] = useState(null);
    const [selectedProvider, setSelectedProvider] = useState('ollama');
    const [apiKey, setApiKey] = useState('');
    const [isLoading, setIsLoading] = useState(false);
    const [isTesting, setIsTesting] = useState(false);
    const [message, setMessage] = useState(null);

    useEffect(() => {
        loadSettings();
        loadProviders();
    }, []);

    const loadSettings = async () => {
        try {
            const settings = await settingsApi.getLLMSettings();
            setCurrentSettings(settings);
            setSelectedProvider(settings.provider);
        } catch (err) {
            console.error('Failed to load settings:', err);
        }
    };

    const loadProviders = async () => {
        try {
            const data = await settingsApi.getProviders();
            setProviders(data.providers);
        } catch (err) {
            console.error('Failed to load providers:', err);
        }
    };

    const handleSave = async () => {
        setIsLoading(true);
        setMessage(null);

        try {
            const settings = await settingsApi.updateLLMSettings(
                selectedProvider,
                apiKey || null
            );
            setCurrentSettings(settings);
            setApiKey('');

            if (settings.is_connected) {
                setMessage({ type: 'success', text: `Connected to ${settings.model}` });
            } else {
                setMessage({ type: 'error', text: settings.error || 'Connection failed' });
            }

            if (onSettingsChange) {
                onSettingsChange(settings);
            }
        } catch (err) {
            const errorMsg = err.response?.data?.detail || 'Failed to update settings';
            setMessage({ type: 'error', text: errorMsg });
        } finally {
            setIsLoading(false);
        }
    };

    const testConnection = async () => {
        setIsTesting(true);
        setMessage(null);

        try {
            const settings = await settingsApi.getLLMSettings();
            if (settings.is_connected) {
                setMessage({ type: 'success', text: `Connected to ${settings.model}` });
            } else {
                setMessage({ type: 'error', text: settings.error || 'Connection failed' });
            }
            setCurrentSettings(settings);
        } catch (err) {
            setMessage({ type: 'error', text: 'Failed to test connection' });
        } finally {
            setIsTesting(false);
        }
    };

    const selectedProviderInfo = providers.find(p => p.id === selectedProvider);

    return (
        <div className="main-content" style={{ overflow: 'auto' }}>
            <header className="header">
                <h1 className="header-title">Settings</h1>
                {currentSettings && (
                    <div className="connection-status">
                        <span className={`status-dot ${currentSettings.is_connected ? '' : 'disconnected'}`} />
                        <span>{currentSettings.is_connected ? 'Connected' : 'Disconnected'}</span>
                    </div>
                )}
            </header>

            <div className="settings-container">
                {/* LLM Provider Selection */}
                <div className="settings-section">
                    <h2 className="settings-title">LLM Provider</h2>
                    <p className="settings-description">
                        Choose which AI model to use for answering questions
                    </p>

                    <div className="provider-cards">
                        {providers.map(provider => {
                            const Icon = PROVIDER_ICONS[provider.id] || Cloud;
                            const isSelected = selectedProvider === provider.id;
                            const isCurrent = currentSettings?.provider === provider.id;

                            return (
                                <div
                                    key={provider.id}
                                    className={`provider-card ${isSelected ? 'selected' : ''}`}
                                    onClick={() => setSelectedProvider(provider.id)}
                                >
                                    <div className="provider-header">
                                        <div
                                            className="provider-logo"
                                            style={{ background: PROVIDER_COLORS[provider.id] }}
                                        >
                                            <Icon size={20} color="white" />
                                        </div>
                                        <span className="provider-name">{provider.name}</span>
                                        <span className={`provider-badge ${provider.cost === 'Free' ? 'free' : 'paid'}`}>
                                            {provider.cost}
                                        </span>
                                    </div>
                                    <p className="provider-description">{provider.description}</p>
                                    {isCurrent && currentSettings?.is_connected && (
                                        <div style={{
                                            display: 'flex',
                                            alignItems: 'center',
                                            gap: 6,
                                            marginTop: 12,
                                            color: 'var(--success)',
                                            fontSize: '0.8rem'
                                        }}>
                                            <Check size={14} />
                                            Active
                                        </div>
                                    )}
                                </div>
                            );
                        })}
                    </div>
                </div>

                {/* API Key Input (if required) */}
                {selectedProviderInfo?.requires_api_key && (
                    <div className="api-key-section">
                        <label className="api-key-label">
                            {selectedProvider === 'huggingface' ? 'HuggingFace' : 'OpenAI'} API Key
                        </label>
                        <div className="api-key-input-group">
                            <input
                                type="password"
                                className="api-key-input"
                                placeholder="Enter your API key..."
                                value={apiKey}
                                onChange={(e) => setApiKey(e.target.value)}
                            />
                            <a
                                href={selectedProviderInfo.setup_url}
                                target="_blank"
                                rel="noopener noreferrer"
                                className="btn btn-secondary"
                            >
                                <ExternalLink size={16} />
                                Get Key
                            </a>
                        </div>
                        <p style={{
                            marginTop: 12,
                            fontSize: '0.85rem',
                            color: 'var(--text-muted)'
                        }}>
                            {selectedProvider === 'huggingface'
                                ? 'Get a free API key from HuggingFace to use Mixtral'
                                : 'OpenAI API usage is billed per token (~$0.01 per query)'}
                        </p>
                    </div>
                )}

                {/* Ollama Instructions */}
                {selectedProvider === 'ollama' && (
                    <div className="api-key-section">
                        <label className="api-key-label">Local Setup Required</label>
                        <p style={{ color: 'var(--text-secondary)', marginBottom: 16 }}>
                            Ollama runs locally on your machine for free, private AI:
                        </p>
                        <ol style={{
                            color: 'var(--text-secondary)',
                            paddingLeft: 20,
                            lineHeight: 2
                        }}>
                            <li>Download Ollama from <a href="https://ollama.ai" target="_blank" style={{ color: 'var(--accent-primary)' }}>ollama.ai</a></li>
                            <li>Run: <code style={{ background: 'var(--bg-elevated)', padding: '2px 8px', borderRadius: 4 }}>ollama pull mixtral:8x7b</code></li>
                            <li>Make sure Ollama is running in the background</li>
                        </ol>
                    </div>
                )}

                {/* Message */}
                {message && (
                    <div
                        className={`toast ${message.type}`}
                        style={{ position: 'relative', marginTop: 24, bottom: 'auto', right: 'auto' }}
                    >
                        {message.type === 'success' ? <Check size={20} /> : <AlertCircle size={20} />}
                        <span>{message.text}</span>
                    </div>
                )}

                {/* Action Buttons */}
                <div style={{ display: 'flex', gap: 16, marginTop: 32 }}>
                    <button
                        className="btn btn-primary"
                        onClick={handleSave}
                        disabled={isLoading}
                    >
                        {isLoading ? <Loader2 className="spinner" size={18} /> : <Check size={18} />}
                        Save Settings
                    </button>
                    <button
                        className="btn btn-secondary"
                        onClick={testConnection}
                        disabled={isTesting}
                    >
                        {isTesting ? <Loader2 className="spinner" size={18} /> : null}
                        Test Connection
                    </button>
                </div>
            </div>
        </div>
    );
}

export default SettingsPanel;
