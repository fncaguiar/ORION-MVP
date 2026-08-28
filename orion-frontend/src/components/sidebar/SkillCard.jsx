export default function SkillCard({ agent }) {
  return (
    <div className="skill-card">
      <div className="skill-icon" style={{ color: agent.color, borderColor: `${agent.color}33` }}>
        <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor"><path d={agent.icon}/></svg>
      </div>
      <div className="skill-info">
        <div className="skill-name">{agent.name.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase())}</div>
        <div className="skill-desc">{agent.description}</div>
      </div>
    </div>
  );
}
