(() => {
  "use strict";

  const I18N = {
    es: {
      docTitle: "Zimu Subtitler · Aprender mandarín mirando videos",
      brandTitle: "Volver al inicio",
      taglineEs: "中文 · Pinyin · Español",
      taglineEn: "中文 · Pinyin · English",
      tvBtnFull: "Tele / Stremio",
      dlReady: "● Descargador HD listo",
      dlReadyShort: "● HD",
      dlReadyTitle: "El descargador local está conectado: los enlaces de YouTube bajan en HD con tus subtítulos.",
      dlAddonOnly: "● Modo básico",
      dlAddonOnlyShort: "● Básico",
      dlAddonOnlyTitle: "El descargador HD está apagado. Prendelo desde Zimu Subtitler en tu PC.",
      offline: "Sin conexión",
      heroTitle: "Tu biblioteca de chino",
      heroDesc: "Pegá un enlace de YouTube o Bilibili para bajarlo con los 3 subtítulos, o mirá tus videos acá mismo y en Stremio.",
      tone1: "1º", tone2: "2º", tone3: "3º", tone4: "4º", tone5: "neutro",
      urlPlaceholder: "Pegá un enlace de YouTube o Bilibili acá...",
      paste: "Pegar",
      q1080: "1080p HD (Recomendado)",
      q720: "720p (más liviano)",
      qMax: "Máxima (hasta 4K)",
      addVideo: "+ Agregar video",
      filterOffline: "📱 Sin conexión",
      offlinePill: "📱 Sin conexión",
      offlineBannerText: "Modo sin conexión: podés ver los videos que guardaste en este dispositivo.",
      savedOfflineBadge: "📱 Sin conexión",
      saveOfflineBtn: "📥 Guardar para ver sin conexión",
      savingOfflinePct: (p) => `Guardando sin conexión (${p}%)...`,
      removeOfflineBtn: "✓ Guardado sin conexión (Quitar copia local)",
      savedOfflineToast: "Video guardado para ver sin conexión",
      removedOfflineToast: "Copia local eliminada",
      saveOfflineTip: "Guardar en este dispositivo para ver sin conexión",
      dlSecOffline: "Guardar en este dispositivo (sin conexión)",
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
      emptyNoVideos: "Todavía no hay videos. Pegá un enlace de YouTube o Bilibili arriba para empezar.",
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
      tvModalTitle: "📺 Conectar con Stremio (TV)",
      tvSimpleSteps: "Abrí Stremio con tu cuenta iniciada (la misma de tu tele) y tocá el botón de abajo. Instala los 4 modos de subtítulos y tu fila «Zimu Subtitler» de una sola vez:",
      tvPillRow: "🎬 Tu fila «Zimu Subtitler»",
      tvPrimaryBtn: "📺 Instalar Zimu Subtitler en Stremio",
      tvOrderNote: "En la tele, en Subtítulos, son cuatro renglones seguidos: «Chinotri» (los 3 juntos), «Chinopin» (chino y pinyin), {x} y «Chino» (solo chino). En tus videos, Chinotri se pone solo: es el renglón «English».",
      tvOrderEs: "«Chinoesp» (chino y español)",
      tvOrderEn: "«Chinoeng» (chino e inglés)",
      tvLangLabel: "Traducción en la tele y en Anki",
      tvLangSaved: "Listo. En la tele, salí del video y volvé a entrar.",
      iaLabel: "Traducir con inteligencia artificial en la PC",
      onTimeTitle: "Películas y series con el subtítulo a tiempo",
      onTimeEs: "En la tele, entrá en Subtítulos > Español y elegí «Zimu Subtitler»: tu PC escucha un poco del video y acomoda el subtítulo. Si no hay en español, lo traduce.",
      onTimeEn: "En la tele, entrá en Subtítulos > English y elegí «Zimu Subtitler»: tu PC escucha un poco del video y acomoda el subtítulo. Si no hay en inglés, lo traduce.",
      rdConnect: "Conectar RealDebrid",
      rdDisconnect: "Desconectar RealDebrid",
      rdCancel: "Cancelar",
      rdOff: "Si usás RealDebrid, conectalo para que tu PC encuentre el video.",
      rdWaiting: "Entrá con tu cuenta de RealDebrid y aceptá:",
      rdOpen: "Abrir RealDebrid (código {x})",
      rdOn: "✓ RealDebrid conectado.",
      rdExpired: "El código venció. Probá de nuevo.",
      rdCut: "RealDebrid se desconectó. Volvé a conectarlo.",
      tvAddrTemp: "Ojo: esta dirección cambia cada vez que se reinicia Zimu Subtitler en tu PC. Si la tele deja de encontrar el addon, volvé a instalarlo desde acá.",
      tvAddrLocal: "Este enlace sirve solo para Stremio en esta PC. Para la tele, usá «Conectar Stremio en la TV» en la ventana de Zimu Subtitler.",
      tvLibSettings: "Ajustes de tu biblioteca (carpeta y playlist automática)",
      tvFolderTitle: "Carpeta sincronizada en tu PC",
      tvFolderPrefix: "Todo video que guardes en",
      tvFolderSuffix: "aparece solo acá y en Zimu Subtitler de Stremio.",
      tvPlaylistTitle: "Playlist de YouTube automática (opcional)",
      playlistPlaceholder: "Enlace de tu playlist pública u oculta",
      saveBtn: "Guardar",
      playlistSaved: "Playlist guardada",
      installBtn: "Instalar",
      pastedToast: "Enlace pegado",
      pasteManualToast: "Mantené presionado y tocá Pegar",
      pasteFirstToast: "Pegá un enlace de YouTube o Bilibili primero",
      dlStartedToast: "¡Descarga iniciada en tu PC!",
      improveBtn: "⬆ Bajar en HD",
      improveTip: "Este video está en {q}p y se ve borroso. Lo baja de nuevo en hasta 1080p y conserva los subtítulos.",
      dlRobot: "YouTube pide confirmar que no sos un robot",
      dlRobotHelp: (folder) => `YouTube no dejó bajar el video. Bajalo en 1080p con el programa que uses y guardalo en la carpeta ${folder} de tu PC: reemplaza solo al que tenías y conserva los subtítulos.`,
      queuedToast: "Video agregado a la cola",
      cancellingToast: "Cancelando descarga...",
      playToInspectToast: "Reproducí el video hasta una línea con subtítulos",
      loginDesc: "Ingresá tu clave personal para acceder a tu biblioteca.",
      loginPlaceholder: "Clave personal...",
      loginQrHint: "Para entrar desde el celular, escaneá el código QR que muestra la ventana de Zimu Subtitler en tu PC.",
      loginRemember: "Recordar en este dispositivo",
      loginBtn: "Entrar",
      logoutBtn: "Salir",
      loggedOutToast: "Sesión cerrada",
      stateMap: { "en cola": "En cola", "descargando": "Bajando", "subtitulos": "Subtítulos", "listo": "Listo", "error": "Error" },
    },
    en: {
      docTitle: "Zimu Subtitler · Learn Mandarin by watching videos",
      brandTitle: "Back to home",
      taglineEs: "中文 · Pinyin · Español",
      taglineEn: "中文 · Pinyin · English",
      tvBtnFull: "TV / Stremio",
      dlReady: "● HD Downloader ready",
      dlReadyShort: "● HD",
      dlReadyTitle: "Local downloader is connected: YouTube links download in HD with subtitles.",
      dlAddonOnly: "● Basic mode",
      dlAddonOnlyShort: "● Basic",
      dlAddonOnlyTitle: "HD Downloader is off. Turn it on from Zimu Subtitler on your PC.",
      offline: "Offline",
      heroTitle: "Your Chinese video library",
      heroDesc: "Paste a YouTube or Bilibili link to download it with triple subtitles, or watch your videos right here and on Stremio.",
      tone1: "1st", tone2: "2nd", tone3: "3rd", tone4: "4th", tone5: "neutral",
      urlPlaceholder: "Paste a YouTube or Bilibili link here...",
      paste: "Paste",
      q1080: "1080p HD (Recommended)",
      q720: "720p (lighter)",
      qMax: "Best available (up to 4K)",
      addVideo: "+ Add video",
      filterOffline: "📱 Offline",
      offlinePill: "📱 Offline mode",
      offlineBannerText: "Offline mode: watch the videos you saved on this device.",
      savedOfflineBadge: "📱 Offline",
      saveOfflineBtn: "📥 Save for offline viewing",
      savingOfflinePct: (p) => `Saving offline (${p}%)...`,
      removeOfflineBtn: "✓ Saved offline (Remove local copy)",
      savedOfflineToast: "Video saved for offline viewing",
      removedOfflineToast: "Local copy removed",
      saveOfflineTip: "Save on this device for offline viewing",
      dlSecOffline: "Save on this device (offline)",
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
      emptyNoVideos: "No videos yet. Paste a YouTube or Bilibili link above to get started.",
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
      tvModalTitle: "📺 Connect with Stremio (TV)",
      tvSimpleSteps: "Open Stremio signed into your account (same one as your TV) and click below. It installs all 4 subtitle modes and your “Zimu Subtitler” video row all at once:",
      tvPillRow: "🎬 Your “Zimu Subtitler” row",
      tvPrimaryBtn: "📺 Install Zimu Subtitler in Stremio",
      tvOrderNote: "On your TV, under Subtitles, they are four entries in a row: “Chinotri” (all three lines), “Chinopin” (Chinese and pinyin), {x} and “Chino” (Chinese only). In your own videos, Chinotri turns on by itself: it is the “English” entry.",
      tvOrderEs: "“Chinoesp” (Chinese and Spanish)",
      tvOrderEn: "“Chinoeng” (Chinese and English)",
      tvLangLabel: "Translation on TV and in Anki",
      tvLangSaved: "Done. On your TV, leave the video and open it again.",
      iaLabel: "Translate with AI on the PC",
      onTimeTitle: "Movies and shows with subtitles on time",
      onTimeEs: "On your TV, go to Subtitles > Español and choose “Zimu Subtitler”: your PC listens to a bit of the video and puts the subtitle on time. If there are none in Spanish, it translates them.",
      onTimeEn: "On your TV, go to Subtitles > English and choose “Zimu Subtitler”: your PC listens to a bit of the video and puts the subtitle on time. If there are none in English, it translates them.",
      rdConnect: "Connect RealDebrid",
      rdDisconnect: "Disconnect RealDebrid",
      rdCancel: "Cancel",
      rdOff: "If you use RealDebrid, connect it so your PC can find the video.",
      rdWaiting: "Sign in to your RealDebrid account and approve:",
      rdOpen: "Open RealDebrid (code {x})",
      rdOn: "✓ RealDebrid connected.",
      rdExpired: "The code expired. Try again.",
      rdCut: "RealDebrid got disconnected. Connect it again.",
      tvAddrTemp: "Heads up: this address changes every time Zimu Subtitler restarts on your PC. If your TV stops finding the addon, install it again from here.",
      tvAddrLocal: "This link only works for Stremio on this PC. For your TV, use “Conectar Stremio en la TV” in the Zimu Subtitler window.",
      tvLibSettings: "Library settings (folder & auto playlist)",
      tvFolderTitle: "Synced folder on your PC",
      tvFolderPrefix: "Any video you place in",
      tvFolderSuffix: "appears automatically here and in Zimu Subtitler on Stremio.",
      tvPlaylistTitle: "Auto-sync YouTube playlist (optional)",
      playlistPlaceholder: "Public or unlisted playlist link",
      saveBtn: "Save",
      playlistSaved: "Playlist saved",
      installBtn: "Install",
      pastedToast: "Link pasted",
      pasteManualToast: "Long-press the box and tap Paste",
      pasteFirstToast: "Paste a YouTube or Bilibili link first",
      dlStartedToast: "Download started on your PC!",
      improveBtn: "⬆ Get it in HD",
      improveTip: "This video is {q}p and looks blurry. Downloads it again in up to 1080p and keeps the subtitles.",
      dlRobot: "YouTube asks to confirm you're not a robot",
      dlRobotHelp: (folder) => `YouTube didn't allow the download. Get the video in 1080p with the program you use and save it in the ${folder} folder on your PC: it replaces the old one by itself and keeps the subtitles.`,
      queuedToast: "Video added to queue",
      cancellingToast: "Cancelling download...",
      playToInspectToast: "Play the video to a line with subtitles",
      loginDesc: "Enter your personal access key to open your library.",
      loginPlaceholder: "Personal key...",
      loginQrHint: "To open it on your phone, scan the QR code shown in the Zimu Subtitler window on your PC.",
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
      showLoginScreen(data.con_clave);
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
      showLoginScreen(data.con_clave);
      throw new Error(data.error || "Requiere clave");
    }
    if (!r.ok) throw new Error(data.error || `Error ${r.status}`);
    return data;
  }

  function showLoginScreen(conClave = state.auth.con_clave) {
    state.auth.authenticated = false;
    $("loginForm").style.display = $("loginPwdDesc").style.display = conClave ? "" : "none";
    $("loginView").style.display = "flex";
    $("appTopbar").style.display = "none";
    $("appMain").style.display = "none";
    $("loginError").style.display = "none";
    if (conClave) setTimeout(() => { $("loginPasswordInput").focus(); }, 50);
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
        canal: off.canal || "",
        duracion: off.duracion || 0,
        tamano: off.tamano || 0,
        estado: "listo",
        estado_texto: "Listo",
        has_video: off.has_video,
        has_subs: off.has_subs,
        thumb_url: off.thumb_data_url || "/youtube/icono-192.png",
        origen_chino: t("savedOfflineBadge"),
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
      const robot = (h) => h.status === "error" && /not a bot/i.test(h.error || "");
      historyStrip.innerHTML = recent.map((h) => {
        const cls = h.status === "done"
          ? (h.video_quality && h.video_quality.low_res ? "pill-amber" : "pill-green")
          : (h.status === "error" ? "pill-red" : "pill-muted");
        const label = robot(h) ? t("dlRobot") : (h.status_text || h.status);
        return `<div class="history-pill"><strong class="pill ${cls}">${escapeHtml(label)}</strong><span title="${escapeHtml(h.title || h.url)}">${escapeHtml(h.title || h.url)}</span></div>`;
      }).join("") + (robot(recent[0]) ? `<div class="history-help">${escapeHtml(t("dlRobotHelp", (state.overview || {}).local_folder || "Videos"))}</div>` : "");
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
          : `<span class="pill pill-blue thumb-status">${escapeHtml(localizedState(v.estado, v.estado_texto) + (v.progreso ? ` ${v.progreso}%` : ""))}</span>`);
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
            ${v.mejorable && state.serverOnline ? `<div class="video-card-low"><span class="pill pill-amber">${v.calidad}p</span><button type="button" class="btn btn-subtle btn-sm" data-improve="${escapeHtml(v.id)}" title="${escapeHtml(t("improveTip").replace("{q}", v.calidad))}">${escapeHtml(t("improveBtn"))}</button></div>` : ""}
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
    const addons = data.stremio_addons || [];
    const primary = addons.find((a) => a.primary) || addons[0];
    const primaryBtn = $("stremioPrimaryBtn");
    if (primaryBtn && primary) {
      primaryBtn.href = primary.install_url;
      const note = $("stremioAddrNote");
      const key = { temporal: "tvAddrTemp", esta_pc: "tvAddrLocal" }[primary.direccion];
      note.textContent = key ? t(key) : "";
      note.style.display = key ? "block" : "none";
    }
    renderTranslation(data);
  }

  // Idioma de la traducción en la tele y traductor con IA: son ajustes de la PC, valen para todos los dispositivos
  function renderTranslation(data) {
    const en = data.idioma_traduccion === "en";
    document.querySelectorAll("#tvLangSwitch .seg-btn").forEach((b) => b.classList.toggle("active", (b.dataset.tvLang === "en") === en));
    $("tvPillAll").textContent = `中文 + Pinyin + ${en ? "English" : "Español"}`;
    $("tvPillTrans").textContent = `中文 + ${en ? "English" : "Español"}`;
    $("tvOrderNote").textContent = t("tvOrderNote").replace("{x}", t(en ? "tvOrderEn" : "tvOrderEs"));
    $("tvPillOnTime").textContent = en ? "English on time" : "Español a tiempo";
    $("onTimeHelp").textContent = t(en ? "onTimeEn" : "onTimeEs");
    if (data.ia) {
      $("iaToggle").checked = data.ia.activa;
      $("iaStatus").textContent = data.ia.texto[state.uiLang] || data.ia.texto.es;
    }
    if (data.a_tiempo) renderRealDebrid(data.a_tiempo.realdebrid);
  }

  // RealDebrid se conecta con un código que el usuario acepta en la página de RealDebrid: acá no se escribe ninguna clave
  let rdTimer = null;
  function renderRealDebrid(rd) {
    state.realdebrid = rd;
    const waiting = !rd.conectado && !!rd.codigo;
    $("rdBtn").textContent = t(rd.conectado ? "rdDisconnect" : waiting ? "rdCancel" : "rdConnect");
    $("rdStatus").textContent = t(rd.conectado ? "rdOn" : waiting ? "rdWaiting" : { vencido: "rdExpired", cortado: "rdCut" }[rd.aviso] || "rdOff");
    $("rdLink").style.display = waiting ? "" : "none";
    clearTimeout(rdTimer);
    if (!waiting) return;
    $("rdLink").href = rd.enlace;
    $("rdLink").textContent = t("rdOpen").replace("{x}", rd.codigo);
    rdTimer = setTimeout(async () => {
      try {
        const res = await fetch("/api/web/a-tiempo");
        renderRealDebrid(res.ok ? (await res.json()).realdebrid : rd);
      } catch { renderRealDebrid(rd); }
    }, 3000);
  }

  async function toggleRealDebrid() {
    const rd = state.realdebrid || {};
    $("rdBtn").disabled = true;
    try {
      renderRealDebrid((await apiPost(`/api/web/realdebrid/${rd.conectado || rd.codigo ? "desconectar" : "conectar"}`)).realdebrid);
    } catch (e) {
      showToast(e.message);
    } finally {
      $("rdBtn").disabled = false;
    }
  }

  async function saveTranslation(change) {
    try {
      const res = await apiPost("/api/web/settings", change);
      Object.assign(state.overview || {}, { idioma_traduccion: res.idioma_traduccion, ia: res.ia });
      renderTranslation(res);
      if (change.idioma_traduccion) showToast(t("tvLangSaved"));
    } catch (e) {
      showToast(e.message);
      if (state.overview) renderTranslation(state.overview);
    }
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
        origen_chino: t("savedOfflineBadge"),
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
      renderLibrary((state.overview && state.overview.videos) || []);
    });

    $("searchInput").addEventListener("input", (e) => {
      state.search = e.target.value;
      renderLibrary((state.overview && state.overview.videos) || []);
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
      const hdBtn = e.target.closest("[data-improve]");
      if (hdBtn) {
        hdBtn.disabled = true;
        try {
          await apiPost("/api/web/improve", { id: hdBtn.dataset.improve });
          showToast(t("dlStartedToast"));
          loadOverview();
        } catch (err) {
          showToast(err.message);
          hdBtn.disabled = false;
        }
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

    $("openTvModalBtn").addEventListener("click", () => { $("tvModal").style.display = "flex"; });
    $("tvLangSwitch").addEventListener("click", (e) => {
      const btn = e.target.closest(".seg-btn");
      if (btn) saveTranslation({ idioma_traduccion: btn.dataset.tvLang });
    });
    $("iaToggle").addEventListener("change", (e) => saveTranslation({ traductor_ia: e.target.checked }));
    $("rdBtn").addEventListener("click", toggleRealDebrid);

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
