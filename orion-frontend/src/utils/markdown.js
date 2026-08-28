export function renderMarkdown(text) {
  if (!text || typeof text !== 'string') return '';
  return text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
    .replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer" style="color:var(--accent);text-decoration:underline;word-break:break-all">$1</a>')
    .replace(/^- (.+)$/gm, '<li style="margin-left:16px;list-style-type:disc">$1</li>')
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.*?)\*/g, '<em>$1</em>')
    .replace(/`([^`]+)`/g, '<code>$1</code>')
    .replace(/---+/g, '<hr style="border:none;border-top:1px solid rgba(0,200,232,0.15);margin:10px 0"/>')
    .replace(/\n/g, '<br/>');
}
