import { useState } from 'react';
import useI18n from '../../i18n';
import { fetchWithAuth, ENDPOINTS } from '../../utils/api';

export default function SessionList({
  sessions, activeSession, onSelectSession, onCloseSession, onRefreshSessions,
}) {
  const { t } = useI18n();
  const [newSessionName, setNewSessionName] = useState('');
  const [open, setOpen] = useState(true);

  const sessionList = Array.isArray(sessions) ? sessions : [];

  const createSession = async () => {
    const title = newSessionName.trim() || `${t('sidebar.session.prefix')} ${sessionList.length + 1}`;
    try {
      const res = await fetchWithAuth(ENDPOINTS.sessions, {
        method: 'POST',
        body: JSON.stringify({ title }),
      });
      if (res.ok) {
        const data = await res.json();
        setNewSessionName('');
        onRefreshSessions();
        if (data?.id) onSelectSession({ id: data.id, title });
      }
    } catch {}
  };

  return (
    <div className="sidebar-section">
      <div className="sidebar-section-header" onClick={() => setOpen(!open)}>
        <svg width="13" height="13" viewBox="0 0 24 24" fill="none"><path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/></svg>
        <span>{t('sidebar.sessions')}</span>
        <svg className={`sidebar-chevron ${open ? 'open' : ''}`} width="11" height="11" viewBox="0 0 24 24" fill="none"><path d="M6 9l6 6 6-6" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/></svg>
      </div>
      {open && (
        <div className="sidebar-section-content">
          <div className="session-input-row">
            <input className="session-input" placeholder={t('sidebar.newSession')} value={newSessionName}
              onChange={e => setNewSessionName(e.target.value)}
              onKeyDown={e => e.key === 'Enter' && createSession()} />
            <button className="session-btn" onClick={createSession}>
              <svg width="13" height="13" viewBox="0 0 24 24" fill="none"><path d="M12 5v14M5 12h14" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/></svg>
            </button>
          </div>
          {sessionList.map(s => (
            <div key={s.id} className={`session-item ${activeSession?.id === s.id ? 'active' : ''}`}>
              <div className="session-item-click" onClick={() => onSelectSession(s)}>
                <svg width="11" height="11" viewBox="0 0 24 24" fill="none"><path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/></svg>
                <span>{s.title || s.name || t('sidebar.untitled')}</span>
              </div>
              <button className="session-item-del" onClick={(e) => { e.stopPropagation(); onCloseSession?.(s); }}>
                <svg width="10" height="10" viewBox="0 0 24 24" fill="none"><path d="M18 6L6 18M6 6l12 12" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/></svg>
              </button>
            </div>
          ))}
          {sessionList.length === 0 && <div className="session-empty">{t('sidebar.noSessions')}</div>}
        </div>
      )}
    </div>
  );
}
