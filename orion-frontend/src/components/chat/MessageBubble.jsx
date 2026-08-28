import MegaBrainPanel from '../MegaBrainPanel';
import { renderMarkdown } from '../../utils/markdown';

export default function MessageBubble({ msg, userInitial, playingMsgId, ttsLoading, onTTS }) {
  const avatar = msg.role === 'user' ? userInitial : msg.role === 'error' ? '!' : 'O';

  return (
    <div className={`msg ${msg.role}`}>
      <div className="msg-avatar">{avatar}</div>
      <div className="msg-body">
        <div className="msg-content" dangerouslySetInnerHTML={{ __html: renderMarkdown(msg.text) }} />
        {msg.modelUsed && <div className="msg-model">{msg.modelUsed}</div>}
        {msg.megaBrain && <MegaBrainPanel data={msg.megaBrain} />}
        {msg.role === 'assistant' && (
          <div className="msg-actions">
            <button
              className={`msg-tts ${playingMsgId === msg.id ? 'active' : ''} ${ttsLoading && playingMsgId !== msg.id ? 'loading' : ''}`}
              onClick={() => onTTS(msg.text, msg.id)}
              disabled={!!ttsLoading}
            >
              <svg width="13" height="13" viewBox="0 0 24 24" fill="currentColor">
                {playingMsgId === msg.id
                  ? <path d="M6 4h4v16H6V4zm8 0h4v16h-4V4z"/>
                  : <path d="M8 5v14l11-7z"/>}
              </svg>
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
