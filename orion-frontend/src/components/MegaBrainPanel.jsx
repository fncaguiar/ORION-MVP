import { useState } from 'react';
import useI18n from '../i18n';

export default function MegaBrainPanel({ data }) {
  const { t } = useI18n();
  const [open, setOpen] = useState(false);

  if (!data) return null;

  return (
    <div>
      <div className="mega-brain-toggle" onClick={() => setOpen(!open)}>
        {open ? '▾' : '▸'} {open ? t('megabrain.hide') : t('megabrain.show')} {t('megabrain.analysis')}
      </div>
      {open && (
        <div className="mega-brain-panel">
          {data.critic_view && (
            <div className="mega-brain-section">
              <div className="mega-brain-label critic">{t('megabrain.critic')}</div>
              <div className="mega-brain-text">{data.critic_view}</div>
            </div>
          )}
          {data.advocate_view && (
            <div className="mega-brain-section">
              <div className="mega-brain-label advocate">{t('megabrain.advocate')}</div>
              <div className="mega-brain-text">{data.advocate_view}</div>
            </div>
          )}
          {data.synthesis && (
            <div className="mega-brain-section">
              <div className="mega-brain-label synthesis">{t('megabrain.synthesis')}</div>
              <div className="mega-brain-text">{data.synthesis}</div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}