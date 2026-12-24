(() => {
  "use strict";

  const I18N = {
    es: {
      docTitle: "Chino TV · Aprender mandarín mirando videos",
      brandTitle: "Volver al inicio",
      taglineEs: "中文 · Pinyin · Español",
      taglineEn: "中文 · Pinyin · English",
      tvBtnFull: "Tele / Stremio",
      dlReady: "● Descargador HD listo",
      dlReadyShort: "● HD",
      dlReadyTitle: "El descargador local está conectado: los enlaces de YouTube bajan en HD con tus subtítulos.",
      dlAddonOnly: "● Modo básico",
      dlAddonOnlyShort: "● Básico",
      dlAddonOnlyTitle: "El descargador HD está apagado. Prendelo desde Chino TV en tu PC.",
      offline: "Sin conexión",
      heroTitle: "Tu biblioteca de chino",
      heroDesc: "Pegá un enlace de YouTube para bajarlo con los 3 subtítulos, o mirá tus videos acá mismo y en Stremio.",
      tone1: "1º", tone2: "2º", tone3: "3º", tone4: "4º", tone5: "neutro",
      urlPlaceholder: "Pegá un enlace de YouTube acá...",
      paste: "Pegar",
      q1080: "1080p HD (Recomendado)",
      q720: "720p (más liviano)",
      qMax: "Máxima (hasta 4K)",
      addVideo: "+ Agregar video",
      openLocalBtn: "📁 Video del dispositivo",
      filterOffline: "📱 Sin conexión",
      offlinePill: "📱 Sin conexión",
      offlineBannerText: "Modo sin conexión: podés ver tus videos guardados o abrir archivos de este dispositivo.",
      savedOfflineBadge: "📱 Sin conexión",
      localDeviceBadge: "📱 En este dispositivo",
      saveOfflineBtn: "📥 Guardar para ver sin conexión",
      savingOfflinePct: (p) => `Guardando sin conexión (${p}%)...`,
      removeOfflineBtn: "✓ Guardado sin conexión (Quitar copia local)",
      savedOfflineToast: "Video guardado para ver sin conexión",
      removedOfflineToast: "Copia local eliminada",
      saveOfflineTip: "Guardar en este dispositivo para ver sin conexión",
      dlSecOffline: "Guardar en este dispositivo (sin conexión)",
      localModalTitle: "📁 Estudiar desde este dispositivo",
      localModalDesc: "Procesa chino simplificado, pinyin por colores, diccionario HSK y tarjetas directamente en tu dispositivo, incluso sin conexión.",
      impTabVideo: "🎬 Video + subtítulos",
      impTabText: "📝 Texto en chino",
      impVideoLabel: "1. Archivo de video (.mp4, .mov, .webm)",
      impZhLabel: "2. Subtítulos en chino (.srt o .vtt)",
      impTrLabel: "3. Traducción en español o inglés (opcional, .srt/.vtt)",
      impSaveCheck: "Guardar en este dispositivo para ver sin conexión",
      impStartBtn: "Abrir con subtítulos triples",
      impTextTitleLabel: "Título (opcional)",
      impTextTitlePh: "Ej. Diálogo de viaje...",
      impTextAreaLabel: "Pegá frases o texto en chino (una frase por línea)",
      impTextAreaPh: "早上好，好久不见！\n我们明天去北京吧。",
      impTextBtn: "Generar pinyin y tarjetas HSK",
      impProcessing: "Procesando subtítulos y diccionario HSK...",
      impNeedText: "Pegá al menos una línea en chino.",
      impNoCues: "No encontré subtítulos válidos en ese archivo (.srt o .vtt).",
      textStudyLabel: "Estudio de texto",
      downloadingPc: "Descargando en tu PC",
      cancel: "Cancelar",
      techDetails: "Ver detalles",
      queueTitle: "En cola para descargar",
      remove: "Quitar",
      yourVideos: "Tus videos",
      filterAll: "Todos",
      filterReady: "Listos",
      filterWorking: "En proceso",
      searchPlaceholder: "Buscar por título o canal...",
      emptyNoVideos: "Todavía no hay videos. Pegá un enlace de YouTube arriba para empezar.",
      emptyNoMatch: "No encontré videos con ese filtro.",
      statusReady: "✓ Listo",
      statusError: "Error",
      preparing: "Preparando...",
      watchBtn: "▶ Mirar",
      cardsBtn: "🃏 Tarjetas",
      dlTooltip: "Descargar MP4, SRT o Anki",
      delTooltip: "Quitar de la lista (no borra archivos de tu carpeta)",
      confirmDelete: "¿Quitar este video de la lista? El archivo en tu PC no se borra.",
      deletedToast: "Video quitado de la lista",
      backToLib: "← Biblioteca",
      loadingVideo: "Cargando video...",
      downloadBtn: "⬇ Descargar",
      ankiDone: "✓ En tu Anki",
      ankiPending: "⏳ Anki pendiente",
      ankiSend: "⚡ Mi Anki",
      ankiSentToast: "Anotado para agregar a tu Anki",
      videoMissing: "Este video todavía se está bajando o no tiene archivo local disponible.",
      inspectWords: "🔍 Ver palabras",
      playPrompt: "▶ Dale play al video para ver los subtítulos",
      lookupTitle: "Desglose de palabras (HSK)",
      closeBtn: "Cerrar ✕",
      analyzing: "Analizando palabras...",
      noHanziLine: "Esta línea no tiene caracteres chinos.",
      noHskEntry: "Sin entrada HSK",
      lookupErr: "No pude analizar la frase",
      modeFull: "Completo",
      modeNoTrans: "Sin traducción",
      modeNoPinyin: "Sin pinyin",
      modeHanzi: "Solo chino",
      prevCue: "⏮ Anterior",
      repeatCue: "↺ Repetir",
      nextCue: "Siguiente ⏭",
      colorsBtn: "Colores",
      placeBelow: "Debajo",
      placeOverlay: "Sobre video",
      placeBoth: "Ambos",
      posBottom: "⬇ Abajo",
      posTop: "⬆ Arriba",
      posBtnTitle: "Mover los subtítulos arriba o abajo sobre el video",
      fullscreenShort: "Completa",
      fullscreenTitle: "Pantalla completa con subtítulos triples",
      shortcutsHint: "Atajos en PC: Espacio pausa · R repetir frase · A / D frase anterior/siguiente · 1–4 cambiar modo",
      tabTranscript: "📝 Guion",
      tabVocab: "🃏 Tarjetas HSK",
      transcriptSearch: "Buscar en el guion...",
      followVideo: "Seguir",
      loadingTranscript: "Cargando guion...",
      loadingVocab: "Cargando palabras HSK...",
      loadingEn: "Preparando subtítulos en inglés...",
      enReadyToast: "Subtítulos en inglés listos",
      noTranscriptMatch: "No hay líneas que coincidan con esa búsqueda.",
      subsPreparing: (st) => `Preparando subtítulos (${st})...`,
      subsWait: "Se actualiza solo apenas terminen.",
      subsPolling: (st) => `Estado actual: ${st}. Revisando cada 4 segundos...`,
      linesCount: (n) => `${n} líneas`,
      lineOf: (i, n, t) => `Línea ${i} de ${n} · ${t}`,
      viewList: "Lista",
      viewReview: "Repasar",
      quickApkg: "⬇ Mazo Anki (.apkg)",
      vocabWait: "Las tarjetas HSK aparecen apenas terminen de prepararse los subtítulos.",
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
      dlModalTitle: "Descargar archivos",
      dlSecVideo: "1. Video completo",
      dlMp4Btn: "⬇ Descargar video (.mp4)",
      dlSecSrt: "2. Subtítulos (.srt)",
      dlSrtColors: "Con colores por tono en el pinyin",
      dlSrtFull: "Completo (3 líneas)",
      dlSrtHanzi: "中文 solo",
      dlSecApkg: "3. Tarjetas para Anki (.apkg)",
      upToHsk2: "Hasta HSK 2",
      upToHsk3: "Hasta HSK 3",
      upToHsk4: "Hasta HSK 4",
      upToHsk6: "Hasta HSK 6 (todas)",
      dlApkgBtn: "⬇ Descargar mazo Anki (.apkg)",
      tvModalTitle: "📺 Tele (Stremio) y ajustes",
      tvFolderTitle: "Carpeta sincronizada en tu PC",
      tvFolderPrefix: "Todo video que guardes en",
      tvFolderSuffix: "aparece solo acá y en YouTube 中文 de Stremio.",
      tvPlaylistTitle: "Playlist de YouTube automática (opcional)",
      playlistPlaceholder: "Enlace de tu playlist pública u oculta",
      saveBtn: "Guardar",
      playlistSaved: "Playlist guardada",
      tvAddonsTitle: "Conectar con Stremio (una sola vez, con tu sesión iniciada)",
      installBtn: "Instalar",
      tvPwaTitle: "App en tu celular",
      tvPwaDesc: "En Chrome de Android tocá ⋮ → Agregar a la pantalla principal → Instalar. Después, desde YouTube, Compartir → Chino TV manda el video directo acá.",
      pastedToast: "Enlace pegado",
      pasteManualToast: "Mantené presionado y tocá Pegar",
      pasteFirstToast: "Pegá un enlace de YouTube primero",
      dlStartedToast: "¡Descarga iniciada en tu PC!",
      queuedToast: "Video agregado a la cola",
      cancellingToast: "Cancelando descarga...",
      playToInspectToast: "Reproducí el video hasta una línea con subtítulos",
      loginDesc: "Ingresá tu clave personal para acceder a tu biblioteca.",
      loginPlaceholder: "Clave personal...",
      loginRemember: "Recordar en este dispositivo",
      loginBtn: "Entrar",
      logoutBtn: "Salir",
      loggedOutToast: "Sesión cerrada",
      stateMap: { "en cola": "En cola", "descargando": "Bajando", "subtitulos": "Subtítulos", "listo": "Listo", "error": "Error" },
    },
    en: {
      docTitle: "Chino TV · Learn Mandarin by watching videos",
      brandTitle: "Back to home",
      taglineEs: "中文 · Pinyin · Español",
      taglineEn: "中文 · Pinyin · English",
      tvBtnFull: "TV / Stremio",
      dlReady: "● HD Downloader ready",
      dlReadyShort: "● HD",
      dlReadyTitle: "Local downloader is connected: YouTube links download in HD with subtitles.",
      dlAddonOnly: "● Basic mode",
      dlAddonOnlyShort: "● Basic",
      dlAddonOnlyTitle: "HD Downloader is off. Turn it on from Chino TV on your PC.",
      offline: "Offline",
      heroTitle: "Your Chinese video library",
      heroDesc: "Paste a YouTube link to download it with triple subtitles, or watch your videos right here and on Stremio.",
      tone1: "1st", tone2: "2nd", tone3: "3rd", tone4: "4th", tone5: "neutral",
      urlPlaceholder: "Paste a YouTube link here...",
      paste: "Paste",
      q1080: "1080p HD (Recommended)",
      q720: "720p (lighter)",
      qMax: "Best available (up to 4K)",
      addVideo: "+ Add video",
      openLocalBtn: "📁 Device video",
      filterOffline: "📱 Offline",
      offlinePill: "📱 Offline mode",
      offlineBannerText: "Offline mode: watch your saved videos or open files directly from this device.",
      savedOfflineBadge: "📱 Offline",
      localDeviceBadge: "📱 On device",
      saveOfflineBtn: "📥 Save for offline viewing",
      savingOfflinePct: (p) => `Saving offline (${p}%)...`,
      removeOfflineBtn: "✓ Saved offline (Remove local copy)",
      savedOfflineToast: "Video saved for offline viewing",
      removedOfflineToast: "Local copy removed",
      saveOfflineTip: "Save on this device for offline viewing",
      dlSecOffline: "Save on this device (offline)",
      localModalTitle: "📁 Study from this device",
      localModalDesc: "Generates simplified Chinese, tone-colored pinyin, HSK lookup and flashcards right on your device, even offline.",
      impTabVideo: "🎬 Video + subtitles",
      impTabText: "📝 Chinese text",
      impVideoLabel: "1. Video file (.mp4, .mov, .webm)",
      impZhLabel: "2. Chinese subtitles (.srt or .vtt)",
      impTrLabel: "3. Spanish or English translation (optional, .srt/.vtt)",
      impSaveCheck: "Save on this device for offline viewing",
      impStartBtn: "Open with triple subtitles",
      impTextTitleLabel: "Title (optional)",
      impTextTitlePh: "e.g. Travel dialogue...",
      impTextAreaLabel: "Paste Chinese lines or text (one line per sentence)",
      impTextAreaPh: "早上好，好久不见！\n我们明天去北京吧。",
      impTextBtn: "Generate pinyin & HSK cards",
      impProcessing: "Processing subtitles & HSK dictionary...",
      impNeedText: "Paste at least one line in Chinese.",
      impNoCues: "No valid subtitles found in that .srt or .vtt file.",
      textStudyLabel: "Text study",
      downloadingPc: "Downloading on your PC",
      cancel: "Cancel",
      techDetails: "Details",
      queueTitle: "Download queue",
      remove: "Remove",
      yourVideos: "Your videos",
      filterAll: "All",
      filterReady: "Ready",
      filterWorking: "Processing",
      searchPlaceholder: "Search by title or channel...",
      emptyNoVideos: "No videos yet. Paste a YouTube link above to get started.",
      emptyNoMatch: "No videos match this filter.",
      statusReady: "✓ Ready",
      statusError: "Error",
      preparing: "Preparing...",
      watchBtn: "▶ Watch",
      cardsBtn: "🃏 Cards",
      dlTooltip: "Download MP4, SRT or Anki deck",
      delTooltip: "Remove from list (never deletes files from your folder)",
      confirmDelete: "Remove this video from the list? The file on your PC won't be deleted.",
      deletedToast: "Video removed from list",
      backToLib: "← Library",
      loadingVideo: "Loading video...",
      downloadBtn: "⬇ Download",
      ankiDone: "✓ In your Anki",
      ankiPending: "⏳ Anki pending",
      ankiSend: "⚡ My Anki",
      ankiSentToast: "Queued to add to your Anki",
      videoMissing: "This video is still downloading or has no local file yet.",
      inspectWords: "🔍 Break down words",
      playPrompt: "▶ Press play to see triple subtitles",
      lookupTitle: "Word breakdown (HSK)",
      closeBtn: "Close ✕",
      analyzing: "Analyzing words...",
      noHanziLine: "This line has no Chinese characters.",
      noHskEntry: "Not in HSK list",
      lookupErr: "Could not analyze line",
      modeFull: "Full (3 lines)",
      modeNoTrans: "No translation",
      modeNoPinyin: "No pinyin",
      modeHanzi: "Chinese only",
      prevCue: "⏮ Prev",
      repeatCue: "↺ Repeat",
      nextCue: "Next ⏭",
      colorsBtn: "Colors",
      placeBelow: "Below",
      placeOverlay: "On video",
      placeBoth: "Both",
      posBottom: "⬇ Bottom",
      posTop: "⬆ Top",
      posBtnTitle: "Move overlay subtitles to top or bottom of video",
      fullscreenShort: "Fullscreen",
      fullscreenTitle: "Fullscreen with triple subtitles",
      shortcutsHint: "PC shortcuts: Space pause · R repeat line · A / D prev/next line · 1–4 switch mode",
      tabTranscript: "📝 Transcript",
      tabVocab: "🃏 HSK Cards",
      transcriptSearch: "Search transcript...",
      followVideo: "Follow",
      loadingTranscript: "Loading transcript...",
      loadingVocab: "Loading HSK words...",
      loadingEn: "Preparing English subtitles...",
      enReadyToast: "English subtitles ready",
      noTranscriptMatch: "No lines match your search.",
      subsPreparing: (st) => `Preparing subtitles (${st})...`,
      subsWait: "Updates automatically once ready.",
      subsPolling: (st) => `Current status: ${st}. Checking every 4 seconds...`,
      linesCount: (n) => `${n} lines`,
      lineOf: (i, n, t) => `Line ${i} of ${n} · ${t}`,
      viewList: "List",
      viewReview: "Study",
      quickApkg: "⬇ Anki deck (.apkg)",
      vocabWait: "HSK flashcards will appear as soon as subtitles finish.",
      vocabEmpty: "No words from this HSK level in this video.",
      resetDeck: "Reset deck",
      tapToFlip: "Tap to reveal answer",
      reviewLater: "Study again",
      iKnowIt: "✓ I know it",
      listenScene: (t) => `▶ Play scene (${t})`,
      fcProgress: (k, t, r) => `${k} / ${t} learned · ${r} left`,
      fcNoCards: "No cards",
      fcTryOther: "Try selecting another HSK level filter.",
      fcDoneBadge: "All done!",
      fcDoneDesc: "You reviewed every word in this filter.",
      dlModalTitle: "Download files",
      dlSecVideo: "1. Full video",
      dlMp4Btn: "⬇ Download video (.mp4)",
      dlSecSrt: "2. Subtitles (.srt)",
      dlSrtColors: "With tone-colored pinyin",
      dlSrtFull: "Full (3 lines)",
      dlSrtHanzi: "中文 only",
      dlSecApkg: "3. Anki flashcards (.apkg)",
      upToHsk2: "Up to HSK 2",
      upToHsk3: "Up to HSK 3",
      upToHsk4: "Up to HSK 4",
      upToHsk6: "Up to HSK 6 (all)",
      dlApkgBtn: "⬇ Download Anki deck (.apkg)",
      tvModalTitle: "📺 TV (Stremio) & settings",
      tvFolderTitle: "Synced folder on your PC",
      tvFolderPrefix: "Any video you place in",
      tvFolderSuffix: "appears automatically here and in YouTube 中文 on Stremio.",
      tvPlaylistTitle: "Auto-sync YouTube playlist (optional)",
      playlistPlaceholder: "Public or unlisted playlist link",
      saveBtn: "Save",
      playlistSaved: "Playlist saved",
      tvAddonsTitle: "Connect Stremio (one-time setup while signed in)",
      installBtn: "Install",
      tvPwaTitle: "Install on your phone",
      tvPwaDesc: "In Android Chrome tap ⋮ → Add to Home screen → Install. Then in YouTube, Share → Chino TV sends any video straight here.",
      pastedToast: "Link pasted",
      pasteManualToast: "Long-press the box and tap Paste",
      pasteFirstToast: "Paste a YouTube link first",
      dlStartedToast: "Download started on your PC!",
      queuedToast: "Video added to queue",
      cancellingToast: "Cancelling download...",
      playToInspectToast: "Play the video to a line with subtitles",
      loginDesc: "Enter your personal access key to open your library.",
      loginPlaceholder: "Personal key...",
      loginRemember: "Remember this device",
      loginBtn: "Sign in",
      logoutBtn: "Log out",
      loggedOutToast: "Signed out",
      stateMap: { "en cola": "Queued", "descargando": "Downloading", "subtitulos": "Subtitles", "listo": "Ready", "error": "Error" },
    },
  };

  const state = {
    uiLang: localStorage.getItem("chinotv_ui_lang") === "en" ? "en" : "es",
    subLang: localStorage.getItem("chinotv_sub_lang") === "en" ? "en" : "es",
    dlLang: localStorage.getItem("chinotv_sub_lang") === "en" ? "en" : "es",
    overview: null,
    serverOnline: true,
    offlineSummaries: [],
    offlineMap: new Map(),
    savingOfflineIds: new Map(),
    activeObjectUrl: null,
    activeIsOffline: false,
    auth: { active: false, authenticated: true, via: "open", is_remote: false },
    filterStatus: "all",
    search: "",
    activeVideoId: null,
    playback: null,
    enLoadingFor: null,
    activeCueIndex: -1,
    mode: localStorage.getItem("chinotv_mode") || "completo",
    toneColors: localStorage.getItem("chinotv_colors") !== "0",
    fontSize: localStorage.getItem("chinotv_size") || "md",
    subPlace: localStorage.getItem("chinotv_sub_place_v2") || "overlay",
    overlayPos: localStorage.getItem("chinotv_overlay_pos") === "top" ? "top" : "bottom",
    vocab: null,
    hskFilter: "all",
    vocabView: "list",
    fcDeck: [],
    fcIndex: 0,
    fcKnown: new Set(),
    fcFlipped: false,
    pollTimer: null,
    playerPollTimer: null,
    downloadModalVideo: null,
    wasPlayingBeforeLookup: false,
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
    toastTimer = setTimeout(() => el.classList.remove("show"), 2800);
  }

  async function apiGet(url) {
    const r = await fetch(url, { cache: "no-store" });
    const data = await r.json();
    if (r.status === 401 && data.auth_required) {
      showLoginScreen();
      throw new Error(data.error || "Requiere clave");
    }
    if (!r.ok) throw new Error(data.error || `Error ${r.status}`);
    return data;
  }

  async function apiPost(url, body) {
    const r = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body || {}),
    });
    const data = await r.json();
    if (r.status === 401 && data.auth_required) {
      showLoginScreen();
      throw new Error(data.error || "Requiere clave");
    }
    if (!r.ok) throw new Error(data.error || `Error ${r.status}`);
    return data;
  }

  function showLoginScreen() {
    state.auth.authenticated = false;
    $("loginView").style.display = "flex";
    $("appTopbar").style.display = "none";
    $("appMain").style.display = "none";
    $("loginError").style.display = "none";
    setTimeout(() => { $("loginPasswordInput").focus(); }, 50);
  }

  function showAppShell() {
    $("loginView").style.display = "none";
    $("appTopbar").style.display = "block";
    $("appMain").style.display = "block";
    $("logoutBtn").style.display = (state.auth.active && state.auth.via === "cookie") ? "inline-flex" : "none";
  }

  // ==================== IDIOMA DE INTERFAZ Y SUBTÍTULOS ====================
  function applyUiLanguage() {
    document.documentElement.lang = state.uiLang;
    document.title = t("docTitle");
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
    document.querySelectorAll("#uiLangSwitch .seg-btn, #loginLangSwitch .seg-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.uiLang === state.uiLang);
    });
    document.querySelectorAll("#subLangSwitch .seg-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.subLang === state.subLang);
    });
    document.querySelectorAll("#dlLangSwitch .seg-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.dlLang === state.dlLang);
    });
    const posBtn = $("overlayPosBtn");
    if (posBtn) posBtn.textContent = state.overlayPos === "top" ? t("posTop") : t("posBottom");

    if (state.overview) {
      renderTopbar(state.overview);
      renderDownloader(state.overview.downloader);
      renderLibrary(state.overview.videos || []);
      renderTvModal(state.overview);
    } else if (!state.serverOnline) {
      renderOfflineState();
    }
    if (state.activeVideoId && state.playback) {
      updateAnkiBtnLabel(state.playback.video);
      renderCurrentCueBox();
      renderTranscript();
      renderVocab();
    } else {
      $("stageZh").textContent = t("playPrompt");
    }
    updateDownloadLinks();
  }

  function setUiLanguage(lang) {
    state.uiLang = lang === "en" ? "en" : "es";
    state.subLang = state.uiLang;
    state.dlLang = state.uiLang;
    localStorage.setItem("chinotv_ui_lang", state.uiLang);
    localStorage.setItem("chinotv_sub_lang", state.subLang);
    applyUiLanguage();
    if (state.activeVideoId && state.subLang === "en") {
      ensureEnglishLoaded(state.activeVideoId);
    }
  }

  function setSubLanguage(lang) {
    state.subLang = lang === "en" ? "en" : "es";
    state.dlLang = state.subLang;
    localStorage.setItem("chinotv_sub_lang", state.subLang);
    applyUiLanguage();
    if (state.activeVideoId && state.subLang === "en") {
      ensureEnglishLoaded(state.activeVideoId);
    }
  }

  function cueTranslation(c) {
    if (!c) return "";
    if (state.subLang === "en") return c.en || c.es || "";
    return c.es || c.en || "";
  }

  async function ensureEnglishLoaded(vid) {
    if (!state.playback || !state.playback.ready || state.activeVideoId !== vid) return;
    if (state.playback.has_en || state.enLoadingFor === vid) return;
    state.enLoadingFor = vid;
    showToast(t("loadingEn"));
    try {
      const res = await apiGet(`/api/web/video/${encodeURIComponent(vid)}/en`);
      if (state.activeVideoId !== vid || !state.playback) return;
      const enArr = res.en || [];
      const srcArr = res.src || [];
      state.playback.cues.forEach((c, idx) => {
        c.en = enArr[idx] || "";
        c.en_src = srcArr[idx] || "";
      });
      state.playback.has_en = enArr.some(Boolean);
      renderCurrentCueBox();
      renderTranscript();
      loadVocabData(vid);
      showToast(t("enReadyToast"));
    } catch (err) {
      showToast(err.message);
    } finally {
      if (state.enLoadingFor === vid) state.enLoadingFor = null;
    }
  }

  // ==================== BOVEDA OFFLINE + OVERVIEW UNIFICADO ====================
  async function refreshOfflineSummaries() {
    if (!window.ChinoOffline) return;
    try {
      const list = await window.ChinoOffline.dbListSummaries();
      state.offlineSummaries = list;
      state.offlineMap = new Map(list.map((x) => [x.id, x]));
    } catch {
      state.offlineSummaries = [];
      state.offlineMap = new Map();
    }
  }

  function mergeUnifiedVideos(serverVideos) {
    const out = [];
    const seen = new Set();
    for (const v of serverVideos || []) {
      seen.add(v.id);
      const off = state.offlineMap.get(v.id);
      out.push({
        ...v,
        saved_offline: Boolean(off),
        local_only: false,
      });
    }
    for (const off of state.offlineSummaries || []) {
      if (seen.has(off.id)) continue;
      out.push({
        id: off.id,
        titulo: off.titulo,
        canal: off.canal || (off.source === "local" ? t("localDeviceBadge") : ""),
        duracion: off.duracion || 0,
        tamano: off.tamano || 0,
        estado: "listo",
        estado_texto: "Listo",
        has_video: off.has_video,
        has_subs: off.has_subs,
        thumb_url: off.thumb_data_url || "/youtube/icono-192.png",
        origen_chino: off.source === "local" ? t("localDeviceBadge") : t("savedOfflineBadge"),
        saved_offline: true,
        local_only: true,
        source: off.source,
      });
    }
    return out;
  }

  function renderOfflineState() {
    const pill = $("dlStatusPill");
    pill.textContent = t("offlinePill");
    pill.className = "pill pill-blue";
    pill.title = t("offlineBannerText");
    const banner = $("offlineBanner");
    if (banner) {
      banner.textContent = t("offlineBannerText");
      banner.style.display = "block";
    }
    $("dlActiveCard").style.display = "none";
    $("dlQueueCard").style.display = "none";
    $("dlHistoryStrip").style.display = "none";
    renderLibrary([]);
  }

  async function loadOverview() {
    await refreshOfflineSummaries();
    try {
      const data = await apiGet("/api/web/overview");
      state.serverOnline = true;
      state.overview = data;
      const banner = $("offlineBanner");
      if (banner) banner.style.display = "none";
      renderTopbar(data);
      renderDownloader(data.downloader);
      renderLibrary(data.videos || []);
      renderTvModal(data);
    } catch (err) {
      if (err && String(err.message || "").includes("Requiere clave")) return;
      state.serverOnline = false;
      renderOfflineState();
    }
  }

  function renderTopbar(data) {
    const pill = $("dlStatusPill");
    const narrow = window.innerWidth <= 600;
    if (data.downloader && data.downloader.available) {
      pill.textContent = narrow ? t("dlReadyShort") : t("dlReady");
      pill.className = "pill pill-green";
      pill.title = t("dlReadyTitle");
    } else {
      pill.textContent = narrow ? t("dlAddonOnlyShort") : t("dlAddonOnly");
      pill.className = "pill pill-amber";
      pill.title = t("dlAddonOnlyTitle");
    }
  }

  function renderDownloader(dl) {
    const activeCard = $("dlActiveCard");
    const queueCard = $("dlQueueCard");
    const historyStrip = $("dlHistoryStrip");

    if (!dl || !dl.available) {
      activeCard.style.display = "none";
      queueCard.style.display = "none";
      historyStrip.style.display = "none";
      return;
    }

    if (dl.current) {
      activeCard.style.display = "block";
      $("dlActiveStatus").textContent = dl.current.status_text || t("preparing");
      $("dlActiveMeta").textContent = (dl.current.title || dl.current.url) + " → " + (dl.current.output_dir || "");
      const pct = Math.max(4, Math.min(100, Number(dl.current.progress || 0)));
      $("dlProgressFill").style.width = `${pct}%`;
      const logBox = $("dlLogBox");
      logBox.textContent = (dl.current.logs || []).join("\n");
      logBox.scrollTop = logBox.scrollHeight;
    } else {
      activeCard.style.display = "none";
    }

    if (dl.queue && dl.queue.length > 0) {
      queueCard.style.display = "block";
      $("dlQueueList").innerHTML = dl.queue.map((q) => `
        <div class="queue-row">
          <div class="grow" style="min-width:0; word-break:break-all;">${escapeHtml(q.url)}</div>
          <button type="button" class="btn btn-ghost btn-xs" data-remove-queue="${escapeHtml(q.id)}">${escapeHtml(t("remove"))}</button>
        </div>
      `).join("");
    } else {
      queueCard.style.display = "none";
    }

    const recent = (dl.history || []).slice(0, 3);
    if (recent.length > 0) {
      historyStrip.style.display = "flex";
      historyStrip.innerHTML = recent.map((h) => {
        const cls = h.status === "done"
          ? (h.video_quality && h.video_quality.low_res ? "pill-amber" : "pill-green")
          : (h.status === "error" ? "pill-red" : "pill-muted");
        const label = h.status_text || h.status;
        return `<div class="history-pill"><strong class="pill ${cls}">${escapeHtml(label)}</strong><span title="${escapeHtml(h.title || h.url)}">${escapeHtml(h.title || h.url)}</span></div>`;
      }).join("");
    } else {
      historyStrip.style.display = "none";
    }
  }

  function localizedState(estado, fallback) {
    const map = I18N[state.uiLang].stateMap || {};
    return map[estado] || fallback || estado;
  }

  function renderLibrary(serverVideos) {
    const videos = mergeUnifiedVideos(serverVideos);
    $("videoCount").textContent = String(videos.length);
    const q = state.search.trim().toLowerCase();
    const filtered = videos.filter((v) => {
      if (state.filterStatus === "ready" && v.estado !== "listo") return false;
      if (state.filterStatus === "offline" && !v.saved_offline) return false;
      if (state.filterStatus === "working" && v.estado === "listo") return false;
      if (q) {
        const hay = `${v.titulo} ${v.canal} ${v.origen_chino}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });

    const grid = $("videoGrid");
    if (filtered.length === 0) {
      grid.innerHTML = `<div class="empty-box">${escapeHtml(videos.length === 0 ? t("emptyNoVideos") : t("emptyNoMatch"))}</div>`;
      return;
    }

    grid.innerHTML = filtered.map((v) => {
      const statusPill = v.estado === "listo"
        ? `<span class="pill pill-green thumb-status">${escapeHtml(t("statusReady"))}</span>`
        : (v.estado === "error"
          ? `<span class="pill pill-red thumb-status">${escapeHtml(t("statusError"))}</span>`
          : `<span class="pill pill-blue thumb-status">${escapeHtml(localizedState(v.estado, v.estado_texto))}</span>`);
      const offlineBadge = v.saved_offline
        ? `<span class="pill pill-blue thumb-offline-pill">${escapeHtml(t("savedOfflineBadge"))}</span>`
        : "";
      const dur = fmtDur(v.duracion);
      const size = fmtSize(v.tamano);
      const metaParts = [v.canal, size, v.origen_chino].filter(Boolean);
      const canWatch = v.has_video || v.has_subs;
      const savingPct = state.savingOfflineIds.get(v.id);
      const offlineBtnHtml = (!v.local_only && state.serverOnline && v.estado === "listo" && canWatch)
        ? (savingPct !== undefined
          ? `<button type="button" class="btn btn-subtle btn-sm" disabled>${savingPct}%</button>`
          : (v.saved_offline
            ? `<button type="button" class="btn btn-subtle btn-sm active-toggle" data-toggle-offline="${escapeHtml(v.id)}" title="${escapeHtml(t("removeOfflineBtn"))}">📱</button>`
            : `<button type="button" class="btn btn-subtle btn-sm" data-toggle-offline="${escapeHtml(v.id)}" title="${escapeHtml(t("saveOfflineTip"))}">📥</button>`))
        : "";
      return `
        <article class="video-card">
          <div class="thumb-wrap" data-open-video="${escapeHtml(v.id)}">
            <img src="${escapeHtml(v.thumb_url)}" alt="" loading="lazy">
            ${statusPill}
            ${offlineBadge}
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
              <button type="button" class="btn btn-subtle btn-sm" data-dl-video="${escapeHtml(v.id)}" ${canWatch ? "" : "disabled"} title="${escapeHtml(t("dlTooltip"))}">⬇</button>
              <button type="button" class="btn btn-ghost btn-sm" data-delete-video="${escapeHtml(v.id)}" data-local-only="${v.local_only ? "1" : "0"}" title="${escapeHtml(t("delTooltip"))}">🗑</button>
            </div>
          </div>
        </article>
      `;
    }).join("");
  }

  function renderTvModal(data) {
    $("localFolderCode").textContent = data.local_folder || "";
    const plInput = $("playlistInput");
    if (document.activeElement !== plInput) {
      plInput.value = data.playlist || "";
    }
    const list = $("stremioAddonsList");
    list.innerHTML = (data.stremio_addons || []).map((a) => `
      <div class="addon-item">
        <div>
          <strong>${escapeHtml(a.name)}</strong>
          <span>${escapeHtml(a.description)}</span>
        </div>
        <a class="btn btn-primary btn-xs" href="${escapeHtml(a.install_url)}" target="_blank" rel="noopener">${escapeHtml(t("installBtn"))}</a>
      </div>
    `).join("");
  }

  // ==================== REPRODUCTOR Y SUBTÍTULOS TRIPLES ====================
  function updateAnkiBtnLabel(v) {
    const ankiBtn = $("sendAnkiBtn");
    if (v && v.anki_estado === "hecho") ankiBtn.textContent = t("ankiDone");
    else if (v && v.anki_estado === "pendiente") ankiBtn.textContent = t("ankiPending");
    else ankiBtn.textContent = t("ankiSend");
  }

  async function openVideo(vid, initialTab = "transcript") {
    state.activeVideoId = vid;
    state.playback = null;
    state.enLoadingFor = null;
    state.activeCueIndex = -1;
    state.vocab = null;
    state.fcKnown = new Set();
    $("libraryView").style.display = "none";
    $("playerView").style.display = "block";
    $("lookupPanel").style.display = "none";
    $("playerTitle").textContent = t("loadingVideo");
    $("playerSubtitleMeta").textContent = "";
    $("transcriptList").innerHTML = `<div class="muted small" style="padding:14px;">${escapeHtml(t("loadingTranscript"))}</div>`;
    $("vocabListPane").innerHTML = `<div class="muted small" style="padding:14px;">${escapeHtml(t("loadingVocab"))}</div>`;
    $("vocabTabCount").textContent = "";

    setSideTab(initialTab);
    window.scrollTo({ top: 0, behavior: "instant" });
    history.replaceState(null, "", `#video/${vid}`);

    await loadVideoData(vid);
    loadVocabData(vid);
  }

  function closeVideo() {
    const videoEl = $("videoEl");
    videoEl.pause();
    videoEl.removeAttribute("src");
    videoEl.load();
    if (state.activeObjectUrl) {
      URL.revokeObjectURL(state.activeObjectUrl);
      state.activeObjectUrl = null;
    }
    state.activeIsOffline = false;
    clearTimeout(state.playerPollTimer);
    state.activeVideoId = null;
    state.playback = null;
    $("playerView").style.display = "none";
    $("libraryView").style.display = "block";
    history.replaceState(null, "", window.location.pathname);
    loadOverview();
  }

  function applyPlaybackRecord(data) {
    state.playback = data;
    const v = data.video;
    $("playerTitle").textContent = v.titulo;
    const meta = [v.canal, fmtDur(v.duracion), v.origen_chino, fmtSize(v.tamano)].filter(Boolean);
    $("playerSubtitleMeta").textContent = meta.join(" · ");
    updateAnkiBtnLabel(v);
    $("sendAnkiBtn").style.display = (state.serverOnline && !state.activeIsOffline && !String(v.id || "").startsWith("loc_")) ? "inline-flex" : "none";

    const videoEl = $("videoEl");
    const missing = $("videoMissingState");
    const shell = $("videoShell");
    if (v.text_only) {
      shell.style.display = "none";
      $("subPlaceSwitch").style.display = "none";
      $("overlayPosBtn").style.display = "none";
      $("fullscreenBtn").style.display = "none";
      $("subStage").classList.remove("compact");
      $("stageLines").style.display = "flex";
    } else {
      shell.style.display = "block";
      $("subPlaceSwitch").style.display = "inline-flex";
      $("fullscreenBtn").style.display = "inline-flex";
      if (v.has_video && v.video_url) {
        missing.style.display = "none";
        if (videoEl.getAttribute("src") !== v.video_url) {
          videoEl.src = v.video_url;
        }
      } else {
        missing.style.display = "grid";
      }
    }

    if (data.ready && data.cues.length > 0) {
      if (v.text_only) state.activeCueIndex = 0;
      renderTranscript();
      updateActiveCue(true);
    } else {
      const stLabel = localizedState(v.estado, v.estado_texto);
      $("stageZh").textContent = t("subsPreparing", stLabel);
      $("stagePy").textContent = "";
      $("stageEs").textContent = t("subsWait");
      $("transcriptList").innerHTML = `<div class="muted small" style="padding:14px;">${escapeHtml(t("subsPolling", stLabel))}</div>`;
      if (state.serverOnline && !state.activeIsOffline) {
        clearTimeout(state.playerPollTimer);
        state.playerPollTimer = setTimeout(() => {
          if (state.activeVideoId === v.id) {
            loadVideoData(v.id);
            loadVocabData(v.id);
          }
        }, 4000);
      }
    }
  }

  async function openOfflineRecord(rec, initialTab = "transcript") {
    if (state.activeObjectUrl) {
      URL.revokeObjectURL(state.activeObjectUrl);
      state.activeObjectUrl = null;
    }
    state.activeVideoId = rec.id;
    state.activeIsOffline = true;
    state.playback = null;
    state.enLoadingFor = null;
    state.activeCueIndex = rec.video_blob ? -1 : 0;
    state.vocab = rec.vocab || null;
    state.fcKnown = new Set();

    $("libraryView").style.display = "none";
    $("playerView").style.display = "block";
    $("lookupPanel").style.display = "none";
    setSideTab(initialTab);
    window.scrollTo({ top: 0, behavior: "instant" });

    let blobUrl = "";
    if (rec.video_blob) {
      blobUrl = URL.createObjectURL(rec.video_blob);
      state.activeObjectUrl = blobUrl;
    }
    const data = {
      ready: Boolean(rec.cues && rec.cues.length),
      has_en: Boolean(rec.has_en),
      cues: rec.cues || [],
      video: {
        id: rec.id,
        titulo: rec.titulo,
        canal: rec.canal || "",
        duracion: rec.duracion || 0,
        tamano: rec.tamano || (rec.video_blob ? rec.video_blob.size : 0),
        estado: "listo",
        has_video: Boolean(blobUrl),
        has_subs: Boolean(rec.cues && rec.cues.length),
        video_url: blobUrl,
        origen_chino: rec.video_blob ? t("savedOfflineBadge") : t("textStudyLabel"),
        text_only: !rec.video_blob,
      },
    };
    applyPlaybackRecord(data);
    if (state.vocab) {
      $("vocabTabCount").textContent = state.vocab.ready ? `(${state.vocab.palabras.length})` : "";
      rebuildFlashcardDeck();
      renderVocab();
    } else if (window.ChinoOffline && data.cues.length) {
      const dict = await window.ChinoOffline.loadDict("/app/mandarin-dict.json").catch(() => null);
      const palabras = window.ChinoOffline.extractVocabFromCues(data.cues, { hskMax: 6, dict });
      state.vocab = { video_id: rec.id, ready: true, total: palabras.length, palabras };
      $("vocabTabCount").textContent = `(${palabras.length})`;
      rebuildFlashcardDeck();
      renderVocab();
    }
  }

  async function loadVideoData(vid) {
    // Si es un video local o estamos sin conexion, leer directo desde IndexedDB
    const isLocalId = String(vid || "").startsWith("loc_");
    if (isLocalId || !state.serverOnline) {
      if (window.ChinoOffline) {
        const rec = await window.ChinoOffline.dbGetVideo(vid).catch(() => null);
        if (rec) {
          await openOfflineRecord(rec);
          return;
        }
      }
      showToast(t("videoMissing"));
      return;
    }
    try {
      state.activeIsOffline = false;
      const langParam = state.subLang === "en" ? "?lang=en" : "";
      const data = await apiGet(`/api/web/video/${encodeURIComponent(vid)}${langParam}`);
      if (state.activeVideoId !== vid) return;
      applyPlaybackRecord(data);
    } catch (err) {
      // Respaldo automatico a la copia sin conexion si el servidor se apago
      if (window.ChinoOffline) {
        const rec = await window.ChinoOffline.dbGetVideo(vid).catch(() => null);
        if (rec) {
          state.serverOnline = false;
          await openOfflineRecord(rec);
          return;
        }
      }
      showToast(err.message);
    }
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

  function showPyForMode() {
    return state.mode === "completo" || state.mode === "pinyin";
  }

  function showTransForMode() {
    return state.mode === "completo" || state.mode === "espanol";
  }

  function findCueIndex(ms) {
    const cues = state.playback && state.playback.cues;
    if (!cues || !cues.length) return -1;
    let lo = 0, hi = cues.length - 1, ans = -1;
    while (lo <= hi) {
      const mid = (lo + hi) >> 1;
      if (cues[mid].a <= ms) {
        ans = mid;
        lo = mid + 1;
      } else {
        hi = mid - 1;
      }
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
    // IMPORTANTE: nunca usar scrollIntoView() porque scrollea toda la ventana y tapa el video en celular.
    const list = $("transcriptList");
    if (!list || !curEl) return;
    const listRect = list.getBoundingClientRect();
    const itemRect = curEl.getBoundingClientRect();
    const delta = (itemRect.top - listRect.top) - (list.clientHeight / 2) + (itemRect.height / 2);
    list.scrollTop = Math.max(0, list.scrollTop + delta);
  }

  function updateActiveCue(force = false) {
    if (!state.playback || !state.playback.ready) return;
    const ms = ($("videoEl").currentTime || 0) * 1000;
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

  function jumpToMs(ms, autoPlay = true) {
    const videoEl = $("videoEl");
    if (!videoEl.src) {
      const cues = state.playback && state.playback.cues;
      if (cues && cues.length) {
        const idx = cues.findIndex((c) => c.a === ms);
        if (idx >= 0) {
          state.activeCueIndex = idx;
          renderCurrentCueBox();
          document.querySelectorAll(".cue-item.active").forEach((el) => el.classList.remove("active"));
          const curEl = document.querySelector(`.cue-item[data-cue="${idx}"]`);
          if (curEl) curEl.classList.add("active");
        }
      }
      return;
    }
    videoEl.currentTime = Math.max(0, ms / 1000);
    if (autoPlay) {
      videoEl.play().catch(() => {});
    }
    updateActiveCue(true);
  }

  function stepCue(delta) {
    const cues = state.playback && state.playback.cues;
    if (!cues || !cues.length) return;
    let target = state.activeCueIndex;
    if (target < 0) {
      const ms = ($("videoEl").currentTime || 0) * 1000;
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
    if (!cues || !cues.length) return;

    const q = ($("transcriptSearch").value || "").trim().toLowerCase();
    const showPy = showPyForMode();
    const showTr = showTransForMode();

    const matched = q
      ? cues.filter((c) => `${c.zh} ${c.py} ${c.es} ${c.en}`.toLowerCase().includes(q))
      : cues;

    if (matched.length === 0) {
      list.innerHTML = `<div class="muted small" style="padding:14px;">${escapeHtml(t("noTranscriptMatch"))}</div>`;
      return;
    }

    list.innerHTML = matched.map((c) => {
      const tr = cueTranslation(c);
      return `
        <div class="cue-item ${c.i === state.activeCueIndex ? "active" : ""}" data-cue="${c.i}" data-seek="${c.a}">
          <div class="cue-item-head">
            <span>${fmtDur(c.a / 1000)}</span>
            <button type="button" class="btn-link tiny" data-lookup-cue="${c.i}" title="${escapeHtml(t("inspectWords"))}">🔍</button>
          </div>
          <div class="cue-item-zh">${escapeHtml(c.zh)}</div>
          ${showPy && c.py ? `<div class="cue-item-py">${c.pyc_html || escapeHtml(c.py)}</div>` : ""}
          ${showTr && tr ? `<div class="cue-item-es">${escapeHtml(tr)}</div>` : ""}
        </div>
      `;
    }).join("");
  }

  // ==================== DESGLOSE DE PALABRAS (DICCIONARIO) ====================
  function wordMeaningsOrder(item) {
    if (state.subLang === "en") {
      return [item.significado_en || item.significado_es || "", item.significado_en ? (item.significado_es || "") : ""];
    }
    return [item.significado_es || item.significado_en || "", item.significado_es ? (item.significado_en || "") : ""];
  }

  async function inspectText(text) {
    const clean = (text || "").trim();
    if (!clean || clean === "···") return;
    const videoEl = $("videoEl");
    state.wasPlayingBeforeLookup = !videoEl.paused;
    if (!videoEl.paused) videoEl.pause();

    const panel = $("lookupPanel");
    const body = $("lookupBody");
    panel.style.display = "block";
    body.innerHTML = `<span class="muted small">${escapeHtml(t("analyzing"))}</span>`;

    try {
      let data = null;
      if (state.serverOnline && !state.activeIsOffline) {
        try {
          data = await apiGet(`/api/web/lookup?text=${encodeURIComponent(clean)}`);
        } catch {}
      }
      if (!data && window.ChinoOffline) {
        const dict = await window.ChinoOffline.loadDict("/app/mandarin-dict.json");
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
      body.innerHTML = `<span class="muted small">${escapeHtml(t("lookupErr"))}: ${escapeHtml(err.message)}</span>`;
    }
  }

  function closeLookup() {
    $("lookupPanel").style.display = "none";
    if (state.wasPlayingBeforeLookup) {
      $("videoEl").play().catch(() => {});
      state.wasPlayingBeforeLookup = false;
    }
  }

  // ==================== VOCABULARIO HSK Y REPASO ====================
  async function loadVocabData(vid) {
    if (String(vid || "").startsWith("loc_") || !state.serverOnline || state.activeIsOffline) {
      return;
    }
    try {
      const langParam = state.subLang === "en" ? "&lang=en" : "";
      const data = await apiGet(`/api/web/video/${encodeURIComponent(vid)}/vocab?hsk_max=9${langParam}`);
      if (state.activeVideoId !== vid) return;
      state.vocab = data;
      $("vocabTabCount").textContent = data.ready ? `(${data.palabras.length})` : "";
      rebuildFlashcardDeck();
      renderVocab();
    } catch (err) {
      $("vocabListPane").innerHTML = `<div class="muted small" style="padding:14px;">${escapeHtml(err.message)}</div>`;
    }
  }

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
      listPane.innerHTML = `<div class="muted small" style="padding:14px;">${escapeHtml(t("vocabWait"))}</div>`;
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

  function currentFlashcard() {
    const remaining = state.fcDeck.filter((w) => !state.fcKnown.has(w.hanzi));
    return remaining.length ? remaining[state.fcIndex % remaining.length] : null;
  }

  function setSideTab(tab) {
    document.querySelectorAll(".side-tab").forEach((b) => b.classList.toggle("active", b.dataset.tab === tab));
    $("transcriptTab").style.display = tab === "transcript" ? "flex" : "none";
    $("vocabTab").style.display = tab === "vocab" ? "flex" : "none";
  }

  // ==================== MODALES ====================
  function updateOfflineModalBtn(v) {
    const sec = $("dlOfflineSection");
    const btn = $("dlOfflineSaveBtn");
    const prog = $("dlOfflineProgress");
    if (!sec || !btn) return;
    const isLocal = !v || String(v.id || "").startsWith("loc_") || !state.serverOnline;
    sec.style.display = isLocal ? "none" : "block";
    if (isLocal) return;
    const savingPct = state.savingOfflineIds.get(v.id);
    if (savingPct !== undefined) {
      btn.disabled = true;
      btn.textContent = t("savingOfflinePct", savingPct);
      prog.style.display = "block";
      $("dlOfflineFill").style.width = `${savingPct}%`;
    } else if (state.offlineMap.has(v.id)) {
      btn.disabled = false;
      btn.classList.add("active-toggle");
      btn.textContent = t("removeOfflineBtn");
      prog.style.display = "none";
    } else {
      btn.disabled = false;
      btn.classList.remove("active-toggle");
      btn.textContent = t("saveOfflineBtn");
      prog.style.display = "none";
    }
  }

  async function toggleSaveOffline(vid) {
    if (!window.ChinoOffline || !vid) return;
    if (state.savingOfflineIds.has(vid)) return;
    if (state.offlineMap.has(vid)) {
      await window.ChinoOffline.dbDeleteVideo(vid);
      await refreshOfflineSummaries();
      showToast(t("removedOfflineToast"));
      if (state.overview) renderLibrary(state.overview.videos || []);
      if (state.downloadModalVideo && state.downloadModalVideo.id === vid) {
        updateOfflineModalBtn(state.downloadModalVideo);
      }
      return;
    }
    state.savingOfflineIds.set(vid, 2);
    if (state.overview) renderLibrary(state.overview.videos || []);
    if (state.downloadModalVideo && state.downloadModalVideo.id === vid) {
      updateOfflineModalBtn(state.downloadModalVideo);
    }
    try {
      await window.ChinoOffline.savePcVideoOffline(vid, {
        onProgress: (pct) => {
          state.savingOfflineIds.set(vid, pct);
          if (state.overview && !state.activeVideoId) renderLibrary(state.overview.videos || []);
          if (state.downloadModalVideo && state.downloadModalVideo.id === vid) {
            updateOfflineModalBtn(state.downloadModalVideo);
          }
        },
      });
      await refreshOfflineSummaries();
      showToast(t("savedOfflineToast"));
    } catch (err) {
      showToast(err.message || "Error al guardar sin conexión");
    } finally {
      state.savingOfflineIds.delete(vid);
      if (state.overview) renderLibrary(state.overview.videos || []);
      if (state.downloadModalVideo && state.downloadModalVideo.id === vid) {
        updateOfflineModalBtn(state.downloadModalVideo);
      }
    }
  }

  function openDownloadModal(vid) {
    const videos = mergeUnifiedVideos((state.overview && state.overview.videos) || []);
    const v = (state.playback && state.playback.video && state.playback.video.id === vid)
      ? state.playback.video
      : videos.find((x) => x.id === vid);
    if (!v) return;
    state.downloadModalVideo = v;
    state.dlLang = state.subLang;
    $("dlModalVideoTitle").textContent = v.titulo;
    const isLocalOrOff = String(vid || "").startsWith("loc_") || !state.serverOnline || state.activeIsOffline;
    const mp4 = $("dlMp4Link");
    mp4.href = isLocalOrOff ? "#" : `/api/web/video/${encodeURIComponent(vid)}/download/mp4`;
    mp4.style.display = (!isLocalOrOff && v.has_video) ? "inline-flex" : "none";
    document.querySelectorAll("#dlLangSwitch .seg-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.dlLang === state.dlLang);
    });
    const posBtn = $("overlayPosBtn");
    if (posBtn) posBtn.textContent = state.overlayPos === "top" ? t("posTop") : t("posBottom");
    updateOfflineModalBtn(v);
    updateDownloadLinks();
    $("downloadModal").style.display = "flex";
  }

  function updateDownloadLinks() {
    const transLabel = $("dlSrtTransLabel");
    if (transLabel) {
      transLabel.textContent = state.dlLang === "en" ? "中文 + English" : "中文 + Español";
    }
    const v = state.downloadModalVideo;
    if (!v) return;
    const isLocalOrOff = String(v.id || "").startsWith("loc_") || !state.serverOnline || state.activeIsOffline;
    const vid = encodeURIComponent(v.id);
    const col = $("srtColorsCheck").checked ? "1" : "0";
    document.querySelectorAll("[data-srt-mode]").forEach((a) => {
      a.href = isLocalOrOff ? "#" : `/api/web/video/${vid}/download/srt?mode=${a.dataset.srtMode}&lang=${state.dlLang}&colores=${col}`;
      a.dataset.localSrt = isLocalOrOff ? "1" : "0";
      a.style.pointerEvents = v.has_subs ? "auto" : "none";
      a.style.opacity = v.has_subs ? "1" : "0.45";
    });
    const lv = $("apkgLevelSelect").value;
    const apkg = $("dlApkgLink");
    apkg.href = isLocalOrOff ? "#" : `/api/web/video/${vid}/download/apkg?hsk_max=${lv}&lang=${state.dlLang}`;
    apkg.style.display = isLocalOrOff ? "none" : "inline-flex";
    apkg.style.pointerEvents = v.has_subs ? "auto" : "none";
    apkg.style.opacity = v.has_subs ? "1" : "0.45";
  }

  // ==================== EVENTOS ====================
  function bindEvents() {
    $("brandBtn").addEventListener("click", () => {
      if (state.activeVideoId) closeVideo();
    });
    $("backToLibBtn").addEventListener("click", closeVideo);

    $("uiLangSwitch").addEventListener("click", (e) => {
      const btn = e.target.closest("[data-ui-lang]");
      if (btn) setUiLanguage(btn.dataset.uiLang);
    });
    $("loginLangSwitch").addEventListener("click", (e) => {
      const btn = e.target.closest("[data-ui-lang]");
      if (btn) setUiLanguage(btn.dataset.uiLang);
    });
    $("togglePwdVisBtn").addEventListener("click", () => {
      const inp = $("loginPasswordInput");
      inp.type = inp.type === "password" ? "text" : "password";
    });
    $("loginForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const errEl = $("loginError");
      errEl.style.display = "none";
      const btn = $("loginSubmitBtn");
      btn.disabled = true;
      try {
        const res = await fetch("/api/web/auth/login", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            password: $("loginPasswordInput").value,
            remember: $("loginRememberCheck").checked,
          }),
        });
        const data = await res.json();
        if (!res.ok) {
          errEl.textContent = data.error || "Clave incorrecta";
          errEl.style.display = "block";
          return;
        }
        $("loginPasswordInput").value = "";
        state.auth = { active: true, authenticated: true, via: data.via || "cookie", is_remote: state.auth.is_remote };
        showAppShell();
        await loadOverview();
        const mHash = window.location.hash.match(/^#video\/([A-Za-z0-9_-]{11})$/);
        if (mHash) openVideo(mHash[1]);
      } catch (err) {
        errEl.textContent = err.message || "Error de conexión";
        errEl.style.display = "block";
      } finally {
        btn.disabled = false;
      }
    });
    $("logoutBtn").addEventListener("click", async () => {
      try {
        await fetch("/api/web/auth/logout", { method: "POST" });
      } catch {}
      if (state.activeVideoId) closeVideo();
      showToast(t("loggedOutToast"));
      showLoginScreen();
    });

    $("subLangSwitch").addEventListener("click", (e) => {
      const btn = e.target.closest("[data-sub-lang]");
      if (btn) setSubLanguage(btn.dataset.subLang);
    });

    $("dlLangSwitch").addEventListener("click", (e) => {
      const btn = e.target.closest("[data-dl-lang]");
      if (!btn) return;
      state.dlLang = btn.dataset.dlLang;
      document.querySelectorAll("#dlLangSwitch .seg-btn").forEach((b) => {
        b.classList.toggle("active", b.dataset.dlLang === state.dlLang);
      });
      updateDownloadLinks();
    });

    window.addEventListener("resize", () => {
      if (state.overview) renderTopbar(state.overview);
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

    $("addForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const url = $("urlInput").value.trim();
      if (!url) {
        showToast(t("pasteFirstToast"));
        $("urlInput").focus();
        return;
      }
      const btn = $("addSubmitBtn");
      btn.disabled = true;
      try {
        const res = await apiPost("/api/web/add", {
          url,
          quality: $("qualitySelect").value,
        });
        $("urlInput").value = "";
        const hint = $("addHint");
        if (res.via === "descargador") {
          hint.style.display = "none";
          showToast(t("dlStartedToast"));
        } else {
          hint.textContent = res.tip || t("queuedToast");
          hint.style.display = "block";
          showToast(t("queuedToast"));
        }
        await loadOverview();
      } catch (err) {
        showToast(err.message);
      } finally {
        btn.disabled = false;
      }
    });

    $("dlCancelBtn").addEventListener("click", async () => {
      try {
        await apiPost("/api/web/downloader/cancel", {});
        showToast(t("cancellingToast"));
        loadOverview();
      } catch (err) {
        showToast(err.message);
      }
    });

    $("dlQueueList").addEventListener("click", async (e) => {
      const btn = e.target.closest("[data-remove-queue]");
      if (!btn) return;
      await apiPost("/api/web/downloader/queue/remove", { id: btn.dataset.removeQueue });
      loadOverview();
    });

    $("statusFilters").addEventListener("click", (e) => {
      const chip = e.target.closest(".chip");
      if (!chip) return;
      state.filterStatus = chip.dataset.filter;
      document.querySelectorAll("#statusFilters .chip").forEach((c) => c.classList.toggle("active", c === chip));
      if (state.overview) renderLibrary(state.overview.videos || []);
    });

    $("searchInput").addEventListener("input", (e) => {
      state.search = e.target.value;
      if (state.overview) renderLibrary(state.overview.videos || []);
    });

    $("videoGrid").addEventListener("click", async (e) => {
      const openBtn = e.target.closest("[data-open-video]");
      if (openBtn) {
        openVideo(openBtn.dataset.openVideo, "transcript");
        return;
      }
      const vocabBtn = e.target.closest("[data-open-vocab]");
      if (vocabBtn) {
        openVideo(vocabBtn.dataset.openVocab, "vocab");
        return;
      }
      const offBtn = e.target.closest("[data-toggle-offline]");
      if (offBtn) {
        toggleSaveOffline(offBtn.dataset.toggleOffline);
        return;
      }
      const dlBtn = e.target.closest("[data-dl-video]");
      if (dlBtn) {
        openDownloadModal(dlBtn.dataset.dlVideo);
        return;
      }
      const delBtn = e.target.closest("[data-delete-video]");
      if (delBtn) {
        const vid = delBtn.dataset.deleteVideo;
        const isLocalOnly = delBtn.dataset.localOnly === "1";
        if (!confirm(t("confirmDelete"))) return;
        try {
          if (isLocalOnly || !state.serverOnline) {
            if (window.ChinoOffline) await window.ChinoOffline.dbDeleteVideo(vid);
            showToast(t("removedOfflineToast"));
          } else {
            await apiPost("/api/web/videos/delete", { id: vid });
            if (window.ChinoOffline && state.offlineMap.has(vid)) {
              await window.ChinoOffline.dbDeleteVideo(vid).catch(() => {});
            }
            showToast(t("deletedToast"));
          }
          loadOverview();
        } catch (err) {
          showToast(err.message);
        }
      }
    });

    // Player controls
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
      videoEl.playbackRate = Number(e.target.value) || 1;
    });

    const sizes = ["sm", "md", "lg"];
    $("fontDownBtn").addEventListener("click", () => {
      const i = Math.max(0, sizes.indexOf(state.fontSize) - 1);
      state.fontSize = sizes[i];
      localStorage.setItem("chinotv_size", state.fontSize);
      applyStudyPrefs();
    });
    $("fontUpBtn").addEventListener("click", () => {
      const i = Math.min(sizes.length - 1, sizes.indexOf(state.fontSize) + 1);
      state.fontSize = sizes[i];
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
      if (document.fullscreenElement) {
        document.exitFullscreen().catch(() => {});
      } else if (shell.requestFullscreen) {
        shell.requestFullscreen().catch(() => {});
      } else if (shell.webkitRequestFullscreen) {
        shell.webkitRequestFullscreen();
      }
    });

    $("openDownloadModalBtn").addEventListener("click", () => {
      if (state.activeVideoId) openDownloadModal(state.activeVideoId);
    });

    $("sendAnkiBtn").addEventListener("click", async () => {
      if (!state.activeVideoId) return;
      try {
        const res = await apiPost(`/api/web/video/${encodeURIComponent(state.activeVideoId)}/anki`, {});
        showToast(res.mensaje || t("ankiSentToast"));
        $("sendAnkiBtn").textContent = t("ankiPending");
      } catch (err) {
        showToast(err.message);
      }
    });

    // Side tabs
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

    // Vocab & Flashcards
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
        if (window.innerWidth <= 960) window.scrollTo({ top: 0, behavior: "smooth" });
      }
    });

    $("quickApkgBtn").addEventListener("click", () => {
      if (!state.activeVideoId) return;
      const hsk = state.hskFilter === "all" || state.hskFilter === "4" ? "6" : state.hskFilter;
      window.location.href = `/api/web/video/${encodeURIComponent(state.activeVideoId)}/download/apkg?hsk_max=${hsk}&lang=${state.subLang}`;
    });

    $("flashcardBox").addEventListener("click", () => {
      if (!currentFlashcard()) return;
      state.fcFlipped = !state.fcFlipped;
      renderFlashcard();
    });

    $("fcJumpBtn").addEventListener("click", () => {
      const ms = Number($("fcJumpBtn").dataset.jumpMs || 0);
      jumpToMs(ms, true);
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

    // Modals
    $("srtColorsCheck").addEventListener("change", updateDownloadLinks);
    $("apkgLevelSelect").addEventListener("change", updateDownloadLinks);
    $("dlOfflineSaveBtn").addEventListener("click", () => {
      if (state.downloadModalVideo) toggleSaveOffline(state.downloadModalVideo.id);
    });
    document.querySelectorAll("[data-srt-mode]").forEach((a) => {
      a.addEventListener("click", async (e) => {
        if (a.dataset.localSrt !== "1" || !window.ChinoOffline || !state.downloadModalVideo) return;
        e.preventDefault();
        const rec = (state.playback && state.playback.video && state.playback.video.id === state.downloadModalVideo.id)
          ? { titulo: state.playback.video.titulo, cues: state.playback.cues }
          : await window.ChinoOffline.dbGetVideo(state.downloadModalVideo.id).catch(() => null);
        if (!rec || !rec.cues || !rec.cues.length) return;
        const srt = window.ChinoOffline.buildSrtText(rec.cues, {
          mode: a.dataset.srtMode,
          lang: state.dlLang,
          colors: $("srtColorsCheck").checked,
        });
        const blob = new Blob([srt], { type: "application/x-subrip;charset=utf-8" });
        const u = URL.createObjectURL(blob);
        const link = document.createElement("a");
        link.href = u;
        link.download = `${(rec.titulo || "subtitulos").replace(/[\\/:*?"<>|]+/g, "_")}.${a.dataset.srtMode}.${state.dlLang}.srt`;
        link.click();
        setTimeout(() => URL.revokeObjectURL(u), 2000);
      });
    });

    // Modal de importar video o texto local del dispositivo
    $("openLocalImportBtn").addEventListener("click", () => {
      $("localImportStatus").style.display = "none";
      $("localImportModal").style.display = "flex";
    });
    $("localImportTabs").addEventListener("click", (e) => {
      const btn = e.target.closest("[data-import-tab]");
      if (!btn) return;
      const tab = btn.dataset.importTab;
      document.querySelectorAll("#localImportTabs .seg-btn").forEach((b) => b.classList.toggle("active", b === btn));
      $("localVideoForm").style.display = tab === "video" ? "block" : "none";
      $("localTextForm").style.display = tab === "text" ? "block" : "none";
    });
    $("localVideoForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      if (!window.ChinoOffline) return;
      const vf = $("localVideoFile").files && $("localVideoFile").files[0];
      const zf = $("localZhFile").files && $("localZhFile").files[0];
      const tf = $("localTrFile").files && $("localTrFile").files[0];
      if (!vf || !zf) return;
      const stEl = $("localImportStatus");
      const btn = $("localVideoSubmitBtn");
      btn.disabled = true;
      stEl.textContent = t("impProcessing");
      stEl.style.display = "block";
      try {
        const zhText = await zf.text();
        const trText = tf ? await tf.text() : "";
        const rec = await window.ChinoOffline.importLocalVideo({
          videoFile: vf,
          zhSrtText: zhText,
          esSrtText: state.uiLang === "en" ? "" : trText,
          enSrtText: state.uiLang === "en" ? trText : "",
          dictUrl: "/app/mandarin-dict.json",
          persist: $("localSaveCheck").checked,
        });
        if (!rec.cues.length) {
          stEl.textContent = t("impNoCues");
          return;
        }
        $("localImportModal").style.display = "none";
        $("localVideoForm").reset();
        await refreshOfflineSummaries();
        await openOfflineRecord(rec, "transcript");
      } catch (err) {
        stEl.textContent = err.message || "Error";
      } finally {
        btn.disabled = false;
      }
    });
    $("localTextForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      if (!window.ChinoOffline) return;
      const raw = ($("localTextArea").value || "").trim();
      if (!raw) {
        showToast(t("impNeedText"));
        return;
      }
      const btn = $("localTextSubmitBtn");
      btn.disabled = true;
      try {
        const dict = await window.ChinoOffline.loadDict("/app/mandarin-dict.json");
        const cues = window.ChinoOffline.buildCuesFromPlainText(raw, dict);
        const palabras = window.ChinoOffline.extractVocabFromCues(cues, { hskMax: 6, dict });
        const title = ($("localTextTitle").value || "").trim() || t("textStudyLabel");
        const rec = {
          id: "loc_txt_" + Date.now().toString(36),
          source: "local",
          titulo: title,
          canal: t("textStudyLabel"),
          duracion: 0,
          tamano: 0,
          saved_at: Date.now(),
          thumb_data_url: "",
          video_blob: null,
          cues,
          has_en: false,
          vocab: { video_id: "loc_txt", ready: true, total: palabras.length, palabras },
        };
        $("localImportModal").style.display = "none";
        await openOfflineRecord(rec, "transcript");
      } catch (err) {
        showToast(err.message || "Error");
      } finally {
        btn.disabled = false;
      }
    });

    $("openTvModalBtn").addEventListener("click", () => { $("tvModal").style.display = "flex"; });

    document.querySelectorAll("[data-close-modal]").forEach((btn) => {
      btn.addEventListener("click", () => { $(btn.dataset.closeModal).style.display = "none"; });
    });
    document.querySelectorAll(".modal-bg").forEach((bg) => {
      bg.addEventListener("click", (e) => {
        if (e.target === bg) bg.style.display = "none";
      });
    });

    $("playlistForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      try {
        await apiPost("/api/web/playlist", { playlist: $("playlistInput").value.trim() });
        showToast(t("playlistSaved"));
        loadOverview();
      } catch (err) {
        showToast(err.message);
      }
    });

    // Keyboard shortcuts in Player view
    document.addEventListener("keydown", (e) => {
      if (!state.activeVideoId) return;
      const tag = (e.target && e.target.tagName || "").toLowerCase();
      if (tag === "input" || tag === "textarea" || tag === "select") return;

      if (e.code === "Space") {
        e.preventDefault();
        if (videoEl.paused) videoEl.play().catch(() => {});
        else videoEl.pause();
      } else if (e.key === "r" || e.key === "R") {
        $("repeatCueBtn").click();
      } else if (e.key === "a" || e.key === "A") {
        stepCue(-1);
      } else if (e.key === "d" || e.key === "D") {
        stepCue(1);
      } else if (e.key === "1") {
        state.mode = "completo"; localStorage.setItem("chinotv_mode", state.mode); applyStudyPrefs();
      } else if (e.key === "2") {
        state.mode = "pinyin"; localStorage.setItem("chinotv_mode", state.mode); applyStudyPrefs();
      } else if (e.key === "3") {
        state.mode = "espanol"; localStorage.setItem("chinotv_mode", state.mode); applyStudyPrefs();
      } else if (e.key === "4") {
        state.mode = "hanzi"; localStorage.setItem("chinotv_mode", state.mode); applyStudyPrefs();
      } else if (e.key === "Escape") {
        if ($("lookupPanel").style.display !== "none") closeLookup();
      }
    });
  }

  // ==================== INICIO ====================
  async function init() {
    bindEvents();
    applyUiLanguage();
    applyStudyPrefs();

    const params = new URLSearchParams(window.location.search);
    const okMsg = params.get("ok");
    if (okMsg) showToast(okMsg);
    const shared = params.get("url") || params.get("text");
    if (shared) {
      const m = shared.match(/https?:\/\/\S+/);
      $("urlInput").value = m ? m[0] : shared;
    }

    state.pollTimer = setInterval(() => {
      if (state.auth.authenticated && !state.activeVideoId) loadOverview();
    }, 3000);

    try {
      const st = await apiGet("/api/web/auth/status");
      state.auth = st;
      if (st.active && !st.authenticated) {
        showLoginScreen();
        return;
      }
      showAppShell();
    } catch {
      showAppShell();
    }

    await loadOverview();

    const mHash = window.location.hash.match(/^#video\/([A-Za-z0-9_-]{11})$/);
    if (mHash) {
      openVideo(mHash[1]);
    }

    if ("serviceWorker" in navigator) {
      navigator.serviceWorker.register("/app/sw.js", { scope: "/" }).catch(() => {
        navigator.serviceWorker.register("/youtube/sw.js").catch(() => {});
      });
    }
  }

  init();
})();
