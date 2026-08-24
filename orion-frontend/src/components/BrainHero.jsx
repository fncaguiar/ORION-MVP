import { useEffect, useRef } from 'react';

const ICONS = [
  { label: 'Chat', d: 'M20 2H4c-1.1 0-2 .9-2 2v18l4-4h14c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2z' },
  { label: 'Mem', d: 'M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z' },
  { label: 'Voz', d: 'M12 14c1.66 0 3-1.34 3-3V5c0-1.66-1.34-3-3-3S9 3.34 9 5v6c0 1.66 1.34 3 3 3zm5.91-3c-.49 0-.9.36-.98.85C16.52 14.2 14.47 16 12 16s-4.52-1.8-4.93-4.15a.998.998 0 00-.98-.85c-.61 0-1.09.54-1 1.14.49 3 2.89 5.35 5.91 5.78V20c0 .55.45 1 1 1s1-.45 1-1v-2.08a6.993 6.993 0 005.91-5.78c.1-.6-.39-1.14-1-1.14z' },
  { label: 'MB', d: 'M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-1 17.93c-3.95-.49-7-3.85-7-7.93 0-.62.08-1.21.21-1.79L9 15v1c0 1.1.9 2 2 2v1.93zm7.1-2.54c-.26-.81-1-1.39-1.9-1.39h-1v-3c0-.55-.45-1-1-1H8v-2h2c.55 0 1-.35 1-1V7h2c1.1 0 2-.9 2-2v-.41c2.93 1.19 5 4.06 5 7.41 0 2.08-.8 4.07-2.1 5.49z' },
  { label: 'Dados', d: 'M19 3H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zM9 17H7v-7h2v7zm4 0h-2V7h2v10zm4 0h-2v-4h2v4z' },
];

const BRAIN_NODES = [
  { x: -28, y: -22 }, { x: -18, y: -10 }, { x: -32, y: 5 }, { x: -22, y: 18 }, { x: -12, y: 28 },
  { x: 28, y: -22 }, { x: 18, y: -10 }, { x: 32, y: 5 }, { x: 22, y: 18 }, { x: 12, y: 28 },
  { x: 0, y: -32 }, { x: 0, y: 0 },
];

