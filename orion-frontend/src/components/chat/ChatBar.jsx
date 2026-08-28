import { useState, useRef } from 'react';

export default function ChatBar({
  t, isRecording, sttInterim, autoTts, loading,
  onSend, onWebFetch, onToggleMic, onConfirmSTT, onCancelSTT, onToggleAutoTts,
}) {
  const [chatInput, setChatInput] = useState('');
  const [urlInput, setUrlInput] = useState('');
  const [showUrlInput, setShowUrlInput] = useState(false);
  const inputRef = useRef(null);

  const sendChat = () => {
    if (!chatInput.trim() || loading) return;
    onSend(chatInput);
    setChatInput('');
    setTimeout(() => inputRef.current?.focus(), 50);
  };

  const webFetch = () => {
    onWebFetch(urlInput);
    setUrlInput('');
    setShowUrlInput(false);
  };

  return (
    <div className="chat-bar">
      {isRecording ? (
        <div className="stt-active-bar">
          <div className="stt-indicator">
            <div className={`stt-dot ${isRecording ? 'pulsing' : ''}`} />
            <span className="stt-live-text">{sttInterim || t('app.chat.listening')}</span>
          </div>
          <div className="stt-actions">
            <button className="stt-btn stop" onClick={onConfirmSTT} title={t('app.chat.confirm')}>
              <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M8 5v14l11-7z"/></svg>
            </button>
            <button className="stt-btn cancel" onClick={onCancelSTT} title={t('app.chat.cancel')}>
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M18 6L6 18M6 6l12 12"/></svg>
            </button>
          </div>
        </div>
      ) : (
        <div className="chat-bar-inner">
          <button className="chat-bar-btn"
            onClick={() => { setShowUrlInput(false); onToggleMic(); }}>
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <path d="M12 2a3 3 0 00-3 3v6a3 3 0 006 0V5a3 3 0 00-3-3z"/><path d="M19 10v1a7 7 0 01-14 0v-1M12 19v3"/>
            </svg>
          </button>
          <input ref={inputRef} className="chat-bar-input" placeholder={showUrlInput ? t('app.webFetch.placeholder') : t('app.chat.placeholder')} value={showUrlInput ? urlInput : chatInput}
            onChange={showUrlInput ? (e) => setUrlInput(e.target.value) : (e) => setChatInput(e.target.value)}
            onKeyDown={e => {
              if (e.key === 'Enter') {
                if (showUrlInput) { webFetch(); } else sendChat();
              }
            }} />
          <button className={`chat-bar-btn ${autoTts ? 'active' : ''}`}
            onClick={onToggleAutoTts}
            title={autoTts ? t('app.chat.autoTtsOff') : t('app.chat.autoTtsOn')}>
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <path d="M11 5L6 9H2v6h4l5 4V5z"/><path d="M15.54 8.46a5 5 0 010 7.07"/><path d="M19.07 4.93a10 10 0 010 14.14"/>
            </svg>
          </button>
          <button className="chat-bar-btn" onClick={() => setShowUrlInput(!showUrlInput)} title={t('app.webFetch.link')}>
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <path d="M10 13a5 5 0 007.54.54l3-3a5 5 0 00-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 00-7.54-.54l-3 3a5 5 0 007.07 7.07l1.71-1.71"/>
            </svg>
          </button>
          <button className="chat-bar-send" onClick={showUrlInput ? webFetch : sendChat} disabled={loading || (!chatInput.trim() && !urlInput.trim())}>
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none"><path d="M22 2L11 13M22 2l-7 20-4-9-9-4 20-7z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/></svg>
          </button>
        </div>
      )}
    </div>
  );
}
