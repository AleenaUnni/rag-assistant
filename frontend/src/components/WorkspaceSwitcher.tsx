import { useState, type FormEvent } from 'react';
import { useWorkspace } from '../context/WorkspaceContext';

export function WorkspaceSwitcher() {
  const { workspaces, activeWorkspace, setActiveWorkspace, createWorkspace } = useWorkspace();
  const [showNew, setShowNew] = useState(false);
  const [name, setName] = useState('');

  const handleCreate = async (e: FormEvent) => {
    e.preventDefault();
    if (!name.trim()) return;
    await createWorkspace(name.trim());
    setName('');
    setShowNew(false);
  };

  return (
    <div className="workspace-switcher">
      <select
        value={activeWorkspace?.id || ''}
        onChange={(e) => {
          const w = workspaces.find((x) => x.id === e.target.value);
          if (w) setActiveWorkspace(w);
        }}
      >
        {workspaces.map((w) => (
          <option key={w.id} value={w.id}>
            {w.name}
          </option>
        ))}
      </select>
      <button onClick={() => setShowNew(!showNew)} className="btn-small">
        {showNew ? 'Cancel' : '+ New'}
      </button>
      {showNew && (
        <form onSubmit={handleCreate} className="inline-form">
          <input
            type="text"
            placeholder="Workspace name"
            value={name}
            onChange={(e) => setName(e.target.value)}
            autoFocus
          />
          <button type="submit">Create</button>
        </form>
      )}
    </div>
  );
}
