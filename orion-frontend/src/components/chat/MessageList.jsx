import MessageBubble from './MessageBubble';
import TypingIndicator from './TypingIndicator';

export default function MessageList({
  messages, userInitial, playingMsgId, ttsLoading, onTTS, loading, messagesEnd,
}) {
  return (
    <div className="messages-container">
      {messages.map((msg, i) => (
        <MessageBubble
          key={msg.id || i}
          msg={msg}
          userInitial={userInitial}
          playingMsgId={playingMsgId}
          ttsLoading={ttsLoading}
          onTTS={onTTS}
        />
      ))}
      {loading && <TypingIndicator />}
      <div ref={messagesEnd} />
    </div>
  );
}
