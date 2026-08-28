/**
 * Sanitização de HTML para prevenir XSS
 * Remove/escapa atributos perigosos e sanitiza URLs
 */

// Lista de protocolos permitidos em URLs
const ALLOWED_PROTOCOLS = ['http:', 'https:', 'mailto:', 'tel:'];

// Lista de atributos perigosos que devem ser removidos
const DANGEROUS_ATTRS = [
  'onload', 'onerror', 'onclick', 'onmouseover', 'onmouseout',
  'onkeydown', 'onkeyup', 'onkeypress', 'onfocus', 'onblur',
  'onchange', 'onsubmit', 'onreset', 'onselect', 'onresize',
  'onscroll', 'onunload', 'onabort', 'onbeforeunload'
];

// Tags permitidas
const ALLOWED_TAGS = [
  'p', 'br', 'strong', 'em', 'code', 'pre', 'hr',
  'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
  'ul', 'ol', 'li', 'blockquote',
  'a', 'img', 'table', 'thead', 'tbody', 'tr', 'th', 'td',
  'div', 'span', 'b', 'i', 'u', 's', 'del', 'ins'
];

// Atributos permitidos por tag
const ALLOWED_ATTRS = {
  'a': ['href', 'title', 'target', 'rel'],
  'img': ['src', 'alt', 'title', 'width', 'height'],
  'code': ['class'],
  'pre': ['class'],
  'h1': ['id'], 'h2': ['id'], 'h3': ['id'], 'h4': ['id'], 'h5': ['id'], 'h6': ['id'],
  'div': ['class', 'id'],
  'span': ['class', 'id'],
};

/**
 * Sanitiza uma URL - verifica se o protocolo é permitido
 */
export function sanitizeUrl(url) {
  if (!url || typeof url !== 'string') return '#';
  
  try {
    const parsed = new URL(url, window.location.origin);
    if (!ALLOWED_PROTOCOLS.includes(parsed.protocol)) {
      return '#';
    }
    // Prevenir javascript: e data: URIs
    if (parsed.protocol === 'javascript:' || parsed.protocol === 'data:') {
      return '#';
    }
    return parsed.href;
  } catch {
    return '#';
  }
}

/**
 * Sanitiza HTML - remove tags/atributos perigosos
 */
export function sanitizeHtml(html) {
  if (!html || typeof html !== 'string') return '';
  
  const parser = new DOMParser();
  const doc = parser.parseFromString(html, 'text/html');
  
  // Remover scripts e iframes
  doc.querySelectorAll('script, iframe, object, embed, form, input, button').forEach(el => el.remove());
  
  // Remover atributos perigosos
  doc.querySelectorAll('*').forEach(el => {
    DANGEROUS_ATTRS.forEach(attr => el.removeAttribute(attr));
    
    // Sanitizar href em links
    if (el.tagName === 'A' && el.hasAttribute('href')) {
      el.setAttribute('href', sanitizeUrl(el.getAttribute('href')));
      el.setAttribute('rel', 'noopener noreferrer');
      el.setAttribute('target', '_blank');
    }
    
    // Sanitizar src em imagens
    if (el.tagName === 'IMG' && el.hasAttribute('src')) {
      el.setAttribute('src', sanitizeUrl(el.getAttribute('src')));
    }
  });
  
  // Remover tags não permitidas
  doc.querySelectorAll('*').forEach(el => {
    if (!ALLOWED_TAGS.includes(el.tagName.toLowerCase())) {
      // Substituir pela versão de texto
      const text = document.createTextNode(el.textContent);
      el.parentNode.replaceChild(text, el);
    } else {
      // Filtrar atributos não permitidos
      const allowed = ALLOWED_ATTRS[el.tagName.toLowerCase()] || [];
      Array.from(el.attributes).forEach(attr => {
        if (!allowed.includes(attr.name.toLowerCase())) {
          el.removeAttribute(attr.name);
        }
      });
    }
  });
  
  return doc.body.innerHTML;
}

/**
 * Sanitiza markdown convertendo para HTML seguro
 */
export function markdownToHtml(markdown) {
  if (!markdown || typeof markdown !== 'string') return '';
  
  let html = markdown
    .replace(/&/g, '&')
    .replace(/</g, '<')
    .replace(/>/g, '>')
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.*?)\*/g, '<em>$1</em>')
    .replace(/`([^`]+)`/g, '<code>$1</code>')
    .replace(/---+/g, '<hr style="border:none;border-top:1px solid rgba(0,200,232,0.15);margin:10px 0"/>')
    .replace(/^### (.+)$/gm, '<h3 style="font-size:14px;margin:10px 0 4px">$1</h3>')
    .replace(/^## (.+)$/gm, '<h2 style="font-size:16px;margin:12px 0 6px">$1</h2>')
    .replace(/^# (.+)$/gm, '<h1 style="font-size:18px;margin:16px 0 8px">$1</h1>')
    .replace(/!\[([^\]]*)\]\(([^)]+)\)/g, (_, alt, src) => 
      `<img src="${sanitizeUrl(src)}" alt="${escapeHtml(alt)}" style="max-width:100%;height:auto"/>`
    )
    .replace(/\[([^\]]+)\]\(([^)]+)\)/g, (_, text, url) => 
      `<a href="${sanitizeUrl(url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(text)}</a>`
    )
    .replace(/^- (.+)$/gm, '<li style="margin-left:16px;list-style-type:disc">$1</li>')
    .replace(/^\d+\. (.+)$/gm, '<li style="margin-left:16px;list-style-type:decimal">$1</li>')
    .replace(/\n/g, '<br/>');
  
  return sanitizeHtml(html);
}

/**
 * Escape HTML básico
 */
export function escapeHtml(text) {
  if (!text || typeof text !== 'string') return '';
  return text
    .replace(/&/g, '&')
    .replace(/</g, '<')
    .replace(/>/g, '>')
    .replace(/"/g, '"')
    .replace(/'/g, '&#039;');
}