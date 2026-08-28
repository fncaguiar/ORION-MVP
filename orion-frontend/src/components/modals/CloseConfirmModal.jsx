import useI18n from '../../i18n';
import Modal from './Modal';

export default function CloseConfirmModal({ onClose, onExportAndClose }) {
  const { t } = useI18n();
  return (
    <Modal title={t('app.closeSession.modal')} onClose={onClose} maxWidth="440px">
      <p style={{ color: 'var(--text-secondary)', fontSize: '13px', textAlign: 'center' }}>
        {t('app.closeSession.text')}
      </p>
      <div style={{ display: 'flex', gap: '10px', justifyContent: 'center', marginTop: '8px' }}>
        <button className="modal-btn secondary" onClick={() => onExportAndClose(false)}>
          {t('app.closeSession.withoutSaving')}
        </button>
        <button className="modal-btn primary" onClick={() => onExportAndClose(true)}>
          {t('app.closeSession.exportAndClose')}
        </button>
      </div>
    </Modal>
  );
}
