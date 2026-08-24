import { useState } from 'react';
import useI18n from '../i18n';

const AGENTS = [
  { key: 'orchestrator', d: 'M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-1 17.93c-3.95-.49-7-3.85-7-7.93 0-.62.08-1.21.21-1.79L9 15v1c0 1.1.9 2 2 2v1.93zm6.9-2.54c-.26-.81-1-1.39-1.9-1.39h-1v-3c0-.55-.45-1-1-1H8v-2h2c.55 0 1-.45 1-1V7h2c1.1 0 2-.9 2-2v-.41c2.93 1.19 5 4.06 5 7.41 0 2.08-.8 3.97-2.1 5.39z', color: '#c084fc' },
  { key: 'coordinator', d: 'M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z', color: '#00c8e8' },
  { key: 'analyst', d: 'M19 3H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zM9 17H7v-7h2v7zm4 0h-2V7h2v10zm4 0h-2v-4h2v4z', color: '#00e5a0' },
  { key: 'researcher', d: 'M15.5 14h-.79l-.28-.27A6.47 6.47 0 0016 9.5 6.5 6.5 0 109.5 16c1.61 0 3.09-.59 4.23-1.57l.27.28v.79l5 4.99L20.49 19l-4.99-5zm-6 0C7.01 14 5 11.99 5 9.5S7.01 5 9.5 5 14 7.01 14 9.5 11.99 14 9.5 14z', color: '#ff6b6b' },
  { key: 'executor', d: 'M8 5v14l11-7z', color: '#ffd93d' },
];

export default function LeftSidebar({
  selectedModel, onModelChange, models = [],
  megaBrainEnabled, onMegaBrainToggle,
  sessions, activeSession, onSelectSession, onRefreshSessions,
  onCloseSession,
}) {
  const { t } = useI18n();
  const [newSessionName, setNewSessionName] = useState('');
  const [sessionsOpen, setSessionsOpen] = useState(true);
  const [agentsOpen, setAgentsOpen] = useState(true);

  const sessionList = Array.isArray(sessions) ? sessions : [];
  const modelList = Array.isArray(models) && models.length > 0 ? models : [
    { id: 'claude-opus-5', name: 'Claude Opus 5', group: 'Premium' },
    { id: 'claude-sonnet-5', name: 'Claude Sonnet 5', group: 'Premium' },
    { id: 'nvidia/deepseek-ai/deepseek-v4-flash', name: 'DeepSeek V4 Flash', group: 'Medium' },
  ];

  const createSession = async () => {
    const title = newSessionName.trim() || `${t('sidebar.session.prefix')} ${sessionList.length + 1}`;
    try {
      const res = await fetch('http://localhost:8000/sessions', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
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
    <aside className="sidebar sidebar-left">
      <div className="sidebar-section">
        <div className="sidebar-section-header" onClick={() => setSessionsOpen(!sessionsOpen)}>
          <svg width="13" height="13" viewBox="0 0 24 24" fill="none"><path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/></svg>
          <span>{t('sidebar.sessions')}</span>
          <svg className={`sidebar-chevron ${sessionsOpen ? 'open' : ''}`} width="11" height="11" viewBox="0 0 24 24" fill="none"><path d="M6 9l6 6 6-6" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/></svg>
        </div>
        {sessionsOpen && (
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

      <div className="sidebar-section">
        <div className="sidebar-section-header" onClick={() => setAgentsOpen(!agentsOpen)}>
          <svg width="13" height="13" viewBox="0 0 24 24" fill="none"><path d="M17 21v-2a4 4 0 00-4-4H5a4 4 0 00-4 4v2M9 11a4 4 0 100-8 4 4 0 000 8zm14-8a4 4 0 00-3 3.87M16 3.13a4 4 0 010 7.75" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/></svg>
          <span>{t('sidebar.agents')}</span>
          <svg className={`sidebar-chevron ${agentsOpen ? 'open' : ''}`} width="11" height="11" viewBox="0 0 24 24" fill="none"><path d="M6 9l6 6 6-6" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/></svg>
        </div>
        {agentsOpen && (
          <div className="sidebar-section-content">
            {AGENTS.map(a => (
              <div key={a.key} className="agent-item">
                <div className="agent-icon" style={{ color: a.color }}>
                  <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor"><path d={a.d}/></svg>
                </div>
                <span className="agent-name">{t(`sidebar.agent.${a.key}`)}</span>
                <div className="agent-status" style={{ background: a.color }} />
              </div>
            ))}
          </div>
        )}
      </div>

      <div className="sidebar-section sidebar-bottom">
        <div className="model-selector">
          <label className="model-label">{t('sidebar.model')}</label>
          <select value={selectedModel} onChange={e => onModelChange(e.target.value)}>
            {modelList.map(m => (
              <option key={m.id} value={m.id}>{m.name}</option>
            ))}
          </select>
        </div>
        <div className="mega-brain-toggle">
          <label className="toggle-label">
            <input type="checkbox" checked={megaBrainEnabled} onChange={e => onMegaBrainToggle(e.target.checked)} />
            <span className="toggle-slider" />
            <span>{t('sidebar.megaBrain')}</span>
          </label>
        </div>
      </div>
    </aside>
  );
}