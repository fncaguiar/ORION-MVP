import useI18n from '../../i18n';

export default function AgentCard({ agent }) {
  const { t } = useI18n();
  return (
    <div className="agent-item">
      <div className="agent-icon" style={{ color: agent.color }}>
        <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor"><path d={agent.d}/></svg>
      </div>
      <span className="agent-name">{t(`sidebar.agent.${agent.key}`)}</span>
      <div className="agent-status" style={{ background: agent.color }} />
    </div>
  );
}
