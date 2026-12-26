(() => {
  "use strict";

  const I18N = {
    es: {
      brandTitle: "Volver al inicio",
      taglineEs: "中文 · Pinyin · Español",
      taglineEn: "中文 · Pinyin · English",
      pillPcOnline: "● PC conectada",
      pillPcOffline: "● PC sin conexión",
      pillYtReady: "● YouTube listo",
      pillPhoneOnly: "● Celular",
      heroTitle: "Tu biblioteca de chino",
      heroDesc: "Pegá cualquier enlace de YouTube o Bilibili para verlo con los 3 subtítulos, diccionario HSK y tarjetas.",
      tone1: "1º", tone2: "2º", tone3: "3º", tone4: "4º", tone5: "neutro",
      urlPlaceholder: "Pegá un enlace de YouTube o Bilibili acá...",
      paste: "Pegar",
      addVideo: "+ Agregar video",
      ytLoginPrompt: "YouTube pidió iniciar sesión para leer los subtítulos de este video. Conectá tu cuenta una sola vez (queda solo en tu teléfono).",
      ytConnectBtn: "🔑 Conectar cuenta de YouTube",
      ytLogoutBtn: "Cerrar sesión",
      downloadingPc: "Descargando en tu PC",
      yourVideos: "Tus videos",
      filterAll: "Todos",
      filterOffline: "📱 Sin conexión",
      filterPc: "🖥️ PC",
      searchPlaceholder: "Buscar por título o canal...",
      emptyNoVideos: "Todavía no hay videos. Pegá un enlace de YouTube o Bilibili arriba, o compartilo directo desde su app.",
      emptyNoMatch: "No encontré videos con ese filtro.",
      badgeOffline: "📱 Sin conexión",
      badgePc: "🖥️ PC",
      badgeYoutube: "▶ YouTube",
      watchBtn: "▶ Mirar",
      cardsBtn: "🃏 Tarjetas",
      saveOfflineTip: "Guardar en este teléfono para ver sin conexión",
      removeOfflineTip: "Guardado sin conexión (tocar para quitar copia local)",
      sendPcTip: "Enviar a tu PC para bajar en HD y ver en Stremio",
      delTooltip: "Quitar de la lista",
      confirmDeleteLocal: "¿Quitar este video del teléfono?",
      confirmDeletePc: "¿Quitar este video de tu lista? El archivo en tu PC no se borra.",
      deletedToast: "Video quitado",
      backToLib: "← Biblioteca",
      loadingVideo: "Cargando video...",
      ankiDone: "✓ En tu Anki",
      ankiPending: "⏳ Anki pendiente",
      ankiSend: "⚡ Mi Anki",
      ankiSentToast: "Anotado para agregar a tu Anki",
      ytEmbedBlocked: "El autor no permite reproducir este video fuera de YouTube.",
      sendToPcBtn: "🖥️ Enviar a mi PC",
      openInYtBtn: "▶ Abrir en YouTube",
      placeOverlay: "Sobre video",
      placeBelow: "Debajo",
      placeBoth: "Ambos",
      colorsBtn: "Colores",
      posBottom: "⬇ Abajo",
      posTop: "⬆ Arriba",
      posBtnTitle: "Mover subtítulos arriba o abajo",
      fullscreenShort: "Completa",
      fullscreenTitle: "Pantalla completa con subtítulos triples",
      inspectWords: "🔍 Ver palabras",
      playPrompt: "▶ Dale play al video para ver los subtítulos",
      lookupTitle: "Desglose de palabras (HSK)",
      closeBtn: "Cerrar ✕",
      analyzing: "Analizando palabras...",
      noHanziLine: "Esta línea no tiene caracteres chinos.",
      noHskEntry: "Sin entrada HSK",
      modeFull: "Completo",
      modeNoTrans: "Sin traducción",
      modeNoPinyin: "Sin pinyin",
      modeHanzi: "Solo chino",
      prevCue: "⏮ Anterior",
      repeatCue: "↺ Repetir",
      nextCue: "Siguiente ⏭",
      tabTranscript: "📝 Guion",
      tabVocab: "🃏 Tarjetas HSK",
      transcriptSearch: "Buscar en el guion...",
      followVideo: "Seguir",
      noTranscriptMatch: "No hay líneas que coincidan.",
      linesCount: (n) => `${n} líneas`,
      lineOf: (i, n, t) => `Línea ${i} de ${n} · ${t}`,
      viewList: "Lista",
      viewReview: "Repasar",
      vocabEmpty: "No hay palabras de ese nivel HSK en este video.",
      resetDeck: "Reiniciar mazo",
      tapToFlip: "Tocá para ver la respuesta",
      reviewLater: "Repasar después",
      iKnowIt: "✓ Ya la sé",
      listenScene: (t) => `▶ Escuchar (${t})`,
      fcProgress: (k, t, r) => `${k} / ${t} sabidas · ${r} pendientes`,
      fcNoCards: "Sin tarjetas",
      fcTryOther: "Probá eligiendo otro filtro HSK.",
      fcDoneBadge: "¡Completado!",
      fcDoneDesc: "Repasaste todas las palabras de este filtro.",
      updAsk: "Zimu Subtitler puede actualizarse sola. Android te va a pedir que lo permitas, una única vez.",
      updAllow: "Permitir",
      updReady: (v) => `Ya está la versión nueva (${v}).`,
      updMetered: (v, mb) => `Hay una versión nueva (${v}). Pesa ${mb} MB: se baja sola cuando tengas Wi-Fi.`,
      updBtn: "Actualizar ahora",
      updDownloading: (p) => `Bajando la versión nueva... ${p}%`,
      updInstalling: "Zimu Subtitler se cierra un momento para actualizarse. Volvé a abrirla en unos segundos.",
      updCut: "No pude terminar de bajar la versión nueva. Fijate si tenés internet.",
      updRetry: "Probar otra vez",
      updFailed: "No pude instalar la versión nueva. Podés bajarla desde la página de Zimu Subtitler.",
      updPage: "Abrir la página",
      updLater: "Ahora no",
      updVersion: (v) => `Versión ${v}`,
      updVersionAuto: (v) => `Versión ${v} · se actualiza sola`,
      updVersionNext: (v, n) => `Versión ${v} · la ${n} se instala sola cuando no estés usando la app`,
      settingsTitle: "⚙️ Cuenta y sincronización",
      ytSecTitle: "Cuenta de YouTube",
      ytSecDesc: "Necesaria si YouTube pide confirmar tu cuenta al traer los subtítulos. Queda guardada solo en tu teléfono.",
      ytStatusOn: "✓ Conectada",
      ytStatusOff: "Sin conectar",
      pcSecTitle: "Sincronizar con tu PC (opcional)",
      pcSecDesc: "Abrí Zimu Subtitler en tu PC y escaneá el código QR. Quedan vinculados al instante sin escribir claves.",
      pcStatusOn: "✓ Conectada",
      pcStatusOff: "No conectada",
      scanQrBtn: "📷 Escanear código QR de tu PC",
      scanQrAgainBtn: "📷 Escanear otro QR",
      pcConnectingQr: "Conectando y sincronizando con tu PC...",
      pcAutoSyncLabel: "Enviar automáticamente a mi PC los videos que agregue acá",
      syncNowBtn: "🔄 Sincronizar",
      disconnectBtn: "Desconectar",
      pastedToast: "Enlace pegado",
      pasteManualToast: "Mantené presionado y tocá Pegar",
      invalidYtUrl: "Pegá un enlace válido de YouTube o Bilibili.",
      stepFetchingYt: "Buscando subtítulos en YouTube...",
      biliSentPc: "Tu PC lo está bajando y le pone los subtítulos. Cuando esté listo, lo ves acá.",
      biliNeedsPc: "Los videos de Bilibili los prepara tu PC. Abrí Zimu Subtitler ahí, vinculado con este celular, y volvé a probar.",
      stepBuildingPinyin: "Armando pinyin y diccionario HSK...",
      stepModelDl: "Descargando traductor local (solo la primera vez)...",
      stepTranslatingEs: (p) => `Traduciendo al español en tu teléfono (${p}%)...`,
      stepTranslatingEn: (p) => `Traduciendo al inglés en tu teléfono (${p}%)...`,
      noZhSubsNoPc: "Este video no tiene subtítulos en chino disponibles en YouTube. Si conectás Zimu Subtitler en tu PC, los genera automáticamente a partir del audio.",
      noZhSubsSentPc: "Este video no tiene subtítulos en chino en YouTube. Lo envié a tu PC para que los genere a partir del audio.",
      sentToPcToast: "Video enviado a tu PC",
      savedOfflineToast: "Video guardado para ver sin conexión",
      removedOfflineToast: "Copia local eliminada",
      syncedToast: (pcN, pushedN) => pushedN > 0
        ? `Sincronizado con tu PC (${pcN} en PC · ${pushedN} enviados)`
        : `Sincronizado con tu PC (${pcN} videos)`,
      ytLoggedInToast: "✓ Cuenta de YouTube conectada",
      ytLoggedOutToast: "Sesión de YouTube cerrada",
      pcDisconnectedToast: "PC desconectada",
      playToInspectToast: "Reproducí el video hasta una línea con subtítulos",
      enReadyToast: "Subtítulos en inglés listos",
      preparing: "Preparando...",
    },
    en: {
      brandTitle: "Back to home",
      taglineEs: "中文 · Pinyin · Español",
      taglineEn: "中文 · Pinyin · English",
      pillPcOnline: "● PC connected",
      pillPcOffline: "● PC offline",
      pillYtReady: "● YouTube ready",
      pillPhoneOnly: "● Phone",
      heroTitle: "Your Chinese library",
      heroDesc: "Paste any YouTube or Bilibili link to watch with triple subtitles, HSK dictionary, and flashcards.",
      tone1: "1st", tone2: "2nd", tone3: "3rd", tone4: "4th", tone5: "neutral",
      urlPlaceholder: "Paste a YouTube or Bilibili link here...",
      paste: "Paste",
      addVideo: "+ Add video",
      ytLoginPrompt: "YouTube asked to sign in to read this video's subtitles. Sign in once (stays strictly on your phone).",
      ytConnectBtn: "🔑 Connect YouTube account",
      ytLogoutBtn: "Sign out",
      downloadingPc: "Downloading on your PC",
      yourVideos: "Your videos",
      filterAll: "All",
      filterOffline: "📱 Offline",
      filterPc: "🖥️ PC",
      searchPlaceholder: "Search by title or channel...",
      emptyNoVideos: "No videos yet. Paste a YouTube or Bilibili link above, or share it straight from its app.",
      emptyNoMatch: "No videos match this filter.",
      badgeOffline: "📱 Offline",
      badgePc: "🖥️ PC",
      badgeYoutube: "▶ YouTube",
      watchBtn: "▶ Watch",
      cardsBtn: "🃏 Cards",
      saveOfflineTip: "Save on this phone for offline viewing",
      removeOfflineTip: "Saved offline (tap to remove local copy)",
      sendPcTip: "Send to your PC for HD download & Stremio TV",
      delTooltip: "Remove from list",
      confirmDeleteLocal: "Remove this video from your phone?",
      confirmDeletePc: "Remove this video from the list? The file on your PC won't be deleted.",
      deletedToast: "Video removed",
      backToLib: "← Library",
      loadingVideo: "Loading video...",
      ankiDone: "✓ In your Anki",
      ankiPending: "⏳ Anki pending",
      ankiSend: "⚡ My Anki",
      ankiSentToast: "Queued to add to your Anki",
      ytEmbedBlocked: "The creator disabled embedded playback for this video.",
      sendToPcBtn: "🖥️ Send to my PC",
      openInYtBtn: "▶ Open in YouTube",
      placeOverlay: "On video",
      placeBelow: "Below",
      placeBoth: "Both",
      colorsBtn: "Colors",
      posBottom: "⬇ Bottom",
      posTop: "⬆ Top",
      posBtnTitle: "Move overlay subtitles top or bottom",
      fullscreenShort: "Fullscreen",
      fullscreenTitle: "Fullscreen with triple subtitles",
      inspectWords: "🔍 Break down words",
      playPrompt: "▶ Press play to see triple subtitles",
      lookupTitle: "Word breakdown (HSK)",
      closeBtn: "Close ✕",
      analyzing: "Analyzing words...",
      noHanziLine: "This line has no Chinese characters.",
      noHskEntry: "Not in HSK list",
      modeFull: "Full (3 lines)",
      modeNoTrans: "No translation",
      modeNoPinyin: "No pinyin",
      modeHanzi: "Chinese only",
      prevCue: "⏮ Prev",
      repeatCue: "↺ Repeat",
      nextCue: "Next ⏭",
      tabTranscript: "📝 Transcript",
      tabVocab: "🃏 HSK Cards",
      transcriptSearch: "Search transcript...",
      followVideo: "Follow",
      noTranscriptMatch: "No lines match your search.",
      linesCount: (n) => `${n} lines`,
      lineOf: (i, n, t) => `Line ${i} of ${n} · ${t}`,
      viewList: "List",
      viewReview: "Study",
      vocabEmpty: "No words from this HSK level in this video.",
      resetDeck: "Reset deck",
      tapToFlip: "Tap to reveal answer",
      reviewLater: "Study again",
      iKnowIt: "✓ I know it",
      listenScene: (t) => `▶ Play scene (${t})`,
      fcProgress: (k, t, r) => `${k} / ${t} learned · ${r} left`,
      fcNoCards: "No cards",
      fcTryOther: "Try another HSK level filter.",
      fcDoneBadge: "All done!",
      fcDoneDesc: "You reviewed every word in this filter.",
      updAsk: "Zimu Subtitler can update itself. Android will ask you to allow it, just once.",
      updAllow: "Allow",
      updReady: (v) => `A new version is ready (${v}).`,
      updMetered: (v, mb) => `There is a new version (${v}). It is ${mb} MB: it downloads by itself once you are on Wi-Fi.`,
      updBtn: "Update now",
      updDownloading: (p) => `Downloading the new version... ${p}%`,
      updInstalling: "Zimu Subtitler closes for a moment to update. Open it again in a few seconds.",
      updCut: "I couldn't finish downloading the new version. Check your internet connection.",
      updRetry: "Try again",
      updFailed: "The new version could not be installed. You can get it from the Zimu Subtitler page.",
      updPage: "Open the page",
      updLater: "Not now",
      updVersion: (v) => `Version ${v}`,
      updVersionAuto: (v) => `Version ${v} · updates by itself`,
      updVersionNext: (v, n) => `Version ${v} · ${n} installs by itself when you are not using the app`,
      settingsTitle: "⚙️ Account & Sync",
      ytSecTitle: "YouTube account",
      ytSecDesc: "Needed if YouTube asks to confirm your account to read subtitles. Stored strictly on this phone.",
      ytStatusOn: "✓ Connected",
      ytStatusOff: "Not connected",
      pcSecTitle: "Sync with your PC (optional)",
      pcSecDesc: "Open Zimu Subtitler on your PC and scan its QR code. They link automatically with no passwords.",
      pcStatusOn: "✓ Connected",
      pcStatusOff: "Not connected",
      scanQrBtn: "📷 Scan your PC's QR code",
      scanQrAgainBtn: "📷 Scan another QR",
      pcConnectingQr: "Connecting and syncing with your PC...",
      pcAutoSyncLabel: "Automatically send videos added here to my PC",
      syncNowBtn: "🔄 Sync now",
      disconnectBtn: "Disconnect",
      pastedToast: "Link pasted",
      pasteManualToast: "Long-press the box and tap Paste",
      invalidYtUrl: "Please paste a valid YouTube or Bilibili link.",
      stepFetchingYt: "Fetching subtitles from YouTube...",
      biliSentPc: "Your PC is downloading it and adding the subtitles. It will show up here when it's ready.",
      biliNeedsPc: "Bilibili videos are prepared by your PC. Open Zimu Subtitler there, linked to this phone, and try again.",
      stepBuildingPinyin: "Building pinyin & HSK dictionary...",
      stepModelDl: "Downloading local translator (first time only)...",
      stepTranslatingEs: (p) => `Translating to Spanish on your phone (${p}%)...`,
      stepTranslatingEn: (p) => `Translating to English on your phone (${p}%)...`,
      noZhSubsNoPc: "This video doesn't have Chinese subtitles on YouTube. Connect Zimu Subtitler on your PC to generate them automatically from audio.",
      noZhSubsSentPc: "This video has no Chinese subtitles on YouTube. Sent to your PC to generate them from audio.",
      sentToPcToast: "Video sent to your PC",
      savedOfflineToast: "Video saved for offline viewing",
      removedOfflineToast: "Local copy removed",
      syncedToast: (pcN, pushedN) => pushedN > 0
        ? `Synced with your PC (${pcN} on PC · ${pushedN} sent)`
        : `Synced with your PC (${pcN} videos)`,
      ytLoggedInToast: "✓ YouTube account connected",
      ytLoggedOutToast: "Signed out of YouTube",
      pcDisconnectedToast: "PC disconnected",
      playToInspectToast: "Play the video to a line with subtitles",
      enReadyToast: "English subtitles ready",
      preparing: "Preparing...",
    },
  };

  // ---- Puente asincrono con Kotlin (window.ChinoAndroid) ----
  let nextCbId = 1;
  const pendingCbs = new Map();

  window.__chinoResolve = (cbId, ok, payload) => {
    const entry = pendingCbs.get(cbId);
    if (!entry) return;
    pendingCbs.delete(cbId);
    if (ok) entry.resolve(payload);
    else entry.reject(payload || { message: "Error" });
  };

  function nativeCall(method, ...args) {
    return new Promise((resolve, reject) => {
      if (!window.ChinoAndroid || typeof window.ChinoAndroid[method] !== "function") {
        reject({ message: `Bridge unavailable: ${method}` });
        return;
      }
      const id = nextCbId++;
      pendingCbs.set(id, { resolve, reject });
      try {
        window.ChinoAndroid[method](id, ...args);
      } catch (e) {
        pendingCbs.delete(id);
        reject({ message: String(e && e.message || e) });
      }
    });
  }

  // ---- Estado ----
  const state = {
    env: { version: "2.7.0", media_base: "", media_token: "", yt_logged_in: false, pc: { pc_url: "", has_password: false, auto_sync_pc: true } },
    uiLang: localStorage.getItem("chinotv_ui_lang") === "en" ? "en" : "es",
    subLang: localStorage.getItem("chinotv_sub_lang") === "en" ? "en" : "es",
    pcOnline: false,
    pcOverview: null,
    localVideos: [],
    filter: "all",
    search: "",
    savingOfflineIds: new Map(),
    pendingRetryUrl: "",
    busyExtracting: false,

    activeVideoId: null,
    activeModeKind: "video", // "video" | "youtube"
    playback: null,
    vocab: null,
    activeCueIndex: -1,
    enLoadingFor: null,
    mode: localStorage.getItem("chinotv_mode") || "completo",
    toneColors: localStorage.getItem("chinotv_colors") !== "0",
    fontSize: localStorage.getItem("chinotv_size") || "md",
    subPlace: localStorage.getItem("chinotv_sub_place_v2") || "overlay",
    overlayPos: localStorage.getItem("chinotv_overlay_pos") === "top" ? "top" : "bottom",
    hskFilter: "all",
    vocabView: "list",
    fcDeck: [],
    fcIndex: 0,
    fcKnown: new Set(),
    fcFlipped: false,
    wasPlayingBeforeLookup: false,

    ytApiPromise: null,
    ytPlayer: null,
    ytTimer: null,
  };

  const $ = (id) => document.getElementById(id);
  const t = (key, ...args) => {
    const dict = I18N[state.uiLang] || I18N.es;
    const val = dict[key] !== undefined ? dict[key] : I18N.es[key];
    return typeof val === "function" ? val(...args) : (val ?? key);
  };

  function escapeHtml(s) {
    return String(s ?? "").replace(/[&<>"']/g, (c) => ({
      "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
    }[c]));
  }

  function fmtDur(sec) {
    const s = Math.max(0, Math.floor(sec || 0));
    if (!s) return "";
    const h = Math.floor(s / 3600);
    const m = Math.floor((s % 3600) / 60);
    const r = s % 60;
    const pad = (n) => String(n).padStart(2, "0");
    return h ? `${h}:${pad(m)}:${pad(r)}` : `${m}:${pad(r)}`;
  }

  function fmtSize(bytes) {
    if (!bytes) return "";
    const mb = bytes / (1024 * 1024);
    return mb >= 1024 ? `${(mb / 1024).toFixed(1)} GB` : `${Math.round(mb)} MB`;
  }

  let toastTimer = null;
  function showToast(msg) {
    const el = $("toast");
    el.textContent = msg;
    el.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.remove("show"), 3000);
  }

  // Los de Bilibili y los de tu carpeta no estan en YouTube (una PC con una version anterior no manda "url")
  const pageUrl = (v) => (v.url === undefined ? `https://www.youtube.com/watch?v=${v.id}` : v.url);
  const onYouTube = (v) => /youtube\.com/.test(pageUrl(v));

  function parseYouTubeId(raw) {
    const s = String(raw || "").trim();
    if (/^[A-Za-z0-9_-]{11}$/.test(s)) return s;
    const patterns = [
      /[?&]v=([A-Za-z0-9_-]{11})/,
      /youtu\.be\/([A-Za-z0-9_-]{11})/,
      /youtube\.com\/shorts\/([A-Za-z0-9_-]{11})/,
      /youtube\.com\/live\/([A-Za-z0-9_-]{11})/,
      /youtube\.com\/embed\/([A-Za-z0-9_-]{11})/,
    ];
    for (const re of patterns) {
      const m = s.match(re);
      if (m) return m[1];
    }
    return "";
  }

  function pcProxyThumb(thumbUrl, vid) {
    if (!thumbUrl) return `https://i.ytimg.com/vi/${vid}/hqdefault.jpg`;
    if (thumbUrl.startsWith("http://") || thumbUrl.startsWith("https://")) return thumbUrl;
    if (thumbUrl.startsWith("/") && state.env.media_base && state.env.media_token) {
      return `${state.env.media_base}/pc/${state.env.media_token}${thumbUrl}`;
    }
    return `https://i.ytimg.com/vi/${vid}/hqdefault.jpg`;
  }

  function refreshEnvSync() {
    if (window.ChinoAndroid && typeof window.ChinoAndroid.getEnvSync === "function") {
      try {
        state.env = JSON.parse(window.ChinoAndroid.getEnvSync());
      } catch {}
    }
  }

  // ---- Idioma ----
  function applyUiLanguage() {
    document.documentElement.lang = state.uiLang;
    $("brandTagline").textContent = state.subLang === "en" ? t("taglineEn") : t("taglineEs");
    document.querySelectorAll("[data-i18n]").forEach((el) => {
      el.textContent = t(el.dataset.i18n);
    });
    document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
      el.placeholder = t(el.dataset.i18nPlaceholder);
    });
    document.querySelectorAll("[data-i18n-title]").forEach((el) => {
      el.title = t(el.dataset.i18nTitle);
    });
    document.querySelectorAll("#uiLangSwitch .seg-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.uiLang === state.uiLang);
    });
    document.querySelectorAll("#subLangSwitch .seg-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.subLang === state.subLang);
    });
    $("overlayPosBtn").textContent = state.overlayPos === "top" ? t("posTop") : t("posBottom");
    renderStatusPills();
    renderUpdate();
    renderLibrary();
    if (state.activeVideoId && state.playback) {
      renderCurrentCueBox();
      renderTranscript();
      renderVocab();
    } else {
      $("stageZh").textContent = t("playPrompt");
    }
  }

  // ---- Version nueva de la app ----
  const DOWNLOAD_PAGE = "https://pablowdev.github.io/chino-tv/";

  function renderUpdate() {
    const native = window.ChinoAndroid;
    const u = native && native.getUpdateState ? JSON.parse(native.getUpdateState()) : { version: state.env.version || "" };
    let msg = "";
    let btn = "";
    if (u.stage === "installing") msg = t("updInstalling");
    else if (u.stage === "downloading" && u.asked) msg = t("updDownloading", u.pct);
    else if (u.stage === "cut") [msg, btn] = [t("updCut"), t("updRetry")];
    else if (u.stage === "failed") [msg, btn] = [t("updFailed"), t("updPage")];
    else if (u.stage === "ready" && !u.auto) [msg, btn] = [t("updReady", u.latest), t("updBtn")];
    else if (u.stage === "available") [msg, btn] = [t("updMetered", u.latest, u.mb), t("updBtn")];
    else if (u.can_ask) [msg, btn] = [t("updAsk"), t("updAllow")];

    const key = `${u.latest || "permiso"}`; // "Ahora no" vale hasta la proxima version
    const hidden = Boolean(btn) && localStorage.getItem("chinotv_update_later") === key;
    $("updateBanner").style.display = msg && !hidden ? "flex" : "none";
    $("updateMsg").textContent = msg;
    $("updateActions").style.display = btn ? "flex" : "none";
    $("updateBtn").textContent = btn;
    $("updateBtn").dataset.page = u.stage === "failed" ? "1" : "";
    $("updateLaterBtn").dataset.key = key;
    $("appVersionLine").textContent = u.auto && u.stage === "ready" ? t("updVersionNext", u.version, u.latest)
      : t(u.auto ? "updVersionAuto" : "updVersion", u.version);
  }

  function setUiLanguage(lang) {
    state.uiLang = lang === "en" ? "en" : "es";
    state.subLang = state.uiLang;
    localStorage.setItem("chinotv_ui_lang", state.uiLang);
    localStorage.setItem("chinotv_sub_lang", state.subLang);
    applyUiLanguage();
    if (state.activeVideoId && state.subLang === "en") {
      ensureEnglishReady(state.activeVideoId);
    }
  }

  function setSubLanguage(lang) {
    state.subLang = lang === "en" ? "en" : "es";
    localStorage.setItem("chinotv_sub_lang", state.subLang);
    applyUiLanguage();
    if (state.activeVideoId && state.subLang === "en") {
      ensureEnglishReady(state.activeVideoId);
    }
  }

  function renderStatusPills() {
    refreshEnvSync();
    const pill = $("statusPillBtn");
    const hasPc = Boolean(state.env.pc && state.env.pc.pc_url);
    if (hasPc && state.pcOnline) {
      pill.textContent = t("pillPcOnline");
      pill.className = "pill pill-green pill-btn";
    } else if (hasPc) {
      pill.textContent = t("pillPcOffline");
      pill.className = "pill pill-amber pill-btn";
    } else if (state.env.yt_logged_in) {
      pill.textContent = t("pillYtReady");
      pill.className = "pill pill-green pill-btn";
    } else {
      pill.textContent = t("pillPhoneOnly");
      pill.className = "pill pill-blue pill-btn";
    }

    $("pcFilterChip").style.display = hasPc ? "inline-flex" : "none";
    $("syncNowQuickBtn").style.display = hasPc ? "inline-flex" : "none";

    // Modal de ajustes
    const ytPill = $("ytSessionPill");
    if (state.env.yt_logged_in) {
      ytPill.textContent = t("ytStatusOn");
      ytPill.className = "pill pill-green";
      $("ytLogoutBtn").style.display = "inline-flex";
    } else {
      ytPill.textContent = t("ytStatusOff");
      ytPill.className = "pill pill-muted";
      $("ytLogoutBtn").style.display = "none";
    }

    const pcPill = $("pcConnPill");
    if (hasPc && state.pcOnline) {
      pcPill.textContent = t("pcStatusOn");
      pcPill.className = "pill pill-green";
    } else if (hasPc) {
      pcPill.textContent = t("pillPcOffline");
      pcPill.className = "pill pill-amber";
    } else {
      pcPill.textContent = t("pcStatusOff");
      pcPill.className = "pill pill-muted";
    }
    const scanBtn = $("scanQrBtn");
    if (scanBtn) {
      scanBtn.textContent = hasPc ? t("scanQrAgainBtn") : t("scanQrBtn");
      scanBtn.className = hasPc ? "btn btn-subtle btn-block" : "btn btn-primary btn-block";
    }
    $("pcConnectedControls").style.display = hasPc ? "block" : "none";
  }

  // ---- Biblioteca unificada (PC + Celular deduplicada por ID) ----
  function getUnifiedVideos() {
    const map = new Map();

    // 1. Videos locales del telefono (YouTube standalone o copias offline de PC)
    for (const loc of state.localVideos || []) {
      map.set(loc.id, {
        id: loc.id,
        titulo: loc.titulo || loc.id,
        canal: loc.canal || "",
        duracion: Number(loc.duracion || 0),
        tamano: Number(loc.tamano || 0),
        estado: "listo",
        has_mp4: Boolean(loc.has_mp4),
        has_subs: Boolean(loc.has_subs),
        on_local: true,
        on_pc: false,
        pc_ready: false,
        pc_has_video: false,
        source: loc.source || "youtube",
        origen_chino: loc.origen_chino || "",
        url: loc.url,
        thumb_url: loc.thumb_url || `https://i.ytimg.com/vi/${loc.id}/hqdefault.jpg`,
        saved_at: Number(loc.saved_at || 0),
        anki_estado: "",
      });
    }

    // 2. Videos de la PC conectada
    const pcVideos = (state.pcOverview && state.pcOverview.videos) || [];
    for (const pv of pcVideos) {
      const existing = map.get(pv.id);
      const thumb = pcProxyThumb(pv.thumb_url, pv.id);
      if (existing) {
        existing.on_pc = true;
        existing.pc_ready = pv.estado === "listo";
        existing.pc_has_video = Boolean(pv.has_video);
        existing.anki_estado = pv.anki_estado || "";
        if (!existing.titulo || existing.titulo === pv.id) existing.titulo = pv.titulo || pv.id;
        if (!existing.canal && pv.canal) existing.canal = pv.canal;
        if (!existing.duracion && pv.duracion) existing.duracion = Number(pv.duracion || 0);
        if (!existing.tamano && pv.tamano) existing.tamano = Number(pv.tamano || 0);
        if (pv.has_subs) existing.has_subs = true;
      } else {
        map.set(pv.id, {
          id: pv.id,
          titulo: pv.titulo || pv.id,
          canal: pv.canal || "",
          duracion: Number(pv.duracion || 0),
          tamano: Number(pv.tamano || 0),
          estado: pv.estado || "listo",
          estado_texto: pv.estado_texto || "",
          progreso: pv.progreso || 0,
          error: pv.error || "",
          has_mp4: false,
          has_subs: Boolean(pv.has_subs),
          on_local: false,
          on_pc: true,
          pc_ready: pv.estado === "listo",
          pc_has_video: Boolean(pv.has_video),
          source: "pc",
          url: pv.url,
          origen_chino: pv.origen_chino || "",
          thumb_url: thumb,
          saved_at: 0,
          anki_estado: pv.anki_estado || "",
        });
      }
    }

    return Array.from(map.values());
  }

  function renderPcDownloaderBar() {
    const card = $("dlActiveCard");
    const dl = state.pcOverview && state.pcOverview.downloader;
    if (state.pcOnline && dl && dl.available && dl.current) {
      card.style.display = "block";
      $("dlActiveStatus").textContent = dl.current.status_text || t("preparing");
      $("dlActiveMeta").textContent = dl.current.title || dl.current.url || "";
      const pct = Math.max(4, Math.min(100, Number(dl.current.progress || 0)));
      $("dlProgressFill").style.width = `${pct}%`;
    } else {
      card.style.display = "none";
    }
  }

  function renderLibrary() {
    renderPcDownloaderBar();
    const videos = getUnifiedVideos();
    $("videoCount").textContent = String(videos.length);

    const q = state.search.trim().toLowerCase();
    const filtered = videos.filter((v) => {
      if (state.filter === "offline" && !v.has_mp4) return false;
      if (state.filter === "pc" && !v.on_pc) return false;
      if (q) {
        const hay = `${v.titulo} ${v.canal} ${v.origen_chino}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });

    const grid = $("videoGrid");
    if (!filtered.length) {
      grid.innerHTML = `<div class="empty-box">${escapeHtml(videos.length === 0 ? t("emptyNoVideos") : t("emptyNoMatch"))}</div>`;
      return;
    }

    grid.innerHTML = filtered.map((v) => {
      const topBadge = v.has_mp4
        ? `<span class="pill pill-blue thumb-status">${escapeHtml(t("badgeOffline"))}</span>`
        : (v.on_pc
          ? `<span class="pill ${v.pc_ready ? "pill-green" : "pill-blue"} thumb-status">${escapeHtml(v.pc_ready ? t("badgePc") : (v.estado_texto || t("preparing")) + (v.progreso ? ` ${v.progreso}%` : ""))}</span>`
          : `<span class="pill pill-green thumb-status">${escapeHtml(t("badgeYoutube"))}</span>`);

      const secondBadge = (v.has_mp4 && v.on_pc)
        ? `<span class="pill pill-green thumb-offline-pill">${escapeHtml(t("badgePc"))}</span>`
        : "";

      const dur = fmtDur(v.duracion);
      const size = fmtSize(v.tamano);
      const metaParts = [v.canal, size].filter(Boolean);
      const canWatch = v.has_mp4 || (v.on_local && v.has_subs) || (v.on_pc && state.pcOnline && (v.pc_has_video || v.has_subs));
      const savingPct = state.savingOfflineIds.get(v.id);

      let offlineBtnHtml = "";
      if (v.on_pc && state.pcOnline && v.pc_ready && v.pc_has_video) {
        if (savingPct !== undefined) {
          offlineBtnHtml = `<button type="button" class="btn btn-subtle btn-sm" disabled>${savingPct}%</button>`;
        } else if (v.has_mp4) {
          offlineBtnHtml = `<button type="button" class="btn btn-subtle btn-sm active-toggle" data-toggle-offline="${escapeHtml(v.id)}" title="${escapeHtml(t("removeOfflineTip"))}">📱</button>`;
        } else {
          offlineBtnHtml = `<button type="button" class="btn btn-subtle btn-sm" data-toggle-offline="${escapeHtml(v.id)}" title="${escapeHtml(t("saveOfflineTip"))}">📥</button>`;
        }
      }

      const sendPcBtnHtml = (state.pcOnline && !v.on_pc && v.id.length === 11 && pageUrl(v))
        ? `<button type="button" class="btn btn-subtle btn-sm" data-send-pc="${escapeHtml(v.id)}" title="${escapeHtml(t("sendPcTip"))}">🖥️</button>`
        : "";

      return `
        <article class="video-card">
          <div class="thumb-wrap" data-open-video="${escapeHtml(v.id)}">
            <img src="${escapeHtml(v.thumb_url)}" alt="" loading="lazy">
            ${topBadge}
            ${secondBadge}
            ${dur ? `<span class="thumb-dur">${escapeHtml(dur)}</span>` : ""}
            <div class="thumb-play"><div class="thumb-play-circle">▶</div></div>
          </div>
          <div class="video-card-body">
            <div class="video-card-title" data-open-video="${escapeHtml(v.id)}">${escapeHtml(v.titulo)}</div>
            <div class="video-card-meta">${escapeHtml(metaParts.join(" · ") || t("preparing"))}</div>
            ${v.error ? `<div class="video-card-err">${escapeHtml(v.error)}</div>` : ""}
            <div class="video-card-actions">
              <button type="button" class="btn btn-primary btn-sm" data-open-video="${escapeHtml(v.id)}" ${canWatch ? "" : "disabled"}>${escapeHtml(t("watchBtn"))}</button>
              <button type="button" class="btn btn-subtle btn-sm" data-open-vocab="${escapeHtml(v.id)}" ${v.has_subs ? "" : "disabled"}>${escapeHtml(t("cardsBtn"))}</button>
              ${offlineBtnHtml}
              ${sendPcBtnHtml}
              <button type="button" class="btn btn-ghost btn-sm" data-delete-video="${escapeHtml(v.id)}" title="${escapeHtml(t("delTooltip"))}">🗑</button>
            </div>
          </div>
        </article>
      `;
    }).join("");
  }

  async function refreshAll(silentSync = true) {
    refreshEnvSync();
    try {
      state.localVideos = await nativeCall("getLocalLibrary") || [];
    } catch {
      state.localVideos = [];
    }
    if (state.env.pc && state.env.pc.pc_url) {
      try {
        const res = await nativeCall("syncWithPc", Boolean(state.env.pc.auto_sync_pc));
        if (res && res.overview) {
          state.pcOnline = true;
          state.pcOverview = res.overview;
          if (!silentSync) {
            const pcN = (res.overview.videos || []).length;
            const pushedN = (res.queued_on_pc || []).length;
            showToast(t("syncedToast", pcN, pushedN));
          }
        }
      } catch (err) {
        state.pcOnline = false;
        if (!silentSync) showToast((err && err.message) || t("pillPcOffline"));
      }
    } else {
      state.pcOnline = false;
      state.pcOverview = null;
    }
    renderStatusPills();
    renderLibrary();
  }

  // ---- Agregar enlace de YouTube (subtitulos automaticos + traduccion local ML Kit) ----
  function setExtractProgress(title, pct) {
    const card = $("extractCard");
    if (!title) {
      card.style.display = "none";
      return;
    }
    card.style.display = "block";
    $("extractTitle").textContent = title;
    $("extractPct").textContent = pct ? `${pct}%` : "";
    $("extractFill").style.width = `${Math.max(8, Math.min(100, pct || 12))}%`;
  }

  function alignSecondaryCues(primaryCues, secondaryCues) {
    if (!secondaryCues || !secondaryCues.length) return primaryCues.map(() => "");
    return primaryCues.map((p) => {
      const mid = (p.a + p.b) / 2;
      let best = "";
      let bestOverlap = 0;
      for (const s of secondaryCues) {
        const ov = Math.min(p.b, s.b) - Math.max(p.a, s.a);
        if (ov > bestOverlap) {
          bestOverlap = ov;
          best = s.text;
        }
      }
      if (best) return best;
      // Fallback: mas cercano dentro de 1.5s
      let near = "";
      let minDist = 1500;
      for (const s of secondaryCues) {
        const d = Math.abs(((s.a + s.b) / 2) - mid);
        if (d < minDist) {
          minDist = d;
          near = s.text;
        }
      }
      return near;
    });
  }

  // Bilibili no da los subtitulos: los hace la PC a partir del audio
  async function addBilibiliUrl(url) {
    const hint = $("addHint");
    $("ytLoginBanner").style.display = "none";
    hint.style.display = "none";
    try {
      if (state.pcOnline) await nativeCall("sendVideoToPc", url, "Full HD 1080p (MP4 - Recomendado)");
      hint.textContent = t(state.pcOnline ? "biliSentPc" : "biliNeedsPc");
      hint.style.display = "block";
      if (state.pcOnline) {
        $("urlInput").value = "";
        refreshAll(true);
      }
    } catch (err) {
      showToast((err && err.message) || "Error");
    }
  }

  async function addYouTubeUrl(rawUrl) {
    if (/\b(bilibili\.com|b23\.tv|bili2233\.cn)\//i.test(rawUrl)) return addBilibiliUrl(rawUrl);
    const vid = parseYouTubeId(rawUrl);
    if (!vid) {
      showToast(t("invalidYtUrl"));
      return;
    }
    if (state.busyExtracting) return;

    $("ytLoginBanner").style.display = "none";
    $("addHint").style.display = "none";

    // Si ya esta listo localmente o en la PC, abrir directo
    const unified = getUnifiedVideos();
    const existing = unified.find((v) => v.id === vid && (v.has_subs || v.has_mp4 || (v.on_pc && v.pc_ready)));
    if (existing) {
      $("urlInput").value = "";
      openVideo(vid, "transcript");
      return;
    }

    state.busyExtracting = true;
    $("addSubmitBtn").disabled = true;
    setExtractProgress(t("stepFetchingYt"), 15);

    try {
      const ext = await nativeCall("extractYouTube", vid);

      if (!ext || !ext.ok) {
        const reason = (ext && ext.reason) || "ERROR";
        if (reason === "LOGIN_REQUIRED") {
          state.pendingRetryUrl = `https://www.youtube.com/watch?v=${vid}`;
          $("ytLoginBanner").style.display = "flex";
          return;
        }
        if (reason === "NO_ZH_SUBS" || reason === "EMPTY_TRACK") {
          if (state.pcOnline) {
            try {
              await nativeCall("sendVideoToPc", `https://www.youtube.com/watch?v=${vid}`, "Full HD 1080p (MP4 - Recomendado)");
              $("addHint").textContent = t("noZhSubsSentPc");
              $("addHint").style.display = "block";
              $("urlInput").value = "";
              refreshAll(true);
              return;
            } catch {}
          }
          $("addHint").textContent = t("noZhSubsNoPc");
          $("addHint").style.display = "block";
          return;
        }
        showToast((ext && ext.message) || "No pude cargar los subtítulos de YouTube.");
        return;
      }

      setExtractProgress(t("stepBuildingPinyin"), 45);
      const dict = await window.ChinoOffline.loadDict("mandarin-dict.json");
      const rawZh = ext.zh_cues || [];
      const esAligned = alignSecondaryCues(rawZh, ext.es_cues || []);
      const enAligned = alignSecondaryCues(rawZh, ext.en_cues || []);

      // Construir cues con Chino Simplificado + Pinyin con colores
      const cues = rawZh.map((c, idx) => {
        const ann = window.ChinoOffline.annotateLine(c.text, dict);
        return {
          i: idx,
          a: Math.max(0, Number(c.a || 0)),
          b: Math.max(Number(c.a || 0) + 400, Number(c.b || 0)),
          zh: ann.zh,
          py: ann.py,
          pyc_html: ann.pyc_html,
          pyc: ann.pyc,
          es: esAligned[idx] || "",
          en: enAligned[idx] || "",
        };
      });

      const hasEs = cues.some((c) => c.es);
      let hasEn = cues.some((c) => c.en);

      // Si no venia traduccion en el idioma activo del usuario, traducir en el telefono con ML Kit (gratis, local)
      const wantLang = state.subLang === "en" ? "en" : "es";
      if ((wantLang === "es" && !hasEs) || (wantLang === "en" && !hasEn)) {
        setExtractProgress(t("stepModelDl"), 55);
        const zhLines = cues.map((c) => c.zh);
        const translated = await nativeCall("translateLines", JSON.stringify(zhLines), wantLang);
        if (Array.isArray(translated)) {
          for (let i = 0; i < cues.length && i < translated.length; i++) {
            if (translated[i]) {
              cues[i][wantLang] = translated[i];
            }
          }
          if (wantLang === "en") hasEn = cues.some((c) => c.en);
        }
      }

      const palabras = window.ChinoOffline.extractVocabFromCues(cues, { hskMax: 6, dict });
      const vocabObj = { video_id: vid, ready: true, total: palabras.length, palabras };

      const metaObj = {
        id: vid,
        titulo: ext.titulo || vid,
        canal: ext.canal || "",
        duracion: Number(ext.duracion || 0),
        thumb_url: `https://i.ytimg.com/vi/${vid}/hqdefault.jpg`,
        source: "youtube",
        origen_chino: ext.zh_auto ? "YouTube (auto)" : "YouTube",
        embeddable: ext.embeddable !== false,
        pending_pc_sync: true,
        saved_at: Date.now(),
      };
      const cuesPayload = { cues, has_en: hasEn, vocab: vocabObj };

      await nativeCall("saveLocalVideo", JSON.stringify(metaObj), JSON.stringify(cuesPayload));
      $("urlInput").value = "";
      state.pendingRetryUrl = "";

      // Refrescar lista y sincronizar con PC en segundo plano si corresponde
      await refreshAll(true);
      await openVideo(vid, "transcript");
    } catch (err) {
      showToast((err && err.message) || "Error al procesar el video");
    } finally {
      state.busyExtracting = false;
      $("addSubmitBtn").disabled = false;
      setExtractProgress("", 0);
    }
  }

  // ---- Reproductor unificado (HTML5 <video> para MP4 offline/PC + YouTube IFrame Player) ----
  function loadYouTubeIframeApi() {
    if (window.YT && window.YT.Player) return Promise.resolve();
    if (state.ytApiPromise) return state.ytApiPromise;
    state.ytApiPromise = new Promise((resolve, reject) => {
      const prev = window.onYouTubeIframeAPIReady;
      window.onYouTubeIframeAPIReady = () => {
        if (prev) prev();
        resolve();
      };
      const s = document.createElement("script");
      s.src = "https://www.youtube.com/iframe_api";
      s.onerror = () => reject(new Error("No pude cargar el reproductor de YouTube."));
      document.head.appendChild(s);
    });
    return state.ytApiPromise;
  }

  function destroyYtPlayer() {
    clearInterval(state.ytTimer);
    state.ytTimer = null;
    if (state.ytPlayer) {
      try { state.ytPlayer.destroy(); } catch {}
      state.ytPlayer = null;
    }
    $("ytPlayerWrap").innerHTML = '<div id="ytPlayerHost"></div>';
    $("ytPlayerWrap").style.display = "none";
  }

  async function mountYouTubePlayer(vid) {
    destroyYtPlayer();
    $("videoEl").pause();
    $("videoEl").style.display = "none";
    $("ytEmbedFallback").style.display = "none";
    $("ytPlayerWrap").style.display = "block";
    state.activeModeKind = "youtube";

    try {
      await loadYouTubeIframeApi();
      if (state.activeVideoId !== vid) return;
      state.ytPlayer = new window.YT.Player("ytPlayerHost", {
        videoId: vid,
        width: "100%",
        height: "100%",
        playerVars: {
          playsinline: 1,
          rel: 0,
          modestbranding: 1,
          cc_load_policy: 0,
          iv_load_policy: 3,
          origin: "https://pablowdev.github.io",
        },
        events: {
          onReady: (ev) => {
            try {
              const rate = Number($("speedSelect").value) || 1;
              ev.target.setPlaybackRate(rate);
            } catch {}
          },
          onError: (ev) => {
            // 101 / 150 / 153: el autor bloqueo reproduccion embebida
            $("ytPlayerWrap").style.display = "none";
            $("ytEmbedFallback").style.display = "grid";
            $("fallbackSendPcBtn").style.display = state.pcOnline ? "inline-flex" : "none";
          },
        },
      });

      state.ytTimer = setInterval(() => {
        if (state.activeModeKind === "youtube" && state.ytPlayer && typeof state.ytPlayer.getCurrentTime === "function") {
          updateActiveCue(false);
        }
      }, 120);
    } catch {
      $("ytPlayerWrap").style.display = "none";
      $("ytEmbedFallback").style.display = "grid";
      $("fallbackSendPcBtn").style.display = state.pcOnline ? "inline-flex" : "none";
    }
  }

  function mountHtmlVideo(srcUrl) {
    destroyYtPlayer();
    $("ytEmbedFallback").style.display = "none";
    const videoEl = $("videoEl");
    videoEl.style.display = "block";
    state.activeModeKind = "video";
    if (videoEl.getAttribute("src") !== srcUrl) {
      videoEl.src = srcUrl;
    }
    videoEl.playbackRate = Number($("speedSelect").value) || 1;
  }

  function currentPlayMs() {
    if (state.activeModeKind === "youtube") {
      if (state.ytPlayer && typeof state.ytPlayer.getCurrentTime === "function") {
        return (state.ytPlayer.getCurrentTime() || 0) * 1000;
      }
      return 0;
    }
    return ($("videoEl").currentTime || 0) * 1000;
  }

  function isCurrentlyPlaying() {
    if (state.activeModeKind === "youtube") {
      return Boolean(state.ytPlayer && typeof state.ytPlayer.getPlayerState === "function" && state.ytPlayer.getPlayerState() === 1);
    }
    return !$("videoEl").paused;
  }

  function pausePlayback() {
    if (state.activeModeKind === "youtube") {
      try { state.ytPlayer && state.ytPlayer.pauseVideo(); } catch {}
    } else {
      $("videoEl").pause();
    }
  }

  function resumePlayback() {
    if (state.activeModeKind === "youtube") {
      try { state.ytPlayer && state.ytPlayer.playVideo(); } catch {}
    } else {
      $("videoEl").play().catch(() => {});
    }
  }

  function jumpToMs(ms, autoPlay = true) {
    const sec = Math.max(0, ms / 1000);
    if (state.activeModeKind === "youtube") {
      if (state.ytPlayer && typeof state.ytPlayer.seekTo === "function") {
        state.ytPlayer.seekTo(sec, true);
        if (autoPlay) state.ytPlayer.playVideo();
      }
    } else {
      const videoEl = $("videoEl");
      videoEl.currentTime = sec;
      if (autoPlay) videoEl.play().catch(() => {});
    }
    setTimeout(() => updateActiveCue(true), 60);
  }

  async function openVideo(vid, initialTab = "transcript") {
    state.activeVideoId = vid;
    state.playback = null;
    state.vocab = null;
    state.activeCueIndex = -1;
    state.enLoadingFor = null;
    state.fcKnown = new Set();

    $("libraryView").style.display = "none";
    $("playerView").style.display = "block";
    $("lookupPanel").style.display = "none";
    $("playerTitle").textContent = t("loadingVideo");
    $("playerSubtitleMeta").textContent = "";
    $("vocabTabCount").textContent = "";
    setSideTab(initialTab);
    window.scrollTo({ top: 0, behavior: "instant" });

    const unified = getUnifiedVideos();
    const item = unified.find((v) => v.id === vid);

    // Prioridad: 1) Copia offline MP4 en el telefono -> 2) Streaming HD desde PC -> 3) YouTube local
    let localRec = null;
    if (item && item.on_local) {
      try {
        localRec = await nativeCall("getLocalVideo", vid);
      } catch {}
    }

    if (localRec && localRec.has_mp4 && localRec.media_url) {
      applyLoadedVideo({
        video: {
          id: vid,
          titulo: localRec.summary.titulo || vid,
          canal: localRec.summary.canal || "",
          duracion: localRec.summary.duracion || 0,
          tamano: localRec.summary.tamano || 0,
          origen_chino: t("badgeOffline"),
          on_pc: Boolean(item && item.on_pc),
          has_mp4: true,
          anki_estado: (item && item.anki_estado) || "",
        },
        ready: (localRec.cues || []).length > 0,
        has_en: Boolean(localRec.has_en),
        cues: localRec.cues || [],
        vocab: localRec.vocab || null,
        kind: "video",
        mediaUrl: localRec.media_url,
      });
      return;
    }

    if (item && item.on_pc && state.pcOnline) {
      try {
        const pcData = await nativeCall("fetchPcVideo", vid, state.subLang);
        if (state.activeVideoId !== vid) return;
        const pv = pcData.video || {};
        const useHtmlVideo = Boolean(pv.has_video && pv.video_url);
        if (!useHtmlVideo && !onYouTube({ id: vid, url: pv.url })) {
          showToast(t("biliSentPc"));
          closeVideo();
          return;
        }
        applyLoadedVideo({
          video: {
            id: vid,
            titulo: pv.titulo || vid,
            canal: pv.canal || "",
            duracion: pv.duracion || 0,
            tamano: pv.tamano || 0,
            origen_chino: pv.origen_chino || t("badgePc"),
            on_pc: true,
            has_mp4: false,
            anki_estado: pv.anki_estado || "",
          },
          ready: Boolean(pcData.ready),
          has_en: Boolean(pcData.has_en),
          cues: pcData.cues || [],
          vocab: null,
          kind: useHtmlVideo ? "video" : "youtube",
          mediaUrl: pv.video_url || "",
          fromPc: true,
        });
        loadPcVocab(vid);
        return;
      } catch (err) {
        if (!localRec) {
          showToast((err && err.message) || "Error");
          closeVideo();
          return;
        }
      }
    }

    if (localRec) {
      applyLoadedVideo({
        video: {
          id: vid,
          titulo: localRec.summary.titulo || vid,
          canal: localRec.summary.canal || "",
          duracion: localRec.summary.duracion || 0,
          tamano: 0,
          origen_chino: localRec.summary.origen_chino || "YouTube",
          on_pc: Boolean(item && item.on_pc),
          has_mp4: false,
          anki_estado: (item && item.anki_estado) || "",
        },
        ready: (localRec.cues || []).length > 0,
        has_en: Boolean(localRec.has_en),
        cues: localRec.cues || [],
        vocab: localRec.vocab || null,
        kind: "youtube",
        mediaUrl: "",
      });
      return;
    }

    showToast("Video no disponible sin conexión.");
    closeVideo();
  }

  async function applyLoadedVideo(info) {
    const v = info.video;
    state.playback = {
      video: v,
      ready: info.ready,
      has_en: info.has_en,
      cues: info.cues || [],
      fromPc: Boolean(info.fromPc),
    };

    $("playerTitle").textContent = v.titulo;
    const meta = [v.canal, fmtDur(v.duracion), v.origen_chino, fmtSize(v.tamano)].filter(Boolean);
    $("playerSubtitleMeta").textContent = meta.join(" · ");

    // Botones de cabecera del reproductor
    const offBtn = $("playerOfflineBtn");
    if (v.on_pc && state.pcOnline) {
      offBtn.style.display = "inline-flex";
      offBtn.textContent = v.has_mp4 ? "📱" : "📥";
      offBtn.classList.toggle("active-toggle", Boolean(v.has_mp4));
    } else {
      offBtn.style.display = "none";
    }
    $("playerSendPcBtn").style.display = (state.pcOnline && !v.on_pc && v.id.length === 11 && pageUrl(v)) ? "inline-flex" : "none";

    const ankiBtn = $("sendAnkiBtn");
    if (v.on_pc && state.pcOnline) {
      ankiBtn.style.display = "inline-flex";
      if (v.anki_estado === "hecho") ankiBtn.textContent = t("ankiDone");
      else if (v.anki_estado === "pendiente") ankiBtn.textContent = t("ankiPending");
      else ankiBtn.textContent = t("ankiSend");
    } else {
      ankiBtn.style.display = "none";
    }

    if (info.kind === "video" && info.mediaUrl) {
      mountHtmlVideo(info.mediaUrl);
    } else {
      mountYouTubePlayer(v.id);
    }

    applyStudyPrefs();
    renderTranscript();
    updateActiveCue(true);

    if (info.vocab && info.vocab.ready) {
      state.vocab = info.vocab;
      $("vocabTabCount").textContent = `(${info.vocab.palabras.length})`;
      rebuildFlashcardDeck();
      renderVocab();
    } else if (!info.fromPc && info.cues && info.cues.length) {
      const dict = await window.ChinoOffline.loadDict("mandarin-dict.json").catch(() => null);
      const palabras = window.ChinoOffline.extractVocabFromCues(info.cues, { hskMax: 6, dict });
      state.vocab = { video_id: v.id, ready: true, total: palabras.length, palabras };
      $("vocabTabCount").textContent = `(${palabras.length})`;
      rebuildFlashcardDeck();
      renderVocab();
    }

    if (state.subLang === "en" && !info.has_en && info.cues && info.cues.length) {
      ensureEnglishReady(v.id);
    }
  }

  async function loadPcVocab(vid) {
    try {
      const data = await nativeCall("fetchPcVocab", vid, state.subLang);
      if (state.activeVideoId !== vid) return;
      state.vocab = data;
      $("vocabTabCount").textContent = data.ready ? `(${data.palabras.length})` : "";
      rebuildFlashcardDeck();
      renderVocab();
    } catch {}
  }

  async function ensureEnglishReady(vid) {
    if (!state.playback || !state.playback.cues.length || state.activeVideoId !== vid) return;
    if (state.playback.has_en || state.enLoadingFor === vid) return;
    state.enLoadingFor = vid;
    try {
      if (state.playback.fromPc && state.pcOnline) {
        const res = await nativeCall("fetchPcVideoEn", vid);
        if (state.activeVideoId !== vid || !state.playback) return;
        const arr = res.en || [];
        state.playback.cues.forEach((c, idx) => { c.en = arr[idx] || c.en || ""; });
        state.playback.has_en = arr.some(Boolean);
      } else {
        showToast(t("stepModelDl"));
        const zhLines = state.playback.cues.map((c) => c.zh);
        const arr = await nativeCall("translateLines", JSON.stringify(zhLines), "en");
        if (state.activeVideoId !== vid || !state.playback) return;
        if (Array.isArray(arr)) {
          state.playback.cues.forEach((c, idx) => { if (arr[idx]) c.en = arr[idx]; });
          state.playback.has_en = arr.some(Boolean);
          // Persistir la traduccion al ingles en disco
          try {
            const loc = await nativeCall("getLocalVideo", vid);
            await nativeCall(
              "saveLocalVideo",
              JSON.stringify(loc.summary),
              JSON.stringify({ cues: state.playback.cues, has_en: true, vocab: state.vocab })
            );
          } catch {}
        }
      }
      renderCurrentCueBox();
      renderTranscript();
      showToast(t("enReadyToast"));
    } catch {} finally {
      if (state.enLoadingFor === vid) state.enLoadingFor = null;
    }
  }

  function closeVideo() {
    destroyYtPlayer();
    const videoEl = $("videoEl");
    videoEl.pause();
    videoEl.removeAttribute("src");
    videoEl.load();
    state.activeVideoId = null;
    state.playback = null;
    $("playerView").style.display = "none";
    $("libraryView").style.display = "block";
    refreshAll(true);
  }

  // ---- Renderizado de subtitulos triples y guion ----
  function cueTranslation(c) {
    if (!c) return "";
    if (state.subLang === "en") return c.en || c.es || "";
    return c.es || c.en || "";
  }

  function showPyForMode() {
    return state.mode === "completo" || state.mode === "pinyin";
  }

  function showTransForMode() {
    return state.mode === "completo" || state.mode === "espanol";
  }

  function applyStudyPrefs() {
    document.body.classList.toggle("no-tone-colors", !state.toneColors);
    $("toggleColorsBtn").classList.toggle("active-toggle", state.toneColors);
    $("subStage").dataset.size = state.fontSize;

    const showOverlay = state.subPlace === "overlay" || state.subPlace === "both";
    const showBelow = state.subPlace === "below" || state.subPlace === "both";
    const ov = $("videoOverlaySubs");
    ov.style.display = showOverlay ? "block" : "none";
    ov.dataset.size = state.fontSize;
    ov.dataset.pos = state.overlayPos;

    $("stageLines").style.display = showBelow ? "flex" : "none";
    $("subStage").classList.toggle("compact", !showBelow);

    const posBtn = $("overlayPosBtn");
    posBtn.style.display = showOverlay ? "inline-flex" : "none";
    posBtn.textContent = state.overlayPos === "top" ? t("posTop") : t("posBottom");

    document.querySelectorAll("#subPlaceSwitch .seg-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.subPlace === state.subPlace);
    });
    document.querySelectorAll("#modeBar .mode-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.mode === state.mode);
    });

    renderCurrentCueBox();
    renderTranscript();
  }

  function findCueIndex(ms) {
    const cues = state.playback && state.playback.cues;
    if (!cues || !cues.length) return -1;
    let lo = 0, hi = cues.length - 1, ans = -1;
    while (lo <= hi) {
      const mid = (lo + hi) >> 1;
      if (cues[mid].a <= ms) { ans = mid; lo = mid + 1; }
      else hi = mid - 1;
    }
    if (ans >= 0 && ms <= cues[ans].b + 250) return ans;
    return -1;
  }

  function renderCurrentCueBox() {
    const cues = state.playback && state.playback.cues;
    if (!cues || !cues.length) return;
    const idx = state.activeCueIndex;
    const showPy = showPyForMode();
    const showTr = showTransForMode();

    if (idx < 0 || !cues[idx]) {
      $("cueCounter").textContent = t("linesCount", cues.length);
      $("stageZh").textContent = "···";
      $("stagePy").innerHTML = "";
      $("stageEs").textContent = "";
      $("ovZh").textContent = "";
      $("ovPy").innerHTML = "";
      $("ovEs").textContent = "";
      $("videoOverlaySubs").classList.add("empty");
      return;
    }

    const c = cues[idx];
    const tr = cueTranslation(c);
    $("cueCounter").textContent = t("lineOf", idx + 1, cues.length, fmtDur(c.a / 1000));
    $("stageZh").textContent = c.zh;
    $("stagePy").innerHTML = showPy ? (c.pyc_html || escapeHtml(c.py)) : "";
    $("stageEs").textContent = showTr ? tr : "";

    $("ovZh").textContent = c.zh;
    $("ovPy").innerHTML = showPy ? (c.pyc_html || escapeHtml(c.py)) : "";
    $("ovEs").textContent = showTr ? tr : "";
    $("videoOverlaySubs").classList.toggle("empty", !c.zh);
  }

  function scrollTranscriptContainerOnly(curEl) {
    const list = $("transcriptList");
    if (!list || !curEl) return;
    const listRect = list.getBoundingClientRect();
    const itemRect = curEl.getBoundingClientRect();
    const delta = (itemRect.top - listRect.top) - (list.clientHeight / 2) + (itemRect.height / 2);
    list.scrollTop = Math.max(0, list.scrollTop + delta);
  }

  function updateActiveCue(force = false) {
    if (!state.playback || !state.playback.cues.length) return;
    const ms = currentPlayMs();
    const idx = findCueIndex(ms);
    if (!force && idx === state.activeCueIndex) return;
    const prev = state.activeCueIndex;
    state.activeCueIndex = idx;
    renderCurrentCueBox();

    if (prev >= 0) {
      const oldEl = document.querySelector(`.cue-item[data-cue="${prev}"]`);
      if (oldEl) oldEl.classList.remove("active");
    }
    if (idx >= 0) {
      const curEl = document.querySelector(`.cue-item[data-cue="${idx}"]`);
      if (curEl) {
        curEl.classList.add("active");
        if ($("autoScrollCheck").checked && $("transcriptTab").style.display !== "none") {
          scrollTranscriptContainerOnly(curEl);
        }
      }
    }
  }

  function stepCue(delta) {
    const cues = state.playback && state.playback.cues;
    if (!cues || !cues.length) return;
    let target = state.activeCueIndex;
    if (target < 0) {
      const ms = currentPlayMs();
      target = cues.findIndex((c) => c.a >= ms);
      if (target < 0) target = cues.length - 1;
      if (delta < 0) target = Math.max(0, target - 1);
    } else {
      target = Math.max(0, Math.min(cues.length - 1, target + delta));
    }
    jumpToMs(cues[target].a, true);
  }

  function renderTranscript() {
    const cues = state.playback && state.playback.cues;
    const list = $("transcriptList");
    if (!cues || !cues.length) {
      list.innerHTML = "";
      return;
    }
    const q = ($("transcriptSearch").value || "").trim().toLowerCase();
    const showPy = showPyForMode();
    const showTr = showTransForMode();
    const matched = q
      ? cues.filter((c) => `${c.zh} ${c.py} ${c.es} ${c.en}`.toLowerCase().includes(q))
      : cues;

    if (!matched.length) {
      list.innerHTML = `<div class="muted small" style="padding:14px;">${escapeHtml(t("noTranscriptMatch"))}</div>`;
      return;
    }

    list.innerHTML = matched.map((c) => {
      const tr = cueTranslation(c);
      return `
        <div class="cue-item ${c.i === state.activeCueIndex ? "active" : ""}" data-cue="${c.i}" data-seek="${c.a}">
          <div class="cue-item-head">
            <span>${fmtDur(c.a / 1000)}</span>
            <button type="button" class="btn-link tiny" data-lookup-cue="${c.i}">🔍</button>
          </div>
          <div class="cue-item-zh">${escapeHtml(c.zh)}</div>
          ${showPy && c.py ? `<div class="cue-item-py">${c.pyc_html || escapeHtml(c.py)}</div>` : ""}
          ${showTr && tr ? `<div class="cue-item-es">${escapeHtml(tr)}</div>` : ""}
        </div>
      `;
    }).join("");
  }

  // ---- Diccionario HSK palabra por palabra ----
  function wordMeaningsOrder(item) {
    if (state.subLang === "en") {
      return [item.significado_en || item.significado_es || "", item.significado_en ? (item.significado_es || "") : ""];
    }
    return [item.significado_es || item.significado_en || "", item.significado_es ? (item.significado_en || "") : ""];
  }

  async function inspectText(text) {
    const clean = (text || "").trim();
    if (!clean || clean === "···") return;
    state.wasPlayingBeforeLookup = isCurrentlyPlaying();
    if (state.wasPlayingBeforeLookup) pausePlayback();

    const panel = $("lookupPanel");
    const body = $("lookupBody");
    panel.style.display = "block";
    body.innerHTML = `<span class="muted small">${escapeHtml(t("analyzing"))}</span>`;

    try {
      let data = null;
      if (state.pcOnline) {
        try { data = await nativeCall("lookupOnPc", clean); } catch {}
      }
      if (!data) {
        const dict = await window.ChinoOffline.loadDict("mandarin-dict.json");
        data = window.ChinoOffline.lookupWordOrChars(clean, dict);
      }
      const hanTokens = ((data && data.tokens) || []).filter((tok) => tok.is_han);
      if (!hanTokens.length) {
        body.innerHTML = `<span class="muted small">${escapeHtml(t("noHanziLine"))}</span>`;
        return;
      }
      body.innerHTML = hanTokens.map((tok) => {
        const [primary, secondary] = wordMeaningsOrder(tok);
        return `
          <div class="word-chip">
            <div class="word-chip-top">
              <span class="word-chip-hz">${escapeHtml(tok.hanzi)}</span>
              ${tok.nivel ? `<span class="hsk-pill">HSK ${tok.nivel >= 7 ? "7-9" : tok.nivel}</span>` : ""}
            </div>
            <div class="word-chip-py">${tok.pinyin_html || escapeHtml(tok.pinyin_plain)}</div>
            ${primary ? `<div class="word-chip-es">${escapeHtml(primary)}</div>` : ""}
            ${secondary ? `<div class="word-chip-en">${escapeHtml(secondary)}</div>` : (!primary ? `<div class="word-chip-en">${escapeHtml(t("noHskEntry"))}</div>` : "")}
          </div>
        `;
      }).join("");
    } catch (err) {
      body.innerHTML = `<span class="muted small">${escapeHtml(String((err && err.message) || err))}</span>`;
    }
  }

  function closeLookup() {
    $("lookupPanel").style.display = "none";
    if (state.wasPlayingBeforeLookup) {
      resumePlayback();
      state.wasPlayingBeforeLookup = false;
    }
  }

  // ---- Vocabulario y Tarjetas HSK ----
  function getFilteredVocab() {
    const all = (state.vocab && state.vocab.palabras) || [];
    if (state.hskFilter === "all") return all;
    const lv = Number(state.hskFilter);
    if (lv >= 4) return all.filter((w) => Number(w.nivel) >= 4);
    return all.filter((w) => Number(w.nivel) === lv);
  }

  function rebuildFlashcardDeck() {
    state.fcDeck = getFilteredVocab().slice();
    state.fcIndex = 0;
    state.fcFlipped = false;
  }

  function vocabContextTrans(w) {
    if (state.subLang === "en") return w.contexto_en || w.contexto_es || "";
    return w.contexto_es || w.contexto_en || "";
  }

  function renderVocab() {
    const listPane = $("vocabListPane");
    const fcPane = $("flashcardPane");
    if (!state.vocab || !state.vocab.ready) {
      listPane.style.display = "flex";
      fcPane.style.display = "none";
      listPane.innerHTML = `<div class="muted small" style="padding:14px;">${escapeHtml(t("vocabEmpty"))}</div>`;
      return;
    }
    const words = getFilteredVocab();
    if (state.vocabView === "flashcards") {
      listPane.style.display = "none";
      fcPane.style.display = "flex";
      renderFlashcard();
      return;
    }
    fcPane.style.display = "none";
    listPane.style.display = "flex";
    if (!words.length) {
      listPane.innerHTML = `<div class="muted small" style="padding:14px;">${escapeHtml(t("vocabEmpty"))}</div>`;
      return;
    }
    listPane.innerHTML = words.map((w) => {
      const [primary, secondary] = wordMeaningsOrder(w);
      return `
        <div class="vocab-card">
          <div class="vocab-card-top">
            <div>
              <span class="vocab-hanzi">${escapeHtml(w.hanzi)}</span>
              <span class="vocab-py">${w.pinyin_html}</span>
            </div>
            <span class="hsk-pill">HSK ${w.nivel >= 7 ? "7-9" : w.nivel}</span>
          </div>
          <div class="vocab-es">${escapeHtml(primary)}</div>
          ${secondary ? `<div class="vocab-en">${escapeHtml(secondary)}</div>` : ""}
          <div class="vocab-ctx">
            <div>${w.contexto_zh_html}</div>
            <div class="vocab-ctx-foot">
              <span class="muted small">${escapeHtml(vocabContextTrans(w))}</span>
              <button type="button" class="btn btn-subtle btn-xs" data-jump-ms="${w.tiempo_ms}">▶ ${escapeHtml(w.tiempo_str)}</button>
            </div>
          </div>
        </div>
      `;
    }).join("");
  }

  function currentFlashcard() {
    const remaining = state.fcDeck.filter((w) => !state.fcKnown.has(w.hanzi));
    return remaining.length ? remaining[state.fcIndex % remaining.length] : null;
  }

  function renderFlashcard() {
    const remaining = state.fcDeck.filter((w) => !state.fcKnown.has(w.hanzi));
    const total = state.fcDeck.length;
    const knownCount = total - remaining.length;
    $("fcProgressText").textContent = t("fcProgress", knownCount, total, remaining.length);
    if (!total) {
      $("fcHsk").textContent = "";
      $("fcHanzi").textContent = t("fcNoCards");
      $("fcCtxZh").textContent = t("fcTryOther");
      $("fcBack").style.display = "none";
      return;
    }
    if (!remaining.length) {
      $("fcHsk").textContent = t("fcDoneBadge");
      $("fcHanzi").textContent = "太棒了！";
      $("fcCtxZh").textContent = t("fcDoneDesc");
      $("fcBack").style.display = "none";
      return;
    }
    if (state.fcIndex >= remaining.length) state.fcIndex = 0;
    const w = remaining[state.fcIndex];
    const [primary, secondary] = wordMeaningsOrder(w);
    $("fcHsk").textContent = `HSK ${w.nivel >= 7 ? "7-9" : w.nivel}`;
    $("fcHanzi").textContent = w.hanzi;
    $("fcCtxZh").innerHTML = w.contexto_zh_html;
    $("fcPinyin").innerHTML = w.pinyin_html;
    $("fcMeaningPrimary").textContent = primary;
    $("fcMeaningSecondary").textContent = secondary;
    $("fcCtxPy").innerHTML = w.contexto_py_html;
    $("fcCtxTrans").textContent = vocabContextTrans(w);
    $("fcBack").style.display = state.fcFlipped ? "block" : "none";
    $("fcJumpBtn").dataset.jumpMs = String(w.tiempo_ms);
    $("fcJumpBtn").textContent = t("listenScene", w.tiempo_str);
  }

  function setSideTab(tab) {
    document.querySelectorAll(".side-tab").forEach((b) => b.classList.toggle("active", b.dataset.tab === tab));
    $("transcriptTab").style.display = tab === "transcript" ? "flex" : "none";
    $("vocabTab").style.display = tab === "vocab" ? "flex" : "none";
  }

  // ---- Guardar copia offline desde PC ----
  async function toggleSaveOffline(vid) {
    if (state.savingOfflineIds.has(vid)) return;
    const item = getUnifiedVideos().find((v) => v.id === vid);
    if (item && item.has_mp4) {
      await nativeCall("deleteLocalVideo", vid, true);
      showToast(t("removedOfflineToast"));
      await refreshAll(true);
      if (state.activeVideoId === vid && state.playback) {
        state.playback.video.has_mp4 = false;
        $("playerOfflineBtn").textContent = "📥";
        $("playerOfflineBtn").classList.remove("active-toggle");
      }
      return;
    }
    state.savingOfflineIds.set(vid, 2);
    renderLibrary();
    try {
      await nativeCall("downloadPcOffline", vid);
      showToast(t("savedOfflineToast"));
      await refreshAll(true);
      if (state.activeVideoId === vid && state.playback) {
        state.playback.video.has_mp4 = true;
        $("playerOfflineBtn").textContent = "📱";
        $("playerOfflineBtn").classList.add("active-toggle");
      }
    } catch (err) {
      showToast((err && err.message) || "Error al guardar sin conexión");
    } finally {
      state.savingOfflineIds.delete(vid);
      renderLibrary();
    }
  }

  // ---- Modal de ajustes (YouTube + PC) ----
  function openSettingsModal() {
    refreshEnvSync();
    $("pcAutoSyncCheck").checked = !(state.env.pc && state.env.pc.auto_sync_pc === false);
    $("pcModalStatus").style.display = "none";
    renderStatusPills();
    $("settingsModal").style.display = "flex";
  }

  async function pairPcFromQr(qrValue) {
    const st = $("pcModalStatus");
    const scanBtn = $("scanQrBtn");
    $("settingsModal").style.display = "flex";
    st.style.display = "block";
    st.textContent = t("pcConnectingQr");
    if (scanBtn) scanBtn.disabled = true;
    try {
      const autoSync = $("pcAutoSyncCheck").checked;
      const res = await nativeCall("pairWithQr", qrValue, autoSync);
      if (res && res.connected && res.overview) {
        state.pcOnline = true;
        state.pcOverview = res.overview;
        const pcN = (res.overview.videos || []).length;
        const pushedN = (res.queued_on_pc || []).length;
        $("settingsModal").style.display = "none";
        st.style.display = "none";
        showToast(t("syncedToast", pcN, pushedN));
        await refreshAll(true);
      } else {
        st.textContent = "No pude conectar con tu PC.";
      }
    } catch (err) {
      st.textContent = (err && err.message) || "No pude conectar con tu PC.";
    } finally {
      if (scanBtn) scanBtn.disabled = false;
    }
  }

  // ---- Eventos desde Kotlin ----
  window.__chinoEvent = (name, payload) => {
    if (name === "shared_link" && payload && payload.text) {
      const m = String(payload.text).match(/https?:\/\/\S+/);
      const url = m ? m[0] : String(payload.text).trim();
      if (state.activeVideoId) closeVideo();
      $("urlInput").value = url;
      addYouTubeUrl(url);
    } else if (name === "yt_login_result") {
      refreshEnvSync();
      renderStatusPills();
      if (payload && payload.logged_in) {
        $("ytLoginBanner").style.display = "none";
        showToast(t("ytLoggedInToast"));
        if (state.pendingRetryUrl) {
          const retry = state.pendingRetryUrl;
          state.pendingRetryUrl = "";
          addYouTubeUrl(retry);
        }
      }
    } else if (name === "translate_progress" && payload) {
      if (state.busyExtracting) {
        if (payload.stage === "model") {
          setExtractProgress(t("stepModelDl"), 55);
        } else {
          const fn = payload.lang === "en" ? "stepTranslatingEn" : "stepTranslatingEs";
          setExtractProgress(t(fn, payload.pct || 60), Math.min(98, 55 + Math.round((payload.pct || 0) * 0.43)));
        }
      }
    } else if (name === "offline_dl_progress" && payload && payload.id) {
      state.savingOfflineIds.set(payload.id, Number(payload.pct || 0));
      if (!state.activeVideoId) renderLibrary();
    } else if (name === "qr_scanned" && payload && payload.value) {
      pairPcFromQr(payload.value);
    } else if (name === "qr_error" && payload && payload.message) {
      showToast(payload.message);
    } else if (name === "update_state") {
      renderUpdate();
    }
  };

  // Boton Atras de Android
  window.__chinoHandleBack = () => {
    if ($("settingsModal").style.display !== "none") {
      $("settingsModal").style.display = "none";
      return true;
    }
    if ($("lookupPanel").style.display !== "none") {
      closeLookup();
      return true;
    }
    if (state.activeVideoId) {
      closeVideo();
      return true;
    }
    return false;
  };

  function bindEvents() {
    $("brandBtn").addEventListener("click", () => { if (state.activeVideoId) closeVideo(); });
    $("backToLibBtn").addEventListener("click", closeVideo);
    $("openSettingsBtn").addEventListener("click", openSettingsModal);
    $("statusPillBtn").addEventListener("click", openSettingsModal);

    $("uiLangSwitch").addEventListener("click", (e) => {
      const btn = e.target.closest("[data-ui-lang]");
      if (btn) setUiLanguage(btn.dataset.uiLang);
    });
    $("subLangSwitch").addEventListener("click", (e) => {
      const btn = e.target.closest("[data-sub-lang]");
      if (btn) setSubLanguage(btn.dataset.subLang);
    });

    $("pasteBtn").addEventListener("click", async () => {
      try {
        const text = await navigator.clipboard.readText();
        if (text) {
          const m = text.match(/https?:\/\/\S+/);
          $("urlInput").value = m ? m[0] : text.trim();
          showToast(t("pastedToast"));
        }
      } catch {
        $("urlInput").focus();
        showToast(t("pasteManualToast"));
      }
    });

    $("addForm").addEventListener("submit", (e) => {
      e.preventDefault();
      addYouTubeUrl($("urlInput").value);
    });

    $("updateBtn").addEventListener("click", () => {
      if ($("updateBtn").dataset.page) window.ChinoAndroid.openExternalUrl(DOWNLOAD_PAGE);
      else window.ChinoAndroid.updateApp();
    });
    $("updateLaterBtn").addEventListener("click", () => {
      localStorage.setItem("chinotv_update_later", $("updateLaterBtn").dataset.key);
      renderUpdate();
    });

    $("ytLoginBannerBtn").addEventListener("click", () => {
      window.ChinoAndroid && window.ChinoAndroid.openYouTubeLogin();
    });
    $("ytLoginBtn").addEventListener("click", () => {
      window.ChinoAndroid && window.ChinoAndroid.openYouTubeLogin();
    });
    $("ytLogoutBtn").addEventListener("click", async () => {
      await nativeCall("logoutYouTube");
      refreshEnvSync();
      renderStatusPills();
      showToast(t("ytLoggedOutToast"));
    });

    $("scanQrBtn").addEventListener("click", () => {
      window.ChinoAndroid && window.ChinoAndroid.scanQrForPc();
    });

    $("pcSyncNowBtn").addEventListener("click", () => refreshAll(false));
    $("syncNowQuickBtn").addEventListener("click", () => refreshAll(false));
    $("pcAutoSyncCheck").addEventListener("change", (e) => {
      window.ChinoAndroid && window.ChinoAndroid.setAutoSyncPc(Boolean(e.target.checked));
    });
    $("pcDisconnectBtn").addEventListener("click", async () => {
      await nativeCall("disconnectPc");
      state.pcOnline = false;
      state.pcOverview = null;
      $("pcModalStatus").style.display = "none";
      showToast(t("pcDisconnectedToast"));
      await refreshAll(true);
    });

    $("statusFilters").addEventListener("click", (e) => {
      const chip = e.target.closest(".chip");
      if (!chip) return;
      state.filter = chip.dataset.filter;
      document.querySelectorAll("#statusFilters .chip").forEach((c) => c.classList.toggle("active", c === chip));
      renderLibrary();
    });

    $("searchInput").addEventListener("input", (e) => {
      state.search = e.target.value;
      renderLibrary();
    });

    $("videoGrid").addEventListener("click", async (e) => {
      const openBtn = e.target.closest("[data-open-video]");
      if (openBtn) { openVideo(openBtn.dataset.openVideo, "transcript"); return; }

      const vocabBtn = e.target.closest("[data-open-vocab]");
      if (vocabBtn) { openVideo(vocabBtn.dataset.openVocab, "vocab"); return; }

      const offBtn = e.target.closest("[data-toggle-offline]");
      if (offBtn) { toggleSaveOffline(offBtn.dataset.toggleOffline); return; }

      const sendPcBtn = e.target.closest("[data-send-pc]");
      if (sendPcBtn) {
        const vid = sendPcBtn.dataset.sendPc;
        try {
          const item = getUnifiedVideos().find((v) => v.id === vid) || { id: vid };
          await nativeCall("sendVideoToPc", pageUrl(item), "Full HD 1080p (MP4 - Recomendado)");
          showToast(t("sentToPcToast"));
          refreshAll(true);
        } catch (err) {
          showToast((err && err.message) || "Error");
        }
        return;
      }

      const delBtn = e.target.closest("[data-delete-video]");
      if (delBtn) {
        const vid = delBtn.dataset.deleteVideo;
        const item = getUnifiedVideos().find((v) => v.id === vid);
        if (!item) return;
        const msg = item.on_pc && state.pcOnline ? t("confirmDeletePc") : t("confirmDeleteLocal");
        if (!confirm(msg)) return;
        try {
          if (item.on_local) await nativeCall("deleteLocalVideo", vid, false);
          if (item.on_pc && state.pcOnline) await nativeCall("deleteOnPc", vid);
          showToast(t("deletedToast"));
          await refreshAll(true);
        } catch (err) {
          showToast((err && err.message) || "Error");
        }
      }
    });

    // Controles del reproductor
    const videoEl = $("videoEl");
    videoEl.addEventListener("timeupdate", () => updateActiveCue(false));
    videoEl.addEventListener("seeked", () => updateActiveCue(true));

    $("stageZh").addEventListener("click", () => {
      const cues = state.playback && state.playback.cues;
      if (cues && state.activeCueIndex >= 0) inspectText(cues[state.activeCueIndex].zh);
    });
    $("ovZh").addEventListener("click", (e) => {
      e.stopPropagation();
      const cues = state.playback && state.playback.cues;
      if (cues && state.activeCueIndex >= 0) inspectText(cues[state.activeCueIndex].zh);
    });
    $("inspectCurrentBtn").addEventListener("click", () => {
      const cues = state.playback && state.playback.cues;
      if (cues && state.activeCueIndex >= 0) inspectText(cues[state.activeCueIndex].zh);
      else showToast(t("playToInspectToast"));
    });
    $("closeLookupBtn").addEventListener("click", closeLookup);

    $("modeBar").addEventListener("click", (e) => {
      const btn = e.target.closest(".mode-btn");
      if (!btn) return;
      state.mode = btn.dataset.mode;
      localStorage.setItem("chinotv_mode", state.mode);
      applyStudyPrefs();
    });

    $("prevCueBtn").addEventListener("click", () => stepCue(-1));
    $("nextCueBtn").addEventListener("click", () => stepCue(1));
    $("repeatCueBtn").addEventListener("click", () => {
      const cues = state.playback && state.playback.cues;
      if (!cues || !cues.length) return;
      const idx = state.activeCueIndex >= 0 ? state.activeCueIndex : 0;
      jumpToMs(cues[idx].a, true);
    });

    $("speedSelect").addEventListener("change", (e) => {
      const r = Number(e.target.value) || 1;
      if (state.activeModeKind === "youtube") {
        try { state.ytPlayer && state.ytPlayer.setPlaybackRate(r); } catch {}
      } else {
        videoEl.playbackRate = r;
      }
    });

    const sizes = ["sm", "md", "lg"];
    $("fontDownBtn").addEventListener("click", () => {
      state.fontSize = sizes[Math.max(0, sizes.indexOf(state.fontSize) - 1)];
      localStorage.setItem("chinotv_size", state.fontSize);
      applyStudyPrefs();
    });
    $("fontUpBtn").addEventListener("click", () => {
      state.fontSize = sizes[Math.min(sizes.length - 1, sizes.indexOf(state.fontSize) + 1)];
      localStorage.setItem("chinotv_size", state.fontSize);
      applyStudyPrefs();
    });
    $("toggleColorsBtn").addEventListener("click", () => {
      state.toneColors = !state.toneColors;
      localStorage.setItem("chinotv_colors", state.toneColors ? "1" : "0");
      applyStudyPrefs();
    });
    $("subPlaceSwitch").addEventListener("click", (e) => {
      const btn = e.target.closest("[data-sub-place]");
      if (!btn) return;
      state.subPlace = btn.dataset.subPlace;
      localStorage.setItem("chinotv_sub_place_v2", state.subPlace);
      applyStudyPrefs();
    });
    $("overlayPosBtn").addEventListener("click", () => {
      state.overlayPos = state.overlayPos === "top" ? "bottom" : "top";
      localStorage.setItem("chinotv_overlay_pos", state.overlayPos);
      applyStudyPrefs();
    });
    $("fullscreenBtn").addEventListener("click", () => {
      const shell = $("videoShell");
      if (document.fullscreenElement) document.exitFullscreen().catch(() => {});
      else if (shell.requestFullscreen) shell.requestFullscreen().catch(() => {});
    });

    $("playerOfflineBtn").addEventListener("click", () => {
      if (state.activeVideoId) toggleSaveOffline(state.activeVideoId);
    });
    $("playerSendPcBtn").addEventListener("click", async () => {
      if (!state.activeVideoId) return;
      try {
        const item = getUnifiedVideos().find((v) => v.id === state.activeVideoId) || { id: state.activeVideoId };
        await nativeCall("sendVideoToPc", pageUrl(item), "Full HD 1080p (MP4 - Recomendado)");
        showToast(t("sentToPcToast"));
        $("playerSendPcBtn").style.display = "none";
      } catch (err) {
        showToast((err && err.message) || "Error");
      }
    });
    $("fallbackSendPcBtn").addEventListener("click", () => $("playerSendPcBtn").click());
    $("fallbackOpenYtBtn").addEventListener("click", () => {
      if (state.activeVideoId && window.ChinoAndroid) {
        window.ChinoAndroid.openExternalUrl(`https://www.youtube.com/watch?v=${state.activeVideoId}`);
      }
    });
    $("sendAnkiBtn").addEventListener("click", async () => {
      if (!state.activeVideoId) return;
      try {
        const res = await nativeCall("sendToAnki", state.activeVideoId);
        showToast((res && res.mensaje) || t("ankiSentToast"));
        $("sendAnkiBtn").textContent = t("ankiPending");
      } catch (err) {
        showToast((err && err.message) || "Error");
      }
    });

    // Guion y tarjetas
    document.querySelectorAll(".side-tab").forEach((btn) => {
      btn.addEventListener("click", () => setSideTab(btn.dataset.tab));
    });
    $("transcriptSearch").addEventListener("input", renderTranscript);
    $("transcriptList").addEventListener("click", (e) => {
      const look = e.target.closest("[data-lookup-cue]");
      if (look) {
        e.stopPropagation();
        const c = state.playback && state.playback.cues[Number(look.dataset.lookupCue)];
        if (c) inspectText(c.zh);
        return;
      }
      const item = e.target.closest(".cue-item");
      if (item) jumpToMs(Number(item.dataset.seek), true);
    });

    $("hskFilters").addEventListener("click", (e) => {
      const chip = e.target.closest(".chip");
      if (!chip) return;
      state.hskFilter = chip.dataset.hsk;
      document.querySelectorAll("#hskFilters .chip").forEach((c) => c.classList.toggle("active", c === chip));
      rebuildFlashcardDeck();
      renderVocab();
    });
    $("vocabViewSwitch").addEventListener("click", (e) => {
      const btn = e.target.closest(".seg-btn");
      if (!btn) return;
      state.vocabView = btn.dataset.view;
      document.querySelectorAll("#vocabViewSwitch .seg-btn").forEach((b) => b.classList.toggle("active", b === btn));
      renderVocab();
    });
    $("vocabListPane").addEventListener("click", (e) => {
      const btn = e.target.closest("[data-jump-ms]");
      if (btn) {
        jumpToMs(Number(btn.dataset.jumpMs), true);
        window.scrollTo({ top: 0, behavior: "smooth" });
      }
    });
    $("flashcardBox").addEventListener("click", () => {
      if (!currentFlashcard()) return;
      state.fcFlipped = !state.fcFlipped;
      renderFlashcard();
    });
    $("fcJumpBtn").addEventListener("click", () => {
      jumpToMs(Number($("fcJumpBtn").dataset.jumpMs || 0), true);
    });
    $("fcAgainBtn").addEventListener("click", () => {
      if (!currentFlashcard()) return;
      state.fcIndex += 1;
      state.fcFlipped = false;
      renderFlashcard();
    });
    $("fcKnowBtn").addEventListener("click", () => {
      const w = currentFlashcard();
      if (!w) return;
      state.fcKnown.add(w.hanzi);
      state.fcFlipped = false;
      renderFlashcard();
    });
    $("fcResetBtn").addEventListener("click", () => {
      state.fcKnown.clear();
      state.fcIndex = 0;
      state.fcFlipped = false;
      renderFlashcard();
    });

    document.querySelectorAll("[data-close-modal]").forEach((btn) => {
      btn.addEventListener("click", () => { $(btn.dataset.closeModal).style.display = "none"; });
    });
    document.querySelectorAll(".modal-bg").forEach((bg) => {
      bg.addEventListener("click", (e) => { if (e.target === bg) bg.style.display = "none"; });
    });
  }

  async function init() {
    refreshEnvSync();
    bindEvents();
    applyUiLanguage();
    applyStudyPrefs();
    await refreshAll(true);
    setInterval(() => {
      if (!state.activeVideoId && state.env.pc && state.env.pc.pc_url) {
        refreshAll(true);
      }
    }, 15000);
  }

  init();
})();
