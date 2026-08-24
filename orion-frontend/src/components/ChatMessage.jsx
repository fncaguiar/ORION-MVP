import MegaBrainPanel from './MegaBrainPanel';

export default function ChatMessage({ message }) {
  const isUser = message.role === 'user';

  const renderContent = (text) => {
    if (!text || typeof text !== 'string') return { __html: '' };
    const escaped = text
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;');
    const markdown = escaped
      .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
      .replace(/\*(.*?)\*/g, '<em>$1</em>')
      .replace(/`([^`]+)`/g, '<code>$1</code>')
      .replace(/---+/g, '<hr style="border:none;border-top:1px solid rgba(0,200,232,0.15);margin:10px 0"/>')
      .replace(/^### (.+)$/gm, '<h3 style="font-size:14px;margin:10px 0 4px">$1</h3>')
      .replace(/\n/g, '<br/>');
    return { __html: markdown };
  };

  return (
    <div className={`message ${isUser ? 'user' : 'assistant'}`}>
      <div className="message-avatar">
        {isUser ? 'U' : 'O'}
      </div>
      <div className="message-content" dangerouslySetInnerHTML={renderContent(message.text || message.content)} />
      {message.megaBrain && <MegaBrainPanel data={message.megaBrain} />}
    </div>
  );
}