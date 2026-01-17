import { useState, useEffect, useCallback } from 'react';
import {
    Upload,
    FileText,
    Trash2,
    Check,
    Loader2,
    AlertCircle,
    File
} from 'lucide-react';
import { documentsApi } from '../api/client';

const FILE_TYPES = [
    { ext: 'PDF', color: '#ef4444' },
    { ext: 'DOCX', color: '#3b82f6' },
    { ext: 'TXT', color: '#6b7280' },
    { ext: 'MD', color: '#10b981' },
    { ext: 'CSV', color: '#f59e0b' },
    { ext: 'JSON', color: '#8b5cf6' },
    { ext: 'HTML', color: '#ec4899' }
];

function DocumentUpload() {
    const [documents, setDocuments] = useState([]);
    const [isDragging, setIsDragging] = useState(false);
    const [uploadingFiles, setUploadingFiles] = useState({});
    const [error, setError] = useState(null);
    const [stats, setStats] = useState({ total_documents: 0, total_chunks: 0 });

    useEffect(() => {
        loadDocuments();
        loadStats();
    }, []);

    const loadDocuments = async () => {
        try {
            const docs = await documentsApi.list();
            setDocuments(docs);
        } catch (err) {
            console.error('Failed to load documents:', err);
        }
    };

    const loadStats = async () => {
        try {
            const s = await documentsApi.getStats();
            setStats(s);
        } catch (err) {
            console.error('Failed to load stats:', err);
        }
    };

    const handleDragOver = useCallback((e) => {
        e.preventDefault();
        setIsDragging(true);
    }, []);

    const handleDragLeave = useCallback((e) => {
        e.preventDefault();
        setIsDragging(false);
    }, []);

    const handleDrop = useCallback((e) => {
        e.preventDefault();
        setIsDragging(false);
        const files = Array.from(e.dataTransfer.files);
        handleFiles(files);
    }, []);

    const handleFileSelect = (e) => {
        const files = Array.from(e.target.files);
        handleFiles(files);
        e.target.value = ''; // Reset input
    };

    const handleFiles = async (files) => {
        setError(null);

        for (const file of files) {
            const fileId = `${file.name}-${Date.now()}`;
            setUploadingFiles(prev => ({
                ...prev,
                [fileId]: { name: file.name, progress: 0, status: 'uploading' }
            }));

            try {
                await documentsApi.upload(file, (progress) => {
                    setUploadingFiles(prev => ({
                        ...prev,
                        [fileId]: { ...prev[fileId], progress }
                    }));
                });

                setUploadingFiles(prev => ({
                    ...prev,
                    [fileId]: { ...prev[fileId], status: 'done', progress: 100 }
                }));

                // Remove from uploading after a delay
                setTimeout(() => {
                    setUploadingFiles(prev => {
                        const newState = { ...prev };
                        delete newState[fileId];
                        return newState;
                    });
                }, 2000);

                // Refresh document list
                loadDocuments();
                loadStats();
            } catch (err) {
                const errorMsg = err.response?.data?.detail || 'Upload failed';
                setUploadingFiles(prev => ({
                    ...prev,
                    [fileId]: { ...prev[fileId], status: 'error', error: errorMsg }
                }));
                setError(errorMsg);
            }
        }
    };

    const handleDelete = async (id) => {
        try {
            await documentsApi.delete(id);
            loadDocuments();
            loadStats();
        } catch (err) {
            setError(err.response?.data?.detail || 'Failed to delete');
        }
    };

    const formatSize = (bytes) => {
        if (bytes < 1024) return `${bytes} B`;
        if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
        return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
    };

    const formatDate = (dateStr) => {
        return new Date(dateStr).toLocaleDateString('en-US', {
            month: 'short',
            day: 'numeric',
            year: 'numeric'
        });
    };

    return (
        <div className="main-content" style={{ overflow: 'auto' }}>
            <header className="header">
                <h1 className="header-title">Documents</h1>
                <div className="connection-status">
                    <FileText size={16} />
                    <span>{stats.total_documents} docs • {stats.total_chunks} chunks</span>
                </div>
            </header>

            <div style={{ padding: 24 }}>
                {/* Upload Zone */}
                <div
                    className={`upload-zone ${isDragging ? 'drag-over' : ''}`}
                    onDragOver={handleDragOver}
                    onDragLeave={handleDragLeave}
                    onDrop={handleDrop}
                    onClick={() => document.getElementById('file-input').click()}
                >
                    <input
                        type="file"
                        id="file-input"
                        multiple
                        accept=".pdf,.docx,.txt,.md,.csv,.json,.html"
                        style={{ display: 'none' }}
                        onChange={handleFileSelect}
                    />

                    <div className="upload-icon">
                        <Upload size={28} color="white" />
                    </div>

                    <h3 className="upload-title">Drop files here or click to upload</h3>
                    <p className="upload-subtitle">
                        Upload documents to build your knowledge base
                    </p>

                    <div className="file-types">
                        {FILE_TYPES.map(ft => (
                            <div key={ft.ext} className="file-type">
                                <File size={14} style={{ color: ft.color }} />
                                <span>{ft.ext}</span>
                            </div>
                        ))}
                    </div>
                </div>

                {/* Error Message */}
                {error && (
                    <div className="toast error" style={{ position: 'relative', marginTop: 16, bottom: 'auto', right: 'auto' }}>
                        <AlertCircle size={20} />
                        <span>{error}</span>
                    </div>
                )}

                {/* Uploading Files */}
                {Object.entries(uploadingFiles).length > 0 && (
                    <div className="document-list">
                        {Object.entries(uploadingFiles).map(([id, file]) => (
                            <div key={id} className="document-item">
                                <div className="document-icon" style={{ background: 'var(--accent-gradient)' }}>
                                    {file.status === 'uploading' ? (
                                        <Loader2 className="spinner" size={20} color="white" />
                                    ) : file.status === 'done' ? (
                                        <Check size={20} color="white" />
                                    ) : (
                                        <AlertCircle size={20} color="white" />
                                    )}
                                </div>
                                <div className="document-info">
                                    <div className="document-name">{file.name}</div>
                                    <div style={{
                                        height: 4,
                                        background: 'var(--bg-tertiary)',
                                        borderRadius: 2,
                                        marginTop: 8,
                                        overflow: 'hidden'
                                    }}>
                                        <div style={{
                                            height: '100%',
                                            width: `${file.progress}%`,
                                            background: file.status === 'error' ? 'var(--error)' : 'var(--accent-gradient)',
                                            transition: 'width 0.3s ease'
                                        }} />
                                    </div>
                                </div>
                                <div className={`document-status ${file.status === 'uploading' ? 'processing' : ''}`}>
                                    {file.status === 'uploading' && `${file.progress}%`}
                                    {file.status === 'done' && 'Indexed'}
                                    {file.status === 'error' && 'Failed'}
                                </div>
                            </div>
                        ))}
                    </div>
                )}

                {/* Document List */}
                {documents.length > 0 && (
                    <div className="document-list">
                        <h3 style={{ color: 'var(--text-muted)', fontSize: '0.85rem', marginBottom: 16, textTransform: 'uppercase', letterSpacing: '0.05em' }}>
                            Uploaded Documents
                        </h3>
                        {documents.map(doc => (
                            <div key={doc.id} className="document-item">
                                <div className={`document-icon ${doc.file_type}`}>
                                    {doc.file_type.toUpperCase()}
                                </div>
                                <div className="document-info">
                                    <div className="document-name">{doc.original_name}</div>
                                    <div className="document-meta">
                                        <span>{formatSize(doc.file_size)}</span>
                                        <span>{doc.chunk_count} chunks</span>
                                        <span>{formatDate(doc.uploaded_at)}</span>
                                    </div>
                                </div>
                                <div className="document-status">
                                    <Check size={14} />
                                    Indexed
                                </div>
                                <button
                                    className="document-delete"
                                    onClick={() => handleDelete(doc.id)}
                                    title="Delete document"
                                >
                                    <Trash2 size={18} />
                                </button>
                            </div>
                        ))}
                    </div>
                )}

                {/* Empty State */}
                {documents.length === 0 && Object.keys(uploadingFiles).length === 0 && (
                    <div className="empty-state" style={{ marginTop: 48 }}>
                        <div className="empty-state-icon">
                            <FileText size={36} />
                        </div>
                        <h2 className="empty-state-title">No documents yet</h2>
                        <p className="empty-state-subtitle">
                            Upload PDF, DOCX, TXT, or other documents to start asking questions
                        </p>
                    </div>
                )}
            </div>
        </div>
    );
}

export default DocumentUpload;
