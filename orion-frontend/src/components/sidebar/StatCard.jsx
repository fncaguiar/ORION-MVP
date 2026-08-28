import useI18n from '../../i18n';

export default function StatCard({ stat }) {
  const { t } = useI18n();
  return (
    <div className="stat-card">
      <div className="stat-value" style={{ color: stat.color }}>{stat.value}</div>
      <div className="stat-label">{t(`right.stat.${stat.key}`)}</div>
    </div>
  );
}
