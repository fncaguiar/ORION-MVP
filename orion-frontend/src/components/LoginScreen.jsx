import { useState } from 'react';
import useI18n from '../i18n';

export default function LoginScreen({ onLogin }) {
  const { t } = useI18n();
  const [username, setUsername] = useState('');
  const [error, setError] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    const name = username.trim();
    if (!name) { setError(t('login.error')); return; }
    localStorage.setItem('orion_user', name);
    onLogin(name);
  };

  return (
    <div className="login-screen">
      <div className="login-card">
        <div className="login-logo">
          <svg width="36" height="36" viewBox="0 0 24 24" fill="none">
            <path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
          </svg>
        </div>
        <div className="login-title">ORION</div>
        <div className="login-subtitle">{t('login.subtitle')}</div>
        <form onSubmit={handleSubmit}>
          <div className="login-input-group">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none">
              <path d="M20 21v-2a4 4 0 00-4-4H8a4 4 0 00-4 4v2M12 11a4 4 0 100-8 4 4 0 000 8z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
            </svg>
            <input
              className="login-input"
              type="text"
              value={username}
              onChange={e => { setUsername(e.target.value); setError(''); }}
              placeholder={t('login.placeholder')}
              autoFocus
            />
          </div>
          {error && <div style={{ color: 'var(--accent-danger)', fontSize: '12px', marginBottom: '12px' }}>{error}</div>}
          <button type="submit" className="login-btn">{t('login.button')}</button>
        </form>
        <div style={{ marginTop: '20px', fontSize: '11px', color: 'var(--text-muted)' }}>
          {t('login.footer')}
        </div>
      </div>
    </div>
  );
}