import { useState, useEffect, useCallback } from 'react';
import { useAuth } from '../context/AuthContext';
import { useWorkspace } from '../context/WorkspaceContext';
import { WorkspaceSwitcher } from '../components/WorkspaceSwitcher';
import { UploadDropzone } from '../components/UploadDropzone';
import { ChatWindow } from '../components/ChatWindow';
import { documentsApi, type Document } from '../api/documents';
import { toolsApi, type ToolCall } from '../api/tools';
import { tasksApi, type Task } from '../api/tasks';

type Tab = 'chat' | 'documents' | 'tools' | 'tasks';

export function Dashboard() {
  const { user, logout } = useAuth();
  const { activeWorkspace, loading } = useWorkspace();
  const [tab, setTab] = useState<Tab>('chat');
  const [docs, setDocs] = useState<Document[]>([]);
  const [toolCalls, setToolCalls] = useState<ToolCall[]>([]);
  const [tasks, setTasks] = useState<Task[]>([]);

  const loadDocs = useCallback(async () => {
    if (!activeWorkspace) return;
    try {
      const list = await documentsApi.list(activeWorkspace.id);
      setDocs(list);
    } catch { /* ignore */ }
  }, [activeWorkspace]);

  const loadToolCalls = useCallback(async () => {
    if (!activeWorkspace) return;
    try {
      const list = await toolsApi.list(activeWorkspace.id);
      setToolCalls(list);
    } catch { /* ignore */ }
  }, [activeWorkspace]);

  const loadTasks = useCallback(async () => {
    if (!activeWorkspace) return;
    try {
      const list = await tasksApi.list(activeWorkspace.id);
      setTasks(list);
    } catch { /* ignore */ }
  }, [activeWorkspace]);

  useEffect(() => {
    if (tab === 'documents') loadDocs();
    if (tab === 'tools') loadToolCalls();
    if (tab === 'tasks') loadTasks();
  }, [tab, loadDocs, loadToolCalls, loadTasks]);

  const handleDeleteDoc = async (docId: string) => {
    if (!activeWorkspace) return;
    try {
      await documentsApi.delete(activeWorkspace.id, docId);
      loadDocs();
    } catch { /* ignore */ }
  };

  if (loading) return <div className="loading">Loading...</div>;

  return (
    <div className="dashboard">
      <header className="dashboard-header">
        <div className="header-left">
          <h1>Document Assistant</h1>
          <WorkspaceSwitcher />
        </div>
        <div className="header-right">
          <span className="user-email">{user?.email}</span>
          <button onClick={logout} className="btn-small">Logout</button>
        </div>
      </header>

      {!activeWorkspace ? (
        <div className="empty-state">
          <p>Create a workspace to get started.</p>
        </div>
      ) : (
        <>
          <nav className="tabs">
            <button
              className={tab === 'chat' ? 'active' : ''}
              onClick={() => setTab('chat')}
            >
              Chat
            </button>
            <button
              className={tab === 'documents' ? 'active' : ''}
              onClick={() => setTab('documents')}
            >
              Documents
            </button>
            <button
              className={tab === 'tools' ? 'active' : ''}
              onClick={() => setTab('tools')}
            >
              Tool Log
            </button>
            <button
              className={tab === 'tasks' ? 'active' : ''}
              onClick={() => setTab('tasks')}
            >
              Tasks
            </button>
          </nav>

          <div className="tab-content">
            {tab === 'chat' && <ChatWindow workspaceId={activeWorkspace.id} />}

            {tab === 'documents' && (
              <div className="documents-panel">
                <UploadDropzone workspaceId={activeWorkspace.id} onUploaded={loadDocs} />
                <div className="document-list">
                  {docs.length === 0 && <p className="empty">No documents uploaded yet.</p>}
                  {docs.map((doc) => (
                    <div key={doc.id} className="document-item">
                      <div className="doc-info">
                        <span className="doc-name">{doc.filename}</span>
                        <span className={`doc-status status-${doc.status}`}>{doc.status}</span>
                      </div>
                      <button
                        onClick={() => handleDeleteDoc(doc.id)}
                        className="btn-small btn-danger"
                      >
                        Delete
                      </button>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {tab === 'tools' && (
              <div className="tool-log">
                {toolCalls.length === 0 && <p className="empty">No tool calls made yet.</p>}
                {toolCalls.map((tc) => (
                  <div key={tc.id} className={`tool-call-item status-${tc.status}`}>
                    <div className="tool-call-header">
                      <strong>{tc.tool_name}</strong>
                      <span className={`badge badge-${tc.status}`}>{tc.status}</span>
                    </div>
                    <div className="tool-call-args">
                      <strong>Args:</strong> {JSON.stringify(tc.arguments)}
                    </div>
                    <div className="tool-call-result">
                      <strong>Result:</strong> {JSON.stringify(tc.result)}
                    </div>
                    <div className="tool-call-time">{new Date(tc.created_at).toLocaleString()}</div>
                  </div>
                ))}
              </div>
            )}

            {tab === 'tasks' && (
              <div className="task-list">
                {tasks.length === 0 && <p className="empty">No tasks created yet. Ask the assistant to save a task.</p>}
                {tasks.map((t) => (
                  <div key={t.id} className="task-item">
                    <div className="task-title">{t.title}</div>
                    {t.description && <div className="task-desc">{t.description}</div>}
                  </div>
                ))}
              </div>
            )}
          </div>
        </>
      )}
    </div>
  );
}