export default function BrainHero({ active = false }) {
  const canvasRef = useRef(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    let animId, t = 0;

    const synapseNodes = Array.from({ length: 30 }, () => ({
      src: Math.floor(Math.random() * BRAIN_NODES.length),
      dst: Math.floor(Math.random() * BRAIN_NODES.length),
      phase: Math.random(),
      speed: 0.003 + Math.random() * 0.015,
    }));

    const resize = () => {
      canvas.width = canvas.parentElement.offsetWidth;
      canvas.height = canvas.parentElement.offsetHeight;
    };
    resize();
    window.addEventListener('resize', resize);

    const draw = () => {
      t += 0.015;
      const w = canvas.width, h = canvas.height, cx = w / 2, cy = h / 2;
      const I = active ? 2.8 : 0.45;

      ctx.clearRect(0, 0, w, h);

      // Radial glow
      const g = ctx.createRadialGradient(cx, cy, 20, cx, cy, 220);
      g.addColorStop(0, `rgba(0,210,255,${0.12 * I})`);
      g.addColorStop(0.5, `rgba(0,100,255,${0.03 * I})`);
      g.addColorStop(1, 'transparent');
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.arc(cx, cy, 220, 0, Math.PI * 2);
      ctx.fill();

      // Pulse rings
      for (let i = 0; i < 4; i++) {
        const r = 80 + i * 33 + Math.sin(t * (2 + i) * (active ? 3 : 1)) * 8 * I;
        ctx.beginPath();
        ctx.arc(cx, cy, r, 0, Math.PI * 2);
        ctx.strokeStyle = `rgba(0,200,255,${(0.1 - i * 0.02) * I})`;
        ctx.lineWidth = 0.8;
        ctx.stroke();
      }

      // Outer rotating ring
      ctx.save();
      ctx.translate(cx, cy);
      ctx.rotate(t * (active ? 0.4 : 0.06));
      ctx.beginPath();
      ctx.arc(0, 0, 155, 0, Math.PI * 2);
      ctx.strokeStyle = `rgba(0,200,255,${0.06 * I})`;
      ctx.lineWidth = 0.8;
      ctx.setLineDash([6, 18]);
      ctx.stroke();
      ctx.setLineDash([]);
      ctx.restore();

      // Brain shape
      ctx.save();
      ctx.translate(cx, cy);

      ctx.beginPath();
      ctx.moveTo(0, -50);
      ctx.bezierCurveTo(-36, -56, -66, -36, -60, -4);
      ctx.bezierCurveTo(-58, 12, -50, 28, -38, 38);
      ctx.bezierCurveTo(-28, 48, -12, 54, 0, 52);
      ctx.bezierCurveTo(12, 54, 28, 48, 38, 38);
      ctx.bezierCurveTo(50, 28, 58, 12, 60, -4);
      ctx.bezierCurveTo(66, -36, 38, -55, 0, -50);
      ctx.closePath();

      const bg = ctx.createLinearGradient(-60, -50, 60, 50);
      bg.addColorStop(0, `rgba(0,160,255,${0.1 * I})`);
      bg.addColorStop(0.5, `rgba(0,100,255,${0.05 * I})`);
      bg.addColorStop(1, `rgba(0,180,255,${0.08 * I})`);
      ctx.fillStyle = bg;
      ctx.fill();
      ctx.strokeStyle = `rgba(0,200,255,${0.3 * I})`;
      ctx.lineWidth = 1.2;
      ctx.stroke();

      // Folds
      for (let i = -3; i <= 3; i++) {
        ctx.beginPath();
        ctx.moveTo(i * 8, -40);
        ctx.bezierCurveTo(i * 8 - 12, -20, i * 8 - 14, 0, i * 8 - 8, 20);
        ctx.strokeStyle = `rgba(0,200,255,${0.08 * I})`;
        ctx.lineWidth = 0.5;
        ctx.stroke();
      }

      // Center line
      ctx.beginPath();
      ctx.moveTo(0, -48);
      ctx.lineTo(0, 46);
      ctx.strokeStyle = `rgba(0,200,255,${0.08 * I})`;
      ctx.lineWidth = 0.5;
      ctx.stroke();

      // Nodes
      BRAIN_NODES.forEach((n, i) => {
        const p = Math.sin(t * 3 + i) * 0.6 + 0.6;
        const r = 1.2 + p * 2.5 * I;
        ctx.beginPath();
        ctx.arc(n.x, n.y, r, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(0,230,255,${(0.3 + p * 0.5) * I})`;
        ctx.fill();
      });

      // Synapses
      synapseNodes.forEach(s => {
        s.phase += active ? s.speed * 5 : s.speed;
        if (s.phase > 1) { s.phase = 0; s.speed = 0.003 + Math.random() * (active ? 0.07 : 0.02); }
        const src = BRAIN_NODES[s.src % BRAIN_NODES.length];
        const dst = BRAIN_NODES[s.dst % BRAIN_NODES.length];
        if (!src || !dst) return;
        const x = src.x + (dst.x - src.x) * s.phase;
        const y = src.y + (dst.y - src.y) * s.phase;
        ctx.beginPath();
        ctx.moveTo(src.x, src.y);
        ctx.lineTo(dst.x, dst.y);
        ctx.strokeStyle = `rgba(0,200,255,${0.02 * I})`;
        ctx.lineWidth = 0.3;
        ctx.stroke();
        ctx.beginPath();
        ctx.arc(x, y, 1.8 * I, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(0,255,255,${0.8 * I})`;
        ctx.fill();
      });

      ctx.restore();

      // Floating icons
      ICONS.forEach((icon, i) => {
        const angle = (i / ICONS.length) * Math.PI * 2 - Math.PI / 2 + t * (active ? 0.35 : 0.1);
        const ix = cx + Math.cos(angle) * 145;
        const iy = cy + Math.sin(angle) * 145;

        ctx.beginPath();
        ctx.arc(ix, iy, 15, 0, Math.PI * 2);
        ctx.fillStyle = 'rgba(0, 18, 50, 0.7)';
        ctx.fill();
        ctx.strokeStyle = `rgba(0,200,255,${0.35 * I})`;
        ctx.lineWidth = 0.8;
        ctx.stroke();

        ctx.save();
        ctx.translate(ix, iy);
        ctx.scale(0.55, 0.55);
        ctx.fillStyle = `rgba(0,210,255,${0.7 * I})`;
        ctx.fill(new Path2D(icon.d));
        ctx.restore();
      });

      animId = requestAnimationFrame(draw);
    };
    draw();
    return () => { cancelAnimationFrame(animId); window.removeEventListener('resize', resize); };
  }, [active]);

  return (
    <canvas ref={canvasRef} style={{
      position: 'absolute',
      inset: 0,
      width: '100%',
      height: '100%',
      opacity: active ? 0.95 : 0.7,
      transition: 'opacity 0.6s',
      pointerEvents: 'none',
    }} />
  );
}