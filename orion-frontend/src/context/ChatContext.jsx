import { createContext, useContext, useState, useCallback } from 'react';
import { fetchWithAuth, ENDPOINTS } from '../utils/api';

const ChatContext = createContext(null);

export function ChatProvider({ t, children }) {
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [thinking, setThinking] = useState(false);

  const sendMessage = useCallback(
    async (text, opts = {}) => {
      if (!text || loading) return null;

      const userMsg = { role: 'user', text, id: Date.now(), timestamp: Date.now() };
      setMessages((prev) => [...prev, userMsg]);
      setLoading(true);
      setThinking(true);

      try {
        const res = await fetchWithAuth(ENDPOINTS.chat, {
          method: 'POST',
          body: JSON.stringify({
            text,
            model: opts.model || null,
            session_id: opts.sessionId || null,
            user_name: opts.userName || 'User',
            use_mega_brain: opts.useMegaBrain,
          }),
        });
        if (!res.ok) throw new Error((await res.text()).substring(0, 200));

        const data = await res.json();
        const replyText =
          typeof data.response === 'string'
            ? data.response
            : JSON.stringify(data.response || '');
        const replyMsgId = 'm_' + Date.now();
        const reply = {
          role: 'assistant',
          text: replyText,
          megaBrain: data.mega_brain || null,
          modelUsed: data.model_used || '',
          id: replyMsgId,
          timestamp: Date.now(),
        };
        setMessages((prev) => [...prev, reply]);
        return { reply, replyMsgId };
      } catch (err) {
        setMessages((prev) => [
          ...prev,
          {
            role: 'error',
            text:
              (t ? t('app.error.prefix') : 'Failure: ') +
              (err.message || (t ? t('app.error.generic') : 'Error')),
            id: 'e_' + Date.now(),
          },
        ]);
        return null;
      } finally {
        setLoading(false);
        setThinking(false);
      }
    },
    [loading, t],
  );

  const clearMessages = useCallback(() => setMessages([]), []);

  return (
    <ChatContext.Provider value={{ messages, setMessages, loading, thinking, sendMessage, clearMessages }}>
      {children}
    </ChatContext.Provider>
  );
}

export function useChat() {
  const ctx = useContext(ChatContext);
  if (!ctx) throw new Error('useChat must be used within ChatProvider');
  return ctx;
}
