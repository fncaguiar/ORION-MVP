import useI18n from '../i18n';
import { useAgents } from '../hooks/useAgents';
import StatCard from './sidebar/StatCard';
import SkillCard from './sidebar/SkillCard';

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

function getCategoryLabel(category) {
  const labels = {
    'core': 'Core',
    'research': 'Pesquisa',
    'engineering': 'Engenharia',
    'productivity': 'Produtividade',
    'design': 'Design',
    'memory': 'Memória',
    'other': 'Outros',
  };
  return labels[category] || category;
}

export default function RightSidebar({ stats, interactions }) {
  const { t } = useI18n();
  const { agents, agentsLoading, agentsError } = useAgents();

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

  // Agrupar agentes por categoria
  const agentsByCategory = agents.reduce((acc, agent) => {
    const cat = agent.category || 'other';
    if (!acc[cat]) acc[cat] = [];
    acc[cat].push(agent);
    return acc;
  }, {});

  const categoryOrder = ['core', 'research', 'engineering', 'productivity', 'design', 'memory', 'other'];

  return (
    <aside className="sidebar sidebar-right">
      <div className="sidebar-section">
        <div className="sidebar-section-header">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none"><path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/></svg>
          <span>{t('right.skills')}</span>
        </div>
        <div className="sidebar-section-content">
          {agentsLoading ? (
            <div style={{ padding: '12px', textAlign: 'center', color: 'var(--text-muted)' }}>
              {t('right.skills.loading')}
            </div>
          ) : agentsError ? (
            <div style={{ padding: '12px', textAlign: 'center', color: 'var(--accent-danger)' }}>
              {t('right.skills.error')}: {agentsError}
            </div>
          ) : (
            <div className="skills-grid">
              {categoryOrder.map(cat => {
                const catAgents = agentsByCategory[cat];
                if (!catAgents || catAgents.length === 0) return null;
                return (
                  <div key={cat} style={{ marginBottom: '16px' }}>
                    <div style={{ 
                      fontSize: '10px', 
                      fontWeight: 600, 
                      textTransform: 'uppercase', 
                      letterSpacing: '1px', 
                      color: 'var(--text-muted)',
                      marginBottom: '8px',
                      paddingLeft: '4px'
                    }}>
                      {getCategoryLabel(cat)}
                    </div>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
                      {catAgents.map(agent => (
                        <SkillCard key={agent.name} agent={agent} />
                      ))}
                    </div>
                  </div>
                );
              })}
              {agents.length === 0 && !agentsLoading && (
                <div style={{ padding: '12px', textAlign: 'center', color: 'var(--text-muted)' }}>
                  {t('right.skills.empty')}
                </div>
              )}
            </div>
          )}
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
              <StatCard key={s.key} stat={s} />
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