import { useState, useEffect, useRef, type FormEvent } from 'react';
import { chatApi, type ChatMessage } from '../api/chat';

interface Props {
  workspaceId: string;
}

export function ChatWindow({ workspaceId }: Props) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState('');
  const [sending, setSending] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    chatApi.list(workspaceId).then(setMessages).catch(() => {});
  }, [workspaceId]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSend = async (e: FormEvent) => {
    e.preventDefault();
    if (!input.trim() || sending) return;
    setSending(true);
    const userMsg: ChatMessage = {
      id: 'temp',
      role: 'user',
      content: input,
      citations: [],
      created_at: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, userMsg]);
    const q = input;
    setInput('');

    try {
      const res = await chatApi.send(workspaceId, q);
      const assistantMsg: ChatMessage = {
        id: Date.now().toString(),
        role: 'assistant',
        content: res.response,
        citations: res.citations,
        created_at: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, assistantMsg]);
    } catch {
      const errMsg: ChatMessage = {
        id: 'error',
        role: 'assistant',
        content: 'Sorry, something went wrong. Please try again.',
        citations: [],
        created_at: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, errMsg]);
    } finally {
      setSending(false);
    }
  };

  const renderContent = (text: string) => {
    return text.split('\n').map((line, i) => (
      <p key={i}>{line}</p>
    ));
  };

  return (
    <div className="chat-window">
      <div className="chat-messages">
        {messages.map((msg) => (
          <div key={msg.id} className={`message message-${msg.role}`}>
            <div className="message-header">
              {msg.role === 'user' ? 'You' : 'Assistant'}
            </div>
            <div className="message-content">{renderContent(msg.content)}</div>
            {msg.citations.length > 0 && (
              <div className="citations">
                <strong>Sources:</strong>
                <ul>
                  {msg.citations.map((c, i) => (
                    <li key={i} className="citation-badge" title={c.text}>
                      {c.source}
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        ))}
        <div ref={bottomRef} />
      </div>
      <form onSubmit={handleSend} className="chat-input">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask a question about your documents..."
          disabled={sending}
        />
        <button type="submit" disabled={sending || !input.trim()}>
          {sending ? '...' : 'Send'}
        </button>
      </form>
    </div>
  );
}
