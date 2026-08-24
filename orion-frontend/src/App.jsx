import { useState, useEffect, useRef } from 'react';
import ParticleBackground from './components/ParticleBackground';
import BrainHero from './components/BrainHero';
import LeftSidebar from './components/LeftSidebar';
import RightSidebar from './components/RightSidebar';
import LoginScreen from './components/LoginScreen';
import MegaBrainPanel from './components/MegaBrainPanel';
import useI18n from './i18n';
import './styles/global.css';

const API = 'http://localhost:8000';

function App() {
  const { t, locale, setLocale } = useI18n();
  const [user, setUser] = useState(localStorage.getItem('orion_user') || '');
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [thinking, setThinking] = useState(false);
  const [selectedModel, setSelectedModel] = useState(localStorage.getItem('orion_model') || 'claude-opus-5');
  const [megaBrainEnabled, setMegaBrainEnabled] = useState(true);
  const [activeSession, setActiveSession] = useState(null);
  const [sessions, setSessions] = useState([]);
  const [allModels, setAllModels] = useState([]);
  const [isRecording, setIsRecording] = useState(false);
    const [sttInterim, setSttInterim] = useState('');
  const [showUrlInput, setShowUrlInput] = useState(false);
  const [showSettings, setShowSettings] = useState(false);
  const [showSecondBrain, setShowSecondBrain] = useState(false);
  const [showCloseConfirm, setShowCloseConfirm] = useState(false);
  const [pendingCloseSession, setPendingCloseSession] = useState(null);
  const [secondBrainFacts, setSecondBrainFacts] = useState([]);
  const [audioVolume, setAudioVolume] = useState(0.7);
  const [playingMsgId, setPlayingMsgId] = useState(null);
  const [ttsLoading, setTtsLoading] = useState(false);
  const [autoTts, setAutoTts] = useState(() => localStorage.getItem('orion_auto_tts') !== '0');
  const [chatInput, setChatInput] = useState('');
  const [urlInput, setUrlInput] = useState('');
  const [editingTitle, setEditingTitle] = useState('');
  const [stats, setStats] = useState(null);
  const [interactions, setInteractions] = useState(null);
  const [toast, setToast] = useState(null);

  const [apiKeys, setApiKeys] = useState({
    anthropic: localStorage.getItem('orion_apikey_anthropic') || '',
    ninerouter: localStorage.getItem('orion_apikey_ninerouter') || '',
  });

  const messagesEnd = useRef(null);
  const audioRef = useRef(null);
  const inputRef = useRef(null);
  const streamRef = useRef(null);
  const canvasRef = useRef(null);
  const animRef = useRef(null);

  useEffect(() => { fetchSessions(); fetchModels(); fetchStats(); fetchInteractions(); }, []);
  useEffect(() => { messagesEnd.current?.scrollIntoView({ behavior: 'smooth' }); }, [messages]);
  useEffect(() => { localStorage.setItem('orion_model', selectedModel); }, [selectedModel]);
  useEffect(() => { localStorage.setItem('orion_auto_tts', autoTts ? '1' : '0'); }, [autoTts]);

  useEffect(() => {
    if (!showSecondBrain || !canvasRef.current) return;
    const canvas = canvasRef.current;
    const ctx = canvas.getContext('2d');
    let w = canvas.width = canvas.offsetWidth;
    let h = canvas.height = canvas.offsetHeight;
    const dots = secondBrainFacts.slice(0, 36).map((_, i) => {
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
        const dot = secondBrainFacts[i];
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
  }, [showSecondBrain, secondBrainFacts]);

  const fetchSessions = async () => {
    try {
      const res = await fetch(`${API}/sessions`);
      const data = await res.json();
      setSessions(Array.isArray(data) ? data : (data.sessions || []));
    } catch { showToast('Failed to load sessions'); }
  };

  const fetchModels = async () => {
    try {
      const res = await fetch(`${API}/models`);
      const data = await res.json();
      const groups = data.models || data;
      const all = [];
      for (const [group, models] of Object.entries(groups)) {
        models.forEach(m => all.push({ ...m, group }));
      }
      setAllModels(all);
    } catch { setAllModels([]); showToast('Failed to load models'); }
  };

  const fetchSecondBrain = async () => {
    try {
      const res = await fetch(`${API}/facts`);
      const data = await res.json();
      setSecondBrainFacts(data.facts || []);
    } catch { setSecondBrainFacts([]); showToast('Failed to load Second Brain facts'); }
  };

  const fetchStats = async () => {
    try {
      const res = await fetch(`${API}/stats`);
      if (res.ok) setStats(await res.json());
    } catch { showToast('Failed to load statistics'); }
  };

  const fetchInteractions = async () => {
    try {
      const res = await fetch(`${API}/recent?limit=5`);
      if (res.ok) {
        const data = await res.json();
        setInteractions(data.interactions || []);
      }
    } catch { showToast('Failed to load recent interactions'); }
  };

  const showToast = (msg) => {
    setToast(msg);
    setTimeout(() => setToast(null), 4000);
  };

  const handleMediaRecorder = () => {
    if (isRecording) { cancelSTT(); return; }
    startWhisperRecording();
  };

  const startWhisperRecording = async () => {
    setIsRecording(true);
    setSttInterim('');
    let stream, audioCtx;
    try {
      stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    } catch {
      setIsRecording(false);
      showToast(t('app.chat.micDenied'));
      return;
    }
    const mr = new MediaRecorder(stream);
    const chunks = [];
    mr.ondataavailable = e => { if (e.data.size > 0) chunks.push(e.data); };

    mr.onstop = async () => {
      if (streamRef.current?.stopTimer) clearInterval(streamRef.current.stopTimer);
      stream.getTracks().forEach(tr => tr.stop());
      if (audioCtx) audioCtx.close().catch(() => {});
      streamRef.current = null;
      if (chunks.length === 0) { setIsRecording(false); return; }
      const blob = new Blob(chunks, { type: 'audio/webm' });
      if (blob.size === 0) { setIsRecording(false); return; }
      setSttInterim(t('app.chat.transcribing'));
      try {
        const fd = new FormData();
        fd.append('audio', blob, 'audio.webm');
        const res = await fetch(`${API}/voice/speech-to-text`, { method: 'POST', body: fd });
        if (res.ok) {
          const data = await res.json();
          setIsRecording(false);
          setSttInterim('');
          const text = (data.text || '').trim();
          if (text) handleSend(text);
        } else {
          setIsRecording(false); setSttInterim('');
          showToast('Speech-to-text failed');
        }
      } catch {
        setIsRecording(false); setSttInterim('');
        showToast('Speech-to-text failed');
      }
    };

    mr.start();
    const stopTimer = setInterval(() => { if (mr.state === 'recording') mr.stop(); }, 30000);
    streamRef.current = { mr, stopTimer };

    try {
      audioCtx = new (window.AudioContext || window.webkitAudioContext)();
      const analyser = audioCtx.createAnalyser();
      audioCtx.createMediaStreamSource(stream).connect(analyser);
      analyser.fftSize = 1024;
      const data = new Uint8Array(analyser.fftSize);
      let silentMs = 0;
      const SILENCE_MS = 2200;
      const silenceTimer = setInterval(() => {
        analyser.getByteTimeDomainData(data);
        let sum = 0;
        for (let i = 0; i < data.length; i++) {
          const v = (data[i] - 128) / 128;
          sum += v * v;
        }
        const rms = Math.sqrt(sum / data.length);
        if (rms < 0.015) {
          silentMs += 250;
          if (silentMs >= SILENCE_MS && mr.state === 'recording') mr.stop();
        } else {
          silentMs = 0;
        }
      }, 250);
      if (streamRef.current) streamRef.current.stopTimer = silenceTimer;
    } catch {}
  };

  const stopSTT = () => {
    if (streamRef.current?.stopTimer) clearInterval(streamRef.current.stopTimer);
    streamRef.current = null;
    setIsRecording(false);
  };

  const cancelSTT = () => {
    const cur = streamRef.current;
    if (cur?.mr) {
      cur.mr.onstop = null;
      try { cur.mr.stop(); } catch {}
      if (cur.stopTimer) clearInterval(cur.stopTimer);
    }
    stopSTT();
    setSttInterim('');
    setIsRecording(false);
  };

  const confirmSTT = () => {
    if (streamRef.current?.mr && streamRef.current.mr.state === 'recording') {
      if (streamRef.current.stopTimer) clearInterval(streamRef.current.stopTimer);
      streamRef.current.mr.stop();
      return;
    }
  };

  const handleSend = async (text) => {
    if (!text || loading) return;
    const userMsg = { role: 'user', text, id: Date.now(), timestamp: Date.now() };
    setMessages(prev => [...prev, userMsg]);
    setLoading(true);
    setThinking(true);

    try {
      const res = await fetch(`${API}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          text, model: selectedModel || null,
          session_id: activeSession?.id || null,
          user_name: user || 'User',
          use_mega_brain: megaBrainEnabled,
        }),
      });
      if (!res.ok) throw new Error((await res.text()).substring(0, 200));

      const data = await res.json();
      const replyText = typeof data.response === 'string' ? data.response : JSON.stringify(data.response || '');
      const replyMsgId = 'm_' + Date.now();
      setMessages(prev => [...prev, {
        role: 'assistant', text: replyText,
        megaBrain: data.mega_brain || null,
        modelUsed: data.model_used || '', id: replyMsgId, timestamp: Date.now(),
      }]);
      if (activeSession?.id) fetchSessions();
      if (autoTts && replyText) handleTTS(replyText, replyMsgId);
    } catch (err) {
      setMessages(prev => [...prev, { role: 'error', text: t('app.error.prefix') + (err.message || t('app.error.generic')), id: 'e_' + Date.now() }]);
    } finally { setLoading(false); setThinking(false); }
  };

  const handleTTS = async (text, msgId) => {
    if (playingMsgId === msgId) {
      audioRef.current?.pause();
      setPlayingMsgId(null);
      return;
    }
    if (playingMsgId && playingMsgId !== msgId) {
      audioRef.current?.pause();
    }
    setTtsLoading(true);
    try {
      const res = await fetch(`${API}/voice/text-to-speech`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text }),
      });
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      if (audioRef.current) {
        audioRef.current.src = url;
        audioRef.current.volume = audioVolume;
        await audioRef.current.play();
        setPlayingMsgId(msgId);
        audioRef.current.onended = () => setPlayingMsgId(null);
        audioRef.current.onpause = () => setPlayingMsgId(null);
      }
    } catch { showToast('Failed to generate speech'); } finally { setTtsLoading(false); }
  };

  const handleStopTTS = () => {
    if (audioRef.current) {
      audioRef.current.pause();
      audioRef.current.currentTime = 0;
      setPlayingMsgId(null);
    }
  };

  const handleSelectSession = async (session) => {
    setActiveSession(session);
    setEditingTitle(session.title || '');
    setMessages([]);
    try {
      const res = await fetch(`${API}/sessions/${session.id}/history`);
      const data = await res.json();
      setMessages((data.messages || []).map(m => ({
        role: m.role || 'assistant',
        text: typeof m.content === 'string' ? m.content : JSON.stringify(m.content || ''),
        timestamp: m.timestamp || Date.now(), id: 'h_' + Math.random(),
      })));
    } catch { showToast('Failed to load session history'); }
  };

  const handleRenameSession = async (newTitle) => {
    setEditingTitle(newTitle);
    if (!activeSession) return;
    setActiveSession(prev => ({ ...prev, title: newTitle }));
    try {
      await fetch(`${API}/sessions/${activeSession.id}`, {
        method: 'PUT', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ title: newTitle }),
      });
      fetchSessions();
    } catch { showToast('Failed to rename session'); }
  };

  const handleExportAndClose = (exportHistory = true) => {
    const session = activeSession || pendingCloseSession;
    const untitled = t('sidebar.untitled');
    if (exportHistory && session) {
      const allText = messages.map(m => `[${m.role}]: ${m.text}`).join('\n');
      fetch(`${API}/remember`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          category: 'session_history',
          key: session.id,
          value: `${t('app.send.sessionPrefix')} ${session.title || untitled}\n${allText.substring(0, 5000)}`,
        }),
      }).catch(() => {});
    }
    if (session?.id) {
      fetch(`${API}/sessions/${session.id}`, { method: 'DELETE' }).catch(() => {});
    }
    setActiveSession(null);
    setMessages([]);
    setShowCloseConfirm(false);
    setPendingCloseSession(null);
    setEditingTitle('');
    fetchSessions();
  };

  const handleCloseSession = (session) => {
    if (activeSession?.id === session?.id) {
      setPendingCloseSession(session);
      setShowCloseConfirm(true);
    } else {
      fetch(`${API}/sessions/${session.id}`, { method: 'DELETE' })
        .then(() => fetchSessions())
        .catch(() => {});
    }
  };

  const handleShareSession = async () => {
    if (!activeSession) return;
    const allText = messages.map(m => `[${m.role}]: ${m.text}`).join('\n');
    try {
      await fetch(`${API}/remember`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          category: 'shared_backup',
          key: `backup_${activeSession.id}`,
          value: `${t('app.send.backupTitle')} ` + (activeSession.title || t('sidebar.untitled')) + '\n\n' + allText.substring(0, 10000),
        }),
      });
      fetchSessions();
    } catch { showToast('Failed to share session'); }
  };

  const handleSaveApiKeys = () => {
    Object.entries(apiKeys).forEach(([key, value]) => {
      if (value) localStorage.setItem(`orion_apikey_${key}`, value);
    });
    setShowSettings(false);
  };

  const handleLogout = () => {
    localStorage.removeItem('orion_user');
    setUser('');
  };

  const sendChat = () => {
    if (!chatInput.trim() || loading) return;
    handleSend(chatInput);
    setChatInput('');
    setTimeout(() => inputRef.current?.focus(), 50);
  };

  const webFetch = async () => {
    const trimmed = urlInput.trim();
    if (!trimmed || loading) return;
    handleSend(t('app.webFetch.prompt') + trimmed);
    try {
      const res = await fetch(`${API}/web-fetch`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url: trimmed }),
      });
      if (res.ok) {
        const data = await res.json();
        const content = data.title ? `**${data.title}**\n\n${data.summary}` : data.summary;
        setMessages(prev => [...prev, { role: 'assistant', text: content, id: 'wf_' + Date.now(), timestamp: Date.now() }]);
      }
    } catch { showToast('Failed to fetch URL content'); }
    setUrlInput('');
  };

  const renderHTML = (text) => {
    if (!text || typeof text !== 'string') return '';
    return text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      .replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer" style="color:var(--accent);text-decoration:underline;word-break:break-all">$1</a>')
      .replace(/^- (.+)$/gm, '<li style="margin-left:16px;list-style-type:disc">$1</li>')
      .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
      .replace(/\*(.*?)\*/g, '<em>$1</em>')
      .replace(/`([^`]+)`/g, '<code>$1</code>')
      .replace(/---+/g, '<hr style="border:none;border-top:1px solid rgba(0,200,232,0.15);margin:10px 0"/>')
      .replace(/\n/g, '<br/>');
  };

  if (!user) return <LoginScreen onLogin={setUser} />;

  const hasMessages = messages.length > 0;
  const hour = new Date().getHours();
  const greeting = hour < 12 ? t('app.greeting.morning') : hour < 18 ? t('app.greeting.afternoon') : t('app.greeting.evening');

  return (
    <div className="app-root">
      <audio ref={audioRef} style={{ display: 'none' }} />

      <header className="app-header">
        <div className="header-logo">
          <div className="header-logo-icon">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
              <path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
            </svg>
          </div>
          <div className="header-logo-text">{t('app.shortTitle')}</div>
        </div>

        {activeSession && (
          <div className="session-chip">
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none">
              <path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
            </svg>
            <input className="session-chip-input" value={editingTitle}
              onChange={e => setEditingTitle(e.target.value)}
              onBlur={() => handleRenameSession(editingTitle)}
              onKeyDown={e => e.key === 'Enter' && e.target.blur()} />
            <button className="session-chip-btn" title={t('app.share')} onClick={handleShareSession}>
              <svg width="11" height="11" viewBox="0 0 24 24" fill="none">
                <circle cx="18" cy="5" r="3" stroke="currentColor" strokeWidth="2"/>
                <circle cx="6" cy="12" r="3" stroke="currentColor" strokeWidth="2"/>
                <circle cx="18" cy="19" r="3" stroke="currentColor" strokeWidth="2"/>
                <path d="M8.7 13.7l6.6 3.3M15.3 5.3l-6.6 3.3" stroke="currentColor" strokeWidth="1.5"/>
              </svg>
            </button>
            <button className="session-chip-btn" title={t('app.closeSession')} onClick={() => setShowCloseConfirm(true)}>
              <svg width="10" height="10" viewBox="0 0 24 24" fill="none"><path d="M18 6L6 18M6 6l12 12" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/></svg>
            </button>
          </div>
        )}

        <div className="header-actions">
          <button className="header-btn" title={t('app.secondBrain')} onClick={() => { setShowSecondBrain(!showSecondBrain); if (!showSecondBrain) fetchSecondBrain(); }}>
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none">
              <circle cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="2"/>
              <path d="M12 6v12M6 12h12" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round"/>
            </svg>
          </button>
          <button className={`header-btn ${showSettings ? 'active' : ''}`} onClick={() => setShowSettings(!showSettings)}>
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none">
              <path d="M12 15a3 3 0 100-6 3 3 0 000 6z" stroke="currentColor" strokeWidth="2"/>
              <path d="M19.4 15a1.65 1.65 0 00.33 1.82l.06.06a2 2 0 010 2.83 2 2 0 01-2.83 0l-.06-.06a1.65 1.65 0 00-1.82-.33 1.65 1.65 0 00-1 1.51V21a2 2 0 01-2 2 2 2 0 01-2-2v-.09A1.65 1.65 0 009 19.4a1.65 1.65 0 00-1.82.33l-.06.06a2 2 0 01-2.83 0 2 2 0 010-2.83l.06-.06A1.65 1.65 0 004.68 15a1.65 1.65 0 00-1.51-1H3a2 2 0 01-2-2 2 2 0 012-2h.09A1.65 1.65 0 004.6 9a1.65 1.65 0 00-.33-1.82l-.06-.06a2 2 0 010-2.83 2 2 0 012.83 0l.06.06A1.65 1.65 0 009 4.68a1.65 1.65 0 001-1.51V3a2 2 0 012-2 2 2 0 012 2v.09a1.65 1.65 0 001 1.51 1.65 1.65 0 001.82-.33l.06-.06a2 2 0 012.83 0 2 2 0 010 2.83l-.06.06A1.65 1.65 0 0019.4 9a1.65 1.65 0 001.51 1H21a2 2 0 012 2 2 2 0 01-2 2h-.09a1.65 1.65 0 00-1.51 1z" stroke="currentColor" strokeWidth="2"/>
            </svg>
          </button>
          <div className="header-user" onClick={handleLogout}>
            <div className="header-avatar">{user.charAt(0).toUpperCase()}</div>
          </div>
          <select className="lang-select" value={locale} onChange={e => setLocale(e.target.value)}>
            <option value="en">EN</option>
            <option value="pt">PT</option>
          </select>
        </div>
      </header>

      <div className="app-layout">
        <LeftSidebar
          selectedModel={selectedModel} onModelChange={setSelectedModel}
          models={allModels} megaBrainEnabled={megaBrainEnabled}
          onMegaBrainToggle={setMegaBrainEnabled}
          sessions={sessions} activeSession={activeSession}
          onSelectSession={handleSelectSession} onRefreshSessions={fetchSessions}
          onCloseSession={handleCloseSession}
        />

        <main className="main-content">
          <ParticleBackground />

          {showCloseConfirm && (
            <div className="modal-overlay" onClick={() => setShowCloseConfirm(false)}>
              <div className="modal-box" style={{ maxWidth: '440px' }} onClick={e => e.stopPropagation()}>
                <div className="modal-header">
                  <h2>{t('app.closeSession.modal')}</h2>
                  <button className="modal-close" onClick={() => setShowCloseConfirm(false)}>
                    <svg width="18" height="18" viewBox="0 0 24 24" fill="none"><path d="M18 6L6 18M6 6l12 12" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/></svg>
                  </button>
                </div>
                <div className="modal-body">
                  <p style={{ color: 'var(--text-secondary)', fontSize: '13px', textAlign: 'center' }}>
                    {t('app.closeSession.text')}
                  </p>
                  <div style={{ display: 'flex', gap: '10px', justifyContent: 'center', marginTop: '8px' }}>
                    <button className="modal-btn secondary" onClick={() => handleExportAndClose(false)}>
                      {t('app.closeSession.withoutSaving')}
                    </button>
                    <button className="modal-btn primary" onClick={() => handleExportAndClose(true)}>
                      {t('app.closeSession.exportAndClose')}
                    </button>
                  </div>
                </div>
              </div>
            </div>
          )}

          {showSettings && (
            <div className="modal-overlay" onClick={() => setShowSettings(false)}>
              <div className="modal-box" style={{ maxWidth: '600px' }} onClick={e => e.stopPropagation()}>
                <div className="modal-header">
                  <h2>{t('app.settings.title')}</h2>
                  <button className="modal-close" onClick={() => setShowSettings(false)}>
                    <svg width="18" height="18" viewBox="0 0 24 24" fill="none"><path d="M18 6L6 18M6 6l12 12" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/></svg>
                  </button>
                </div>
                <div className="modal-body">
                  <div className="settings-group"><label>{t('app.settings.defaultModel')}</label>
                    <select value={selectedModel} onChange={e => setSelectedModel(e.target.value)}>
                      {allModels.length > 0 ? allModels.map(m => <option key={m.id} value={m.id}>{m.name} ({m.group})</option>) : <option value={selectedModel}>{selectedModel}</option>}
                    </select></div>
                  <div className="settings-group"><label className="toggle-label"><input type="checkbox" checked={megaBrainEnabled} onChange={e => setMegaBrainEnabled(e.target.checked)} /><span className="toggle-slider" /><span>Mega Brain</span></label></div>
                  <div className="settings-group"><label>{t('app.settings.volume')}</label><div className="volume-row"><svg width="14" height="14" viewBox="0 0 24 24" fill="none"><path d="M3 9v6h4l5 5V4L7 9H3zm13.5 3A4.5 4.5 0 0014 8.5v7a4.47 4.47 0 002.5-3.5z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/></svg><input type="range" min="0" max="1" step="0.05" value={audioVolume} onChange={e => setAudioVolume(parseFloat(e.target.value))} className="volume-slider" /><span>{Math.round(audioVolume * 100)}%</span></div></div>
                  <hr style={{ border: 'none', borderTop: '1px solid var(--border)' }} />
                  <div className="settings-group"><label>API Key â€” Anthropic</label><input type="password" placeholder="sk-ant-..." value={apiKeys.anthropic} onChange={e => setApiKeys(p => ({ ...p, anthropic: e.target.value }))} /></div>
                  <div className="settings-group"><label>API Key â€” NineRouter</label><input type="password" placeholder="sk-..." value={apiKeys.ninerouter} onChange={e => setApiKeys(p => ({ ...p, ninerouter: e.target.value }))} /></div>
                  <button className="modal-btn primary" style={{ width: '100%' }} onClick={handleSaveApiKeys}>{t('app.settings.saveBtn')}</button>
                </div>
              </div>
            </div>
          )}

          {showSecondBrain && (
            <div className="second-brain-fullscreen">
              <div className="second-brain-header">
                <div>
                  <svg width="20" height="20" viewBox="0 0 24 24" fill="var(--accent)" style={{ marginRight: '10px' }}>
                    <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z"/>
                  </svg>
                  <span className="second-brain-title">{t('app.secondBrain.title')}</span>
                </div>
                <button className="second-brain-close" onClick={() => setShowSecondBrain(false)}>
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="none"><path d="M18 6L6 18M6 6l12 12" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/></svg>
                </button>
              </div>
              <div className="second-brain-content">
                <div className="second-brain-orbital">
                  <canvas ref={canvasRef} className="second-brain-canvas" />
                  <div className="orbital-core">
                    <div className="orbital-core-inner">
                      <div className="orbital-stats">
                        <div className="orbital-stat-value">{secondBrainFacts.length}</div>
                        <div className="orbital-stat-label">{t('app.secondBrain.liveFacts')}</div>
                      </div>
                    </div>
                  </div>
                </div>
                <div className="second-brain-facts">
                  <h3>{t('app.secondBrain.storedFacts')} ({secondBrainFacts.length})</h3>
                  <div className="facts-scroll">
                    {secondBrainFacts.length === 0 ? (
                      <p style={{ color: 'var(--text-muted)', textAlign: 'center', padding: '30px' }}>
                        {t('app.secondBrain.empty')}
                      </p>
                    ) : (
                      secondBrainFacts.map((f, i) => (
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
          )}

          {!showSecondBrain && !showSettings && !showCloseConfirm && (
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
                  <button className="tts-bar-stop" onClick={handleStopTTS}>
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor"><path d="M6 6h12v12H6z"/></svg>
                  </button>
                </div>
              )}

              {hasMessages && (
                <div className="messages-container">
                  {messages.map((msg, i) => (
                    <div key={msg.id || i} className={`msg ${msg.role}`}>
                      <div className="msg-avatar">{msg.role === 'user' ? user[0]?.toUpperCase() : msg.role === 'error' ? '!' : 'O'}</div>
                      <div className="msg-body">
                        <div className="msg-content" dangerouslySetInnerHTML={{ __html: renderHTML(msg.text) }} />
                        {msg.modelUsed && <div className="msg-model">{msg.modelUsed}</div>}
                        {msg.megaBrain && <MegaBrainPanel data={msg.megaBrain} />}
                        {msg.role === 'assistant' && (
                          <div className="msg-actions">
                            <button className={`msg-tts ${playingMsgId === msg.id ? 'active' : ''} ${ttsLoading && playingMsgId !== msg.id ? 'loading' : ''}`}
                              onClick={() => handleTTS(msg.text, msg.id)}
                              disabled={!!ttsLoading}>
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
                  ))}
                  {loading && (
                    <div className="msg assistant"><div className="msg-avatar">O</div><div className="msg-body"><div className="msg-content"><div className="typing-indicator"><span /><span /><span /></div></div></div></div>
                  )}
                  <div ref={messagesEnd} />
                </div>
              )}

              <div className="chat-bar">
                {isRecording ? (
                <div className="stt-active-bar">
                  <div className="stt-indicator">
                    <div className={`stt-dot ${isRecording ? 'pulsing' : ''}`} />
                    <span className="stt-live-text">{sttInterim || t('app.chat.listening')}</span>
                  </div>
                  <div className="stt-actions">
                    <button className="stt-btn stop" onClick={confirmSTT} title={t('app.chat.confirm')}>
                      <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M8 5v14l11-7z"/></svg>
                    </button>
                    <button className="stt-btn cancel" onClick={cancelSTT} title={t('app.chat.cancel')}>
                      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M18 6L6 18M6 6l12 12"/></svg>
                    </button>
                  </div>
                </div>
              ) : (
                <div className="chat-bar-inner">
                  <button className="chat-bar-btn"
                    onClick={() => { setShowUrlInput(false); handleMediaRecorder(); }}>
                    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                      <path d="M12 2a3 3 0 00-3 3v6a3 3 0 006 0V5a3 3 0 00-3-3z"/><path d="M19 10v1a7 7 0 01-14 0v-1M12 19v3"/>
                    </svg>
                  </button>
                  <input ref={inputRef} className="chat-bar-input" placeholder={showUrlInput ? t('app.webFetch.placeholder') : t('app.chat.placeholder')} value={showUrlInput ? urlInput : chatInput}
                    onChange={showUrlInput ? (e) => setUrlInput(e.target.value) : (e) => setChatInput(e.target.value)}
                    onKeyDown={e => {
                      if (e.key === 'Enter') {
                        if (showUrlInput) { webFetch(); setShowUrlInput(false); } else sendChat();
                      }
                    }} />
                  <button className={`chat-bar-btn ${autoTts ? 'active' : ''}`}
                    onClick={() => setAutoTts(!autoTts)}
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
                  <button className="chat-bar-send" onClick={showUrlInput ? () => { webFetch(); setShowUrlInput(false); } : sendChat} disabled={loading || (!chatInput.trim() && !urlInput.trim())}>
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none"><path d="M22 2L11 13M22 2l-7 20-4-9-9-4 20-7z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/></svg>
                  </button>
                </div>
              )}
              </div>
            </div>
          )}
        </main>
        <RightSidebar stats={stats} interactions={interactions} />
      </div>

      {toast && (
        <div className="toast" onClick={() => setToast(null)}>
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={{ flexShrink: 0, marginTop: '1px' }}>
            <circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/>
          </svg>
          <span>{toast}</span>
        </div>
      )}
    </div>
  );
}

export default App;