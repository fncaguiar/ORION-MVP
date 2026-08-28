import { useState, useEffect, useRef } from 'react';
import ParticleBackground from './components/ParticleBackground';
import LeftSidebar from './components/LeftSidebar';
import RightSidebar from './components/RightSidebar';
import LoginScreen from './components/LoginScreen';
import ChatArea from './components/chat/ChatArea';
import Header from './components/layout/Header';
import SettingsModal from './components/modals/SettingsModal';
import CloseConfirmModal from './components/modals/CloseConfirmModal';
import SecondBrainModal from './components/modals/SecondBrainModal';
import useI18n from './i18n';
import { AuthProvider, useAuth } from './context/AuthContext';
import { ChatProvider, useChat } from './context/ChatContext';
import { useToast } from './hooks/useToast';
import { useApiKeys } from './hooks/useApiKeys';
import { fetchWithAuth, ENDPOINTS } from './utils/api';
import './styles/index.css';

function OrionApp() {
  const { t, locale, setLocale } = useI18n();
  const { user, login, logout } = useAuth();
  const { messages, setMessages, loading, thinking, sendMessage } = useChat();
  const { toast, showToast, clearToast } = useToast();
  const { apiKeys, setApiKeys, apiKeysLoading, fetchApiKeys, saveApiKeys } = useApiKeys();

  const [selectedModel, setSelectedModel] = useState(localStorage.getItem('orion_model') || 'claude-opus-5');
  const [megaBrainEnabled, setMegaBrainEnabled] = useState(true);
  const [activeSession, setActiveSession] = useState(null);
  const [sessions, setSessions] = useState([]);
  const [allModels, setAllModels] = useState([]);
  const [isRecording, setIsRecording] = useState(false);
  const [sttInterim, setSttInterim] = useState('');
  const [showSettings, setShowSettings] = useState(false);
  const [showSecondBrain, setShowSecondBrain] = useState(false);
  const [showCloseConfirm, setShowCloseConfirm] = useState(false);
  const [pendingCloseSession, setPendingCloseSession] = useState(null);
  const [secondBrainFacts, setSecondBrainFacts] = useState([]);
  const [audioVolume, setAudioVolume] = useState(0.7);
  const [playingMsgId, setPlayingMsgId] = useState(null);
  const [ttsLoading, setTtsLoading] = useState(false);
  const [autoTts, setAutoTts] = useState(() => localStorage.getItem('orion_auto_tts') !== '0');
  const [editingTitle, setEditingTitle] = useState('');
  const [stats, setStats] = useState(null);
  const [interactions, setInteractions] = useState(null);

  const messagesEnd = useRef(null);
  const audioRef = useRef(null);
  const streamRef = useRef(null);

  useEffect(() => { fetchSessions(); fetchModels(); fetchStats(); fetchInteractions(); fetchApiKeys(); }, []);
  useEffect(() => { messagesEnd.current?.scrollIntoView({ behavior: 'smooth' }); }, [messages]);
  useEffect(() => { localStorage.setItem('orion_model', selectedModel); }, [selectedModel]);
  useEffect(() => { localStorage.setItem('orion_auto_tts', autoTts ? '1' : '0'); }, [autoTts]);

  const fetchSessions = async () => {
    try {
      const res = await fetchWithAuth(ENDPOINTS.sessions);
      const data = await res.json();
      setSessions(Array.isArray(data) ? data : (data.sessions || []));
    } catch { showToast('Failed to load sessions'); }
  };

  const fetchModels = async () => {
    try {
      const res = await fetchWithAuth(ENDPOINTS.models);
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
      const res = await fetchWithAuth(ENDPOINTS.facts);
      const data = await res.json();
      setSecondBrainFacts(data.facts || []);
    } catch { setSecondBrainFacts([]); showToast('Failed to load Second Brain facts'); }
  };

  const fetchStats = async () => {
    try {
      const res = await fetchWithAuth(ENDPOINTS.stats);
      if (res.ok) setStats(await res.json());
    } catch { showToast('Failed to load statistics'); }
  };

  const fetchInteractions = async () => {
    try {
      const res = await fetchWithAuth(`${ENDPOINTS.recent}?limit=5`);
      if (res.ok) {
        const data = await res.json();
        setInteractions(data.interactions || []);
      }
    } catch { showToast('Failed to load recent interactions'); }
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
        const res = await fetchWithAuth(ENDPOINTS.voiceStt, { method: 'POST', body: fd });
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
    const result = await sendMessage(text, {
      model: selectedModel,
      sessionId: activeSession?.id,
      userName: user || 'User',
      useMegaBrain: megaBrainEnabled,
    });
    if (result) {
      if (activeSession?.id) fetchSessions();
      if (autoTts && result.reply.text) handleTTS(result.reply.text, result.replyMsgId);
    }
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
      const res = await fetchWithAuth(ENDPOINTS.voiceTts, {
        method: 'POST', body: JSON.stringify({ text }),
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
      const res = await fetchWithAuth(`${ENDPOINTS.sessions}/${session.id}/history`);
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
      await fetchWithAuth(`${ENDPOINTS.sessions}/${activeSession.id}`, {
        method: 'PUT', body: JSON.stringify({ title: newTitle }),
      });
      fetchSessions();
    } catch { showToast('Failed to rename session'); }
  };

  const handleExportAndClose = (exportHistory = true) => {
    const session = activeSession || pendingCloseSession;
    const untitled = t('sidebar.untitled');
    if (exportHistory && session) {
      const allText = messages.map(m => `[${m.role}]: ${m.text}`).join('\n');
      fetchWithAuth(ENDPOINTS.remember, {
        method: 'POST', body: JSON.stringify({
          category: 'session_history',
          key: session.id,
          value: `${t('app.send.sessionPrefix')} ${session.title || untitled}\n${allText.substring(0, 5000)}`,
        }),
      }).catch(() => {});
    }
    if (session?.id) {
      fetchWithAuth(`${ENDPOINTS.sessions}/${session.id}`, { method: 'DELETE' }).catch(() => {});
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
      fetchWithAuth(`${ENDPOINTS.sessions}/${session.id}`, { method: 'DELETE' })
        .then(() => fetchSessions())
        .catch(() => {});
    }
  };

  const handleShareSession = async () => {
    if (!activeSession) return;
    const allText = messages.map(m => `[${m.role}]: ${m.text}`).join('\n');
    try {
      await fetchWithAuth(ENDPOINTS.remember, {
        method: 'POST', body: JSON.stringify({
          category: 'shared_backup',
          key: `backup_${activeSession.id}`,
          value: `${t('app.send.backupTitle')} ` + (activeSession.title || t('sidebar.untitled')) + '\n\n' + allText.substring(0, 10000),
        }),
      });
      fetchSessions();
    } catch { showToast('Failed to share session'); }
  };

  const handleSaveApiKeys = async () => {
    try {
      await saveApiKeys();
      setShowSettings(false);
      showToast('API keys saved');
    } catch { showToast('Failed to save API keys'); }
  };

  const handleWebFetch = async (url) => {
    const trimmed = url.trim();
    if (!trimmed || loading) return;
    handleSend(t('app.webFetch.prompt') + trimmed);
    try {
      const res = await fetchWithAuth(ENDPOINTS.webFetch, {
        method: 'POST', body: JSON.stringify({ url: trimmed }),
      });
      if (res.ok) {
        const data = await res.json();
        const content = data.title ? `**${data.title}**\n\n${data.summary}` : data.summary;
        setMessages(prev => [...prev, { role: 'assistant', text: content, id: 'wf_' + Date.now(), timestamp: Date.now() }]);
      }
    } catch { showToast('Failed to fetch URL content'); }
  };

  const handleToggleSecondBrain = () => {
    const next = !showSecondBrain;
    setShowSecondBrain(next);
    if (next) fetchSecondBrain();
  };

  if (!user) return <LoginScreen onLogin={login} />;

  return (
    <div className="app-root">
      <audio ref={audioRef} style={{ display: 'none' }} />

      <Header
        t={t}
        user={user}
        locale={locale}
        setLocale={setLocale}
        onLogout={logout}
        activeSession={activeSession}
        editingTitle={editingTitle}
        onEditingTitleChange={setEditingTitle}
        onRenameSession={handleRenameSession}
        onShareSession={handleShareSession}
        onRequestCloseSession={() => setShowCloseConfirm(true)}
        showSettings={showSettings}
        onToggleSettings={() => setShowSettings(!showSettings)}
        onToggleSecondBrain={handleToggleSecondBrain}
      />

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
            <CloseConfirmModal
              onClose={() => setShowCloseConfirm(false)}
              onExportAndClose={handleExportAndClose}
            />
          )}

          {showSettings && (
            <SettingsModal
              selectedModel={selectedModel}
              onModelChange={setSelectedModel}
              allModels={allModels}
              megaBrainEnabled={megaBrainEnabled}
              onMegaBrainToggle={setMegaBrainEnabled}
              audioVolume={audioVolume}
              onVolumeChange={setAudioVolume}
              apiKeys={apiKeys}
              onApiKeysChange={setApiKeys}
              apiKeysLoading={apiKeysLoading}
              onSave={handleSaveApiKeys}
              onClose={() => setShowSettings(false)}
            />
          )}

          {showSecondBrain && (
            <SecondBrainModal
              facts={secondBrainFacts}
              onClose={() => setShowSecondBrain(false)}
            />
          )}

          {!showSecondBrain && !showSettings && !showCloseConfirm && (
            <ChatArea
              t={t}
              user={user}
              thinking={thinking}
              loading={loading}
              messages={messages}
              playingMsgId={playingMsgId}
              ttsLoading={ttsLoading}
              messagesEnd={messagesEnd}
              isRecording={isRecording}
              sttInterim={sttInterim}
              autoTts={autoTts}
              onTTS={handleTTS}
              onStopTTS={handleStopTTS}
              onSend={handleSend}
              onWebFetch={handleWebFetch}
              onToggleMic={handleMediaRecorder}
              onConfirmSTT={confirmSTT}
              onCancelSTT={cancelSTT}
              onToggleAutoTts={() => setAutoTts(!autoTts)}
            />
          )}
        </main>
        <RightSidebar stats={stats} interactions={interactions} />
      </div>

      {toast && (
        <div className="toast" onClick={clearToast}>
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={{ flexShrink: 0, marginTop: '1px' }}>
            <circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/>
          </svg>
          <span>{toast}</span>
        </div>
      )}
    </div>
  );
}

function App() {
  const { t } = useI18n();
  return (
    <AuthProvider>
      <ChatProvider t={t}>
        <OrionApp />
      </ChatProvider>
    </AuthProvider>
  );
}

export default App;
