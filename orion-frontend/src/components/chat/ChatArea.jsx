import BrainHero from '../BrainHero';
import MessageList from './MessageList';
import ChatBar from './ChatBar';

export default function ChatArea({
  t, user, thinking, loading, messages,
  playingMsgId, ttsLoading, messagesEnd,
  isRecording, sttInterim, autoTts,
  onTTS, onStopTTS, onSend, onWebFetch,
  onToggleMic, onConfirmSTT, onCancelSTT, onToggleAutoTts,
}) {
  const hasMessages = messages.length > 0;
  const hour = new Date().getHours();
  const greeting = hour < 12 ? t('app.greeting.morning') : hour < 18 ? t('app.greeting.afternoon') : t('app.greeting.evening');
  const userInitial = user[0]?.toUpperCase();

  return (
    <div className="brain-chat-container">
      <BrainHero active={thinking} />

      {!hasMessages && !loading && (
        <div className="morning-card">
          <div className="morning-greeting">{greeting}, {user}!</div>
          <div className="morning-motivation">{t('app.greeting.motivation')}</div>
        </div>
      )}

      {playingMsgId && (
        <div className="tts-bar">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none"><path d="M3 9v6h4l5 5V4L7 9H3zm13.5 3A4.5 4.5 0 0014 8.5v7a4.47 4.47 0 002.5-3.5z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/></svg>
          <span className="tts-bar-text">{t('app.tts.playing')}</span>
          <button className="tts-bar-stop" onClick={onStopTTS}>
            <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor"><path d="M6 6h12v12H6z"/></svg>
          </button>
        </div>
      )}

      {hasMessages && (
        <MessageList
          messages={messages}
          userInitial={userInitial}
          playingMsgId={playingMsgId}
          ttsLoading={ttsLoading}
          onTTS={onTTS}
          loading={loading}
          messagesEnd={messagesEnd}
        />
      )}

      <ChatBar
        t={t}
        isRecording={isRecording}
        sttInterim={sttInterim}
        autoTts={autoTts}
        loading={loading}
        onSend={onSend}
        onWebFetch={onWebFetch}
        onToggleMic={onToggleMic}
        onConfirmSTT={onConfirmSTT}
        onCancelSTT={onCancelSTT}
        onToggleAutoTts={onToggleAutoTts}
      />
    </div>
  );
}
