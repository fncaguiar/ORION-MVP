import { useState, useCallback } from 'react';

const translations = {
  en: {
    /* LoginScreen */
    'login.title': 'ORION Social Assistant',
    'login.subtitle': 'AI Social Assistant',
    'login.placeholder': 'Your name',
    'login.error': 'Enter your name to continue.',
    'login.button': 'START ORION',
    'login.footer': 'MVP v2.0 · Your keys are stored locally',

    /* LeftSidebar */
    'sidebar.sessions': 'Sessions',
    'sidebar.newSession': 'New session...',
    'sidebar.noSessions': 'No sessions',
    'sidebar.agents': 'AI Agents',
    'sidebar.model': 'Model',
    'sidebar.megaBrain': 'Mega Brain',
    'sidebar.agent.orchestrator': 'Orchestrator',
    'sidebar.agent.coordinator': 'Coordinator',
    'sidebar.agent.analyst': 'Analyst',
    'sidebar.agent.researcher': 'Researcher',
    'sidebar.agent.executor': 'Executor',
    'sidebar.session.prefix': 'Session',
    'sidebar.untitled': 'Untitled',

    /* RightSidebar */
    'right.skills': 'Skills',
    'right.statistics': 'Statistics',
    'right.recentInteractions': 'Recent Interactions',
    'right.skill.conversation': 'Conversation',
    'right.skill.conversation.desc': 'Smart chat with context',
    'right.skill.research': 'Research',
    'right.skill.research.desc': 'Data search and analysis',
    'right.skill.memory': 'Memory',
    'right.skill.memory.desc': 'Persistent storage',
    'right.skill.code': 'Code',
    'right.skill.code.desc': 'Code analysis and generation',
    'right.skill.voice': 'Voice',
    'right.skill.voice.desc': 'Speech recognition and synthesis',
    'right.skill.data': 'Data',
    'right.skill.data.desc': 'Data processing',
    'right.stat.messages': 'Messages',
    'right.stat.sessions': 'Sessions',
    'right.stat.tokens': 'Tokens',
    'right.stat.latency': 'Latency',
    'right.stat.facts': 'Facts',
    'right.interaction.sentiment': 'Sentiment analysis...',
    'right.interaction.report': 'Report generation...',
    'right.interaction.article': 'Article summary...',
    'right.interaction.debug': 'Code debugging...',
    'right.interaction.time2min': '2 min ago',
    'right.interaction.time15min': '15 min ago',
    'right.interaction.time1h': '1h ago',
    'right.interaction.time3h': '3h ago',
    'right.interaction.loading': 'Loading...',
    'right.interaction.empty': 'No interactions yet',

    /* App main */
    'app.shortTitle': 'ORION',
    'app.share': 'Share/Backup',
    'app.closeSession': 'Close session',
    'app.secondBrain': 'Second Brain',
    'app.settings': 'Settings',
    'app.closeSession.modal': 'Close Session',
    'app.closeSession.text': 'Do you want to export the history to the Second Brain?',
    'app.closeSession.withoutSaving': 'Close without saving',
    'app.closeSession.exportAndClose': 'Export & Close',
    'app.settings.title': 'Settings',
    'app.settings.defaultModel': 'Default Model',
    'app.settings.volume': 'Volume',
    'app.settings.saveBtn': 'SAVE SETTINGS',
    'app.secondBrain.title': 'Second Brain — Live Memory',
    'app.secondBrain.liveFacts': 'live facts',
    'app.secondBrain.storedFacts': 'Stored Facts',
    'app.secondBrain.empty': 'No facts yet. Close sessions with "Export" or share to feed the Second Brain.',
    'app.secondBrain.general': 'General',
    'app.tts.playing': 'Playing audio...',
    'app.chat.placeholder': 'Type your message...',
    'app.chat.recording': 'Recording...',
    'app.chat.sttActive': 'STT active',
    'app.chat.activateVoice': 'Activate voice chat',
    'app.chat.listening': 'Listening...',
    'app.chat.confirm': 'Send voice text',
    'app.chat.cancel': 'Cancel',
    'app.chat.transcribing': 'Transcribing...',
    'app.chat.autoTtsOn': 'Enable auto-speak',
    'app.chat.autoTtsOff': 'Disable auto-speak',
    'app.chat.micDenied': 'Microphone access denied or unavailable',
    'app.webFetch.link': 'Read URL',
    'app.webFetch.placeholder': 'https://...',
    'app.webFetch.prompt': 'Read this URL and summarize the content: ',
    'app.send.backupTitle': 'FULL BACKUP - Session:',
    'app.send.sessionPrefix': 'Session:',
    'app.error.prefix': 'Failure: ',
    'app.error.generic': 'Error',
    'app.greeting.morning': 'Good morning',
    'app.greeting.afternoon': 'Good afternoon',
    'app.greeting.evening': 'Good evening',
    'app.greeting.motivation': 'Your AI assistant is ready. Let\'s build something great today.',
    'app.brainHint.title': 'BRAIN',
    'app.brainHint.sub': 'Neural Network Active',

    /* MegaBrainPanel */
    'megabrain.show': 'Show',
    'megabrain.hide': 'Hide',
    'megabrain.analysis': 'Mega Brain analysis',
    'megabrain.critic': 'CRITIC',
    'megabrain.advocate': "DEVIL'S ADVOCATE",
    'megabrain.synthesis': 'SYNTHESIS',
  },

  pt: {
    /* LoginScreen */
    'login.subtitle': 'Assistente Social IA',
    'login.placeholder': 'Seu nome',
    'login.error': 'Digite seu nome para continuar.',
    'login.button': 'INICIAR ORION',
    'login.footer': 'MVP v2.0 · Suas chaves ficam salvas localmente',

    /* LeftSidebar */
    'sidebar.sessions': 'Sessões',
    'sidebar.newSession': 'Nova sessão...',
    'sidebar.noSessions': 'Nenhuma sessão',
    'sidebar.agents': 'Agentes AI',
    'sidebar.model': 'Modelo',
    'sidebar.megaBrain': 'Mega Brain',
    'sidebar.agent.orchestrator': 'Orquestrador',
    'sidebar.agent.coordinator': 'Coordenador',
    'sidebar.agent.analyst': 'Analista',
    'sidebar.agent.researcher': 'Pesquisador',
    'sidebar.agent.executor': 'Executor',
    'sidebar.session.prefix': 'Sessão',
    'sidebar.untitled': 'Sem título',

    /* RightSidebar */
    'right.skills': 'Habilidades',
    'right.statistics': 'Estatísticas',
    'right.recentInteractions': 'Interações Recentes',
    'right.skill.conversation': 'Conversação',
    'right.skill.conversation.desc': 'Chat inteligente com contexto',
    'right.skill.research': 'Pesquisa',
    'right.skill.research.desc': 'Busca e análise de dados',
    'right.skill.memory': 'Memória',
    'right.skill.memory.desc': 'Armazenamento persistente',
    'right.skill.code': 'Código',
    'right.skill.code.desc': 'Análise e geração de código',
    'right.skill.voice': 'Voz',
    'right.skill.voice.desc': 'Reconhecimento e síntese',
    'right.skill.data': 'Dados',
    'right.skill.data.desc': 'Processamento de dados',
    'right.stat.messages': 'Mensagens',
    'right.stat.sessions': 'Sessões',
    'right.stat.tokens': 'Tokens',
    'right.stat.latency': 'Latência',
    'right.stat.facts': 'Fatos',
    'right.interaction.sentiment': 'Análise de sentimento...',
    'right.interaction.report': 'Geração de relatório...',
    'right.interaction.article': 'Resumo de artigo...',
    'right.interaction.debug': 'Debug de código...',
    'right.interaction.time2min': '2 min atrás',
    'right.interaction.time15min': '15 min atrás',
    'right.interaction.time1h': '1h atrás',
    'right.interaction.time3h': '3h atrás',
    'right.interaction.loading': 'Carregando...',
    'right.interaction.empty': 'Nenhuma interação ainda',

    /* App main */
    'app.shortTitle': 'ORION',
    'app.share': 'Compartilhar/Backup',
    'app.closeSession': 'Fechar sessão',
    'app.secondBrain': 'Second Brain',
    'app.settings': 'Configurações',
    'app.closeSession.modal': 'Fechar Sessão',
    'app.closeSession.text': 'Deseja exportar o histórico para o Second Brain?',
    'app.closeSession.withoutSaving': 'Fechar sem salvar',
    'app.closeSession.exportAndClose': 'Exportar & Fechar',
    'app.settings.title': 'Configurações',
    'app.settings.defaultModel': 'Modelo Padrão',
    'app.settings.volume': 'Volume',
    'app.settings.saveBtn': 'SALVAR CONFIGURAÇÕES',
    'app.secondBrain.title': 'Second Brain — Memória Viva',
    'app.secondBrain.liveFacts': 'fatos vivos',
    'app.secondBrain.storedFacts': 'Fatos Memorizados',
    'app.secondBrain.empty': 'Nenhum fato ainda. Feche sessões com "Exportar" ou compartilhe para alimentar o Second Brain.',
    'app.secondBrain.general': 'Geral',
    'app.tts.playing': 'Reproduzindo áudio...',
    'app.chat.placeholder': 'Digite sua mensagem...',
    'app.chat.recording': 'Gravando...',
    'app.chat.sttActive': 'STT ativo',
    'app.chat.activateVoice': 'Ativar voice chat',
    'app.chat.listening': 'Ouvindo...',
    'app.chat.confirm': 'Enviar texto da voz',
    'app.chat.cancel': 'Cancelar',
    'app.chat.transcribing': 'Transcrevendo...',
    'app.chat.autoTtsOn': 'Ativar fala automática',
    'app.chat.autoTtsOff': 'Desativar fala automática',
    'app.chat.micDenied': 'Acesso ao microfone negado ou indisponível',
    'app.webFetch.link': 'Ler URL',
    'app.webFetch.placeholder': 'https://...',
    'app.webFetch.prompt': 'Leia esta URL e resuma o conteúdo: ',
    'app.send.backupTitle': 'BACKUP COMPLETO - Sessão:',
    'app.send.backupPrefix': 'Sessão:',
    'app.error.prefix': 'Falha: ',
    'app.error.generic': 'Erro',
    'app.greeting.morning': 'Bom dia',
    'app.greeting.afternoon': 'Boa tarde',
    'app.greeting.evening': 'Boa noite',
    'app.greeting.motivation': 'Seu assistente IA está pronto. Vamos construir algo incrível hoje.',
    'app.brain.hint.title': 'ORION IA',
    'app.brain.hint.sub': 'REDE NEURAL ATIVA',

    /* MegaBrainPanel */
    'megabrain.show': 'Ver',
    'megabrain.hide': 'Esconder',
    'megabrain.analysis': 'análise do Mega Brain',
    'megabrain.critic': 'CRÍTICO',
    'megabrain.advocate': 'ADVOGADO DO DIABO',
    'megabrain.synthesis': 'SÍNTESE',
  },
};

const LOCALE_KEY = 'orion_locale';

function getStoredLocale() {
  return localStorage.getItem(LOCALE_KEY) || 'en';
}

function t(locale, key) {
  return translations[locale]?.[key] ?? translations.en[key] ?? key;
}

let currentLocale = getStoredLocale();
let listeners = [];

function setLocale(newLocale) {
  currentLocale = newLocale;
  localStorage.setItem(LOCALE_KEY, newLocale);
  listeners.forEach(fn => fn(newLocale));
}

function useI18n() {
  const [locale, setLocaleState] = useState(currentLocale);

  const subscribe = useCallback((fn) => {
    listeners.push(fn);
    return () => { listeners = listeners.filter(l => l !== fn); };
  }, []);

  subscribe(setLocaleState);

  const translate = useCallback((key) => t(locale, key), [locale]);
  const setLang = useCallback((lang) => { setLocale(lang); }, []);
  const getLang = useCallback(() => locale, [locale]);

  return { t: translate, locale, setLocale: setLang, getLang };
}

export { getStoredLocale, setLocale, translations };
export default useI18n;