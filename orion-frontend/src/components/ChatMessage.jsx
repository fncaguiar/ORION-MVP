import MegaBrainPanel from './MegaBrainPanel';
import { markdownToHtml } from '../utils/sanitize';

export default function ChatMessage({ message }) {
  const isUser = message.role === 'user';

  const renderContent = (text) => {
    if (!text || typeof text !== 'string') return { __html: '' };
    const html = markdownToHtml(text);
    return { __html: html };
  };

  return (
    <div className={`message ${message.role === 'user' ? 'user' : 'assistant'}`}>
      <div className="message-avatar">
        {isUser ? 'U' : 'O'}
      </div>
      <div className="message-content" dangerouslySetInnerHTML={renderContent(message.text || message.content)} />
      {message.megaBrain && <MegaBrainPanel data={message.megaBrain} />}
    </div>
  );
}