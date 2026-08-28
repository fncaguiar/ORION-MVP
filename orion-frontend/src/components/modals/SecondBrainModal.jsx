import { useEffect, useRef } from 'react';
import useI18n from '../../i18n';

export default function SecondBrainModal({ facts, onClose }) {
  const { t } = useI18n();
  const canvasRef = useRef(null);
  const animRef = useRef(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    let w = canvas.width = canvas.offsetWidth;
    let h = canvas.height = canvas.offsetHeight;
    const dots = facts.slice(0, 36).map((_, i) => {
      const angle = Math.random() * Math.PI * 2;
      const radius = 60 + (i % 6) * 30;
      const speed = 0.002 + Math.random() * 0.005;
      const phase = Math.random() * Math.PI * 2;
      const size = 2 + Math.random() * 3;
      return { angle, radius, speed, phase, size, offset: Math.random() * 100 };
    });
    let time = 0;
    const draw = () => {
      time++;
      ctx.clearRect(0, 0, w, h);
      const cx = w / 2, cy = h / 2;
      for (let r = 60; r <= 210; r += 30) {
        ctx.beginPath();
        ctx.arc(cx, cy, r, 0, Math.PI * 2);
        ctx.strokeStyle = `rgba(0, 200, 232, ${0.04 + (r - 60) / 600})`;
        ctx.lineWidth = 0.5;
        ctx.stroke();
      }
      dots.forEach((d, i) => {
        d.angle += d.speed;
        const x = cx + Math.cos(d.angle) * d.radius;
        const y = cy + Math.sin(d.angle) * d.radius;
        const pulse = 0.6 + 0.4 * Math.sin(time * 0.02 + d.phase);
        ctx.beginPath();
        ctx.arc(x, y, d.size * pulse, 0, Math.PI * 2);
        const dot = facts[i];
        ctx.fillStyle = dot
          ? `rgba(0, 200, 232, ${0.4 + 0.6 * pulse})`
          : `rgba(0, 200, 232, 0.08)`;
        ctx.fill();
        if (dot && i < dots.length - 1) {
          const next = dots[i + 1];
          const nx = cx + Math.cos(next.angle) * next.radius;
          const ny = cy + Math.sin(next.angle) * next.radius;
          const dist = Math.hypot(nx - x, ny - y);
          if (dist < 180) {
            ctx.beginPath();
            ctx.moveTo(x, y);
            ctx.lineTo(nx, ny);
            ctx.strokeStyle = `rgba(0, 200, 232, ${0.06 * (1 - dist / 180)})`;
            ctx.lineWidth = 0.5;
            ctx.stroke();
          }
        }
      });
      const grad = ctx.createRadialGradient(cx, cy, 0, cx, cy, 40);
      grad.addColorStop(0, 'rgba(0, 200, 232, 0.2)');
      grad.addColorStop(1, 'rgba(0, 200, 232, 0)');
      ctx.beginPath();
      ctx.arc(cx, cy, 40, 0, Math.PI * 2);
      ctx.fillStyle = grad;
      ctx.fill();
      animRef.current = requestAnimationFrame(draw);
    };
    draw();
    const onResize = () => { w = canvas.width = canvas.offsetWidth; h = canvas.height = canvas.offsetHeight; };
    window.addEventListener('resize', onResize);
    return () => { cancelAnimationFrame(animRef.current); window.removeEventListener('resize', onResize); };
  }, [facts]);

  return (
    <div className="second-brain-fullscreen">
      <div className="second-brain-header">
        <div>
          <svg width="20" height="20" viewBox="0 0 24 24" fill="var(--accent)" style={{ marginRight: '10px' }}>
            <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z"/>
          </svg>
          <span className="second-brain-title">{t('app.secondBrain.title')}</span>
        </div>
        <button className="second-brain-close" onClick={onClose}>
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none"><path d="M18 6L6 18M6 6l12 12" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/></svg>
        </button>
      </div>
      <div className="second-brain-content">
        <div className="second-brain-orbital">
          <canvas ref={canvasRef} className="second-brain-canvas" />
          <div className="orbital-core">
            <div className="orbital-core-inner">
              <div className="orbital-stats">
                <div className="orbital-stat-value">{facts.length}</div>
                <div className="orbital-stat-label">{t('app.secondBrain.liveFacts')}</div>
              </div>
            </div>
          </div>
        </div>
        <div className="second-brain-facts">
          <h3>{t('app.secondBrain.storedFacts')} ({facts.length})</h3>
          <div className="facts-scroll">
            {facts.length === 0 ? (
              <p style={{ color: 'var(--text-muted)', textAlign: 'center', padding: '30px' }}>
                {t('app.secondBrain.empty')}
              </p>
            ) : (
              facts.map((f, i) => (
                <div key={i} className="fact-card">
                  <div className="fact-category">{f.category || t('app.secondBrain.general')}</div>
                  <div className="fact-key">{f.key}</div>
                  <div className="fact-value">{f.value}</div>
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
