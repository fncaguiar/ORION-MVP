export default function Header({
  t, user, locale, setLocale, onLogout,
  activeSession, editingTitle, onEditingTitleChange,
  onRenameSession, onShareSession, onRequestCloseSession,
  showSettings, onToggleSettings, onToggleSecondBrain,
}) {
  return (
    <header className="app-header">
      <div className="header-logo">
        <div className="header-logo-icon">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
            <path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
          </svg>
        </div>
        <div className="header-logo-text">{t('app.shortTitle')}</div>
      </div>

      {activeSession && (
        <div className="session-chip">
          <svg width="12" height="12" viewBox="0 0 24 24" fill="none">
            <path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
          </svg>
          <input className="session-chip-input" value={editingTitle}
            onChange={e => onEditingTitleChange(e.target.value)}
            onBlur={() => onRenameSession(editingTitle)}
            onKeyDown={e => e.key === 'Enter' && e.target.blur()} />
          <button className="session-chip-btn" title={t('app.share')} onClick={onShareSession}>
            <svg width="11" height="11" viewBox="0 0 24 24" fill="none">
              <circle cx="18" cy="5" r="3" stroke="currentColor" strokeWidth="2"/>
              <circle cx="6" cy="12" r="3" stroke="currentColor" strokeWidth="2"/>
              <circle cx="18" cy="19" r="3" stroke="currentColor" strokeWidth="2"/>
              <path d="M8.7 13.7l6.6 3.3M15.3 5.3l-6.6 3.3" stroke="currentColor" strokeWidth="1.5"/>
            </svg>
          </button>
          <button className="session-chip-btn" title={t('app.closeSession')} onClick={onRequestCloseSession}>
            <svg width="10" height="10" viewBox="0 0 24 24" fill="none"><path d="M18 6L6 18M6 6l12 12" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/></svg>
          </button>
        </div>
      )}

      <div className="header-actions">
        <button className="header-btn" title={t('app.secondBrain')} onClick={onToggleSecondBrain}>
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none">
            <circle cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="2"/>
            <path d="M12 6v12M6 12h12" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round"/>
          </svg>
        </button>
        <button className={`header-btn ${showSettings ? 'active' : ''}`} onClick={onToggleSettings}>
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none">
            <path d="M12 15a3 3 0 100-6 3 3 0 000 6z" stroke="currentColor" strokeWidth="2"/>
            <path d="M19.4 15a1.65 1.65 0 00.33 1.82l.06.06a2 2 0 010 2.83 2 2 0 01-2.83 0l-.06-.06a1.65 1.65 0 00-1.82-.33 1.65 1.65 0 00-1 1.51V21a2 2 0 01-2 2 2 2 0 01-2-2v-.09A1.65 1.65 0 009 19.4a1.65 1.65 0 00-1.82.33l-.06.06a2 2 0 01-2.83 0 2 2 0 010-2.83l.06-.06A1.65 1.65 0 004.68 15a1.65 1.65 0 00-1.51-1H3a2 2 0 01-2-2 2 2 0 012-2h.09A1.65 1.65 0 004.6 9a1.65 1.65 0 00-.33-1.82l-.06-.06a2 2 0 010-2.83 2 2 0 012.83 0l.06.06A1.65 1.65 0 009 4.68a1.65 1.65 0 001-1.51V3a2 2 0 012-2 2 2 0 012 2v.09a1.65 1.65 0 001 1.51 1.65 1.65 0 001.82-.33l.06-.06a2 2 0 012.83 0 2 2 0 010 2.83l-.06.06A1.65 1.65 0 0019.4 9a1.65 1.65 0 001.51 1H21a2 2 0 012 2 2 2 0 01-2 2h-.09a1.65 1.65 0 00-1.51 1z" stroke="currentColor" strokeWidth="2"/>
          </svg>
        </button>
        <div className="header-user" onClick={onLogout}>
          <div className="header-avatar">{user.charAt(0).toUpperCase()}</div>
        </div>
        <select className="lang-select" value={locale} onChange={e => setLocale(e.target.value)}>
          <option value="en">EN</option>
          <option value="pt">PT</option>
        </select>
      </div>
    </header>
  );
}
