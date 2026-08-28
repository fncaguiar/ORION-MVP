import useI18n from '../../i18n';
import Modal from './Modal';

export default function SettingsModal({
  selectedModel, onModelChange, allModels,
  megaBrainEnabled, onMegaBrainToggle,
  audioVolume, onVolumeChange,
  apiKeys, onApiKeysChange, apiKeysLoading,
  onSave, onClose,
}) {
  const { t } = useI18n();
  return (
    <Modal title={t('app.settings.title')} onClose={onClose} maxWidth="600px">
      <div className="settings-group"><label>{t('app.settings.defaultModel')}</label>
        <select value={selectedModel} onChange={e => onModelChange(e.target.value)}>
          {allModels.length > 0 ? allModels.map(m => <option key={m.id} value={m.id}>{m.name} ({m.group})</option>) : <option value={selectedModel}>{selectedModel}</option>}
        </select></div>
      <div className="settings-group"><label className="toggle-label"><input type="checkbox" checked={megaBrainEnabled} onChange={e => onMegaBrainToggle(e.target.checked)} /><span className="toggle-slider" /><span>Mega Brain</span></label></div>
      <div className="settings-group"><label>{t('app.settings.volume')}</label><div className="volume-row"><svg width="14" height="14" viewBox="0 0 24 24" fill="none"><path d="M3 9v6h4l5 5V4L7 9H3zm13.5 3A4.5 4.5 0 0014 8.5v7a4.47 4.47 0 002.5-3.5z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/></svg><input type="range" min="0" max="1" step="0.05" value={audioVolume} onChange={e => onVolumeChange(parseFloat(e.target.value))} className="volume-slider" /><span>{Math.round(audioVolume * 100)}%</span></div></div>
      <hr style={{ border: 'none', borderTop: '1px solid var(--border)' }} />
      {apiKeysLoading ? (
        <div style={{ textAlign: 'center', padding: '20px', color: 'var(--text-muted)' }}>
          {t('app.settings.apiKeys.loading')}
        </div>
      ) : (
        <>
          <div className="settings-group"><label>{t('app.settings.apiKeys.anthropic')}</label><input type="password" placeholder="sk-ant-..." value={apiKeys.anthropic} onChange={e => onApiKeysChange(p => ({ ...p, anthropic: e.target.value }))} /></div>
          <div className="settings-group"><label>{t('app.settings.apiKeys.ninerouter')}</label><input type="password" placeholder="sk-..." value={apiKeys.ninerouter} onChange={e => onApiKeysChange(p => ({ ...p, ninerouter: e.target.value }))} /></div>
          <button className="modal-btn primary" style={{ width: '100%' }} onClick={onSave}>{t('app.settings.saveBtn')}</button>
        </>
      )}
    </Modal>
  );
}
