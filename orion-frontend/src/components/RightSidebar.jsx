import useI18n from '../i18n';

const SKILLS = [
  { key: 'conversation', icon: 'M20 2H4c-1.1 0-2 .9-2 2v18l4-4h14c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2z', color: '#00c8e8' },
  { key: 'research', icon: 'M15.5 14h-.79l-.28-.27A6.47 6.47 0 0016 9.5 6.5 6.5 0 109.5 16c1.61 0 3.09-.59 4.23-1.57l.27.28v.79l5 4.99L20.49 19l-4.99-5zm-6 0C7.01 14 5 11.99 5 9.5S7.01 5 9.5 5 14 7.01 14 9.5 11.99 14 9.5 14z', color: '#00e5a0' },
  { key: 'memory', icon: 'M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z', color: '#ff6b6b' },
  { key: 'code', icon: 'M9.4 16.6L4.8 12l4.6-4.6L8 6l-6 6 6 6 1.4-1.4zm5.2 0l4.6-4.6-4.6-4.6L16 6l6 6-6 6-1.4-1.4z', color: '#ffd93d' },
  { key: 'voice', icon: 'M12 14c1.66 0 3-1.34 3-3V5c0-1.66-1.34-3-3-3S9 3.34 9 5v6c0 1.66 1.34 3 3 3zm-1-9c0-.55.45-1 1-1s1 .45 1 1v6c0 .55-.45 1-1 1s-1-.45-1-1V5z', color: '#c084fc' },
  { key: 'data', icon: 'M19 3H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zM9 17H7v-7h2v7zm4 0h-2V7h2v10zm4 0h-2v-4h2v4z', color: '#38bdf8' },
];

const API = 'http://localhost:8000';

function formatCount(n) {
  if (n == null) return '--';
  if (n >= 1_000_000) return (n / 1_000_000).toFixed(1) + 'M';
  if (n >= 1000) return (n / 1000).toFixed(1) + 'K';
  return String(n);
}

function formatTokens(n) {
  if (n == null) return '--';
  return formatCount(n);
}

function formatLatency(ms) {
  if (ms == null) return '--';
  if (ms >= 1000) return (ms / 1000).toFixed(1) + 's';
  return Math.round(ms) + 'ms';
}

function timeAgo(ts) {
  if (!ts) return '';
  const diff = Date.now() - new Date(ts).getTime();
  const mins = Math.floor(diff / 60000);
  if (mins < 1) return 'just now';
  if (mins < 60) return `${mins}min ago`;
  const hrs = Math.floor(mins / 60);
  if (hrs < 24) return `${hrs}h ago`;
  return `${Math.floor(hrs / 24)}d ago`;
}

export default function RightSidebar({ stats, interactions }) {
  const { t } = useI18n();

  const displayStats = stats
    ? [
        { key: 'messages', value: formatCount(stats.total_messages), color: '#00c8e8' },
        { key: 'sessions', value: formatCount(stats.total_sessions), color: '#00e5a0' },
        { key: 'tokens', value: formatTokens(stats.estimated_tokens), color: '#ffd93d' },
        { key: 'facts', value: formatCount(stats.total_facts), color: '#c084fc' },
      ]
    : [
        { key: 'messages', value: '--', color: '#00c8e8' },
        { key: 'sessions', value: '--', color: '#00e5a0' },
        { key: 'tokens', value: '--', color: '#ffd93d' },
        { key: 'facts', value: '--', color: '#c084fc' },
      ];

  const interactionColors = ['#00c8e8', '#00e5a0', '#ff6b6b', '#ffd93d', '#c084fc'];
  const recentItems = interactions && interactions.length > 0
    ? interactions
    : null;

  return (
    <aside className="sidebar sidebar-right">
      <div className="sidebar-section">
        <div className="sidebar-section-header">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none"><path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/></svg>
          <span>{t('right.skills')}</span>
        </div>
        <div className="sidebar-section-content">
          <div className="skills-grid">
            {SKILLS.map(s => (
              <div key={s.key} className="skill-card">
                <div className="skill-icon" style={{ color: s.color, borderColor: `${s.color}33` }}>
                  <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor"><path d={s.icon}/></svg>
                </div>
                <div className="skill-info">
                  <div className="skill-name">{t(`right.skill.${s.key}`)}</div>
                  <div className="skill-desc">{t(`right.skill.${s.key}.desc`)}</div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="sidebar-section">
        <div className="sidebar-section-header">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none"><path d="M18 20V10M12 20V4M6 20v-6" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/></svg>
          <span>{t('right.statistics')}</span>
        </div>
        <div className="sidebar-section-content">
          <div className="stats-grid">
            {displayStats.map(s => (
              <div key={s.key} className="stat-card">
                <div className="stat-value" style={{ color: s.color }}>{s.value}</div>
                <div className="stat-label">{t(`right.stat.${s.key}`)}</div>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="sidebar-section">
        <div className="sidebar-section-header">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none"><path d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/></svg>
          <span>{t('right.recentInteractions')}</span>
        </div>
        <div className="sidebar-section-content">
          <div className="interactions-list">
            {recentItems == null ? (
              <div className="interaction-item">
                <div className="interaction-text" style={{ color: 'var(--text-muted)', fontSize: '12px', textAlign: 'center', width: '100%' }}>
                  {t('right.interaction.loading')}
                </div>
              </div>
            ) : recentItems.length === 0 ? (
              <div className="interaction-item">
                <div className="interaction-text" style={{ color: 'var(--text-muted)', fontSize: 12, textAlign: 'center', width: '100%' }}>
                  {t('right.interaction.empty')}
                </div>
              </div>
            ) : (
              recentItems.map((item, idx) => (
                <div key={item.session_id + '_' + idx} className="interaction-item">
                  <div className="interaction-dot" style={{ background: interactionColors[idx % interactionColors.length] }} />
                  <div className="interaction-text">
                    <div className="interaction-text-main">{item.content}</div>
                    <div className="interaction-time">{timeAgo(item.timestamp)}</div>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </aside>
  );
}