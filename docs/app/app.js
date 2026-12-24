/*
 * Chino TV Web independiente (Android, iOS y navegador — funciona sin PC y sin conexion).
 * Reutiliza window.ChinoOffline (offline.js + mandarin-dict.json) para procesar todo localmente.
 */
(() => {
  "use strict";

  const I18N = {
    es: {
      docTitle: "Chino TV · Estudiar mandarín en tu celular o navegador",
      brandTitle: "Volver a la biblioteca",
      readyPill: "● Listo sin conexión",
      loadingDictPill: "● Cargando diccionario...",
      homeBtn: "Inicio",
      heroTitle: "Estudiá mandarín desde tu celular",
      heroDesc: "Abrí videos de tu teléfono, pegá un video de YouTube con subtítulos o estudiá texto en chino. Todo corre en tu dispositivo y funciona incluso sin internet.",
      tone1: "1º", tone2: "2º", tone3: "3º", tone4: "4º", tone5: "neutro",
      tabVideo: "🎬 Video del dispositivo",
      tabYt: "▶ YouTube + subtítulos",
      tabText: "📝 Texto en chino",
      lblVideo: "1. Video (.mp4, .mov, .webm)",
      lblZhSub: "2. Subtítulos en chino (.srt o .vtt)",
      lblTrSub: "3. Traducción ES/EN (opcional)",
      lblYtUrl: "1. Enlace de YouTube",
      ytUrlPh: "https://www.youtube.com/watch?v=...",
      ytNote: "El video se reproduce desde YouTube con los 3 subtítulos sincronizados debajo.",
      saveLocalCheck: "Guardar en este dispositivo para ver sin conexión",
      openStudyBtn: "▶ Abrir con subtítulos triples",
      textTitlePh: "Título (opcional)...",
      textAreaPh: "Pegá frases, diálogos o letras en chino (simplificado o tradicional)...\n早上好，好久不见！\n我们明天去北京吧。",
      studyTextBtn: "Generar pinyin y tarjetas HSK",
      savedTitle: "En este dispositivo",
      wantPcBtn: "💻 ¿Tenés PC? Bajá Chino TV para Windows",
      demoTitle: "Ejemplo interactivo · Chongqing (Piso 23)",
      demoBadge: "Ejemplo listo",
      localBadge: "📱 En este dispositivo",
      textBadge: "📝 Texto",
      watchBtn: "▶ Mirar",
      studyBtn: "▶ Estudiar",
      cardsBtn: "🃏 Tarjetas",
      backToLib: "← Biblioteca",
      exportSrtBtn: "⬇ Subtítulos (.srt)",
      placeOverlay: "Sobre video",
      placeBelow: "Debajo",
      placeBoth: "Ambos",
      posBottom: "⬇ Abajo",
      posTop: "⬆ Arriba",
      fullscreenShort: "Completa",
      colorsBtn: "Colores",
      inspectWords: "🔍 Ver palabras",
      lookupTitle: "Desglose de palabras (HSK)",
      closeBtn: "Cerrar ✕",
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
      filterAll: "Todos",
      viewList: "Lista",
      viewReview: "Repasar",
      resetDeck: "Reiniciar mazo",
      tapToFlip: "Tocá para ver la respuesta",
      reviewLater: "Repasar después",
      iKnowIt: "✓ Ya la sé",
      linesCount: (n) => `${n} líneas`,
      lineOf: (i, n, t) => `Línea ${i} de ${n}${t ? " · " + t : ""}`,
      listenScene: (t) => `▶ Escuchar (${t})`,
      fcProgress: (k, t, r) => `${k} / ${t} sabidas · ${r} pendientes`,
      fcNoCards: "Sin tarjetas",
      fcTryOther: "Probá eligiendo otro filtro HSK.",
      fcDoneBadge: "¡Completado!",
      fcDoneDesc: "Repasaste todas las palabras de este filtro.",
      vocabEmpty: "No hay palabras de ese nivel HSK en este contenido.",
      noTranscriptMatch: "No hay líneas que coincidan con esa búsqueda.",
      confirmDelete: "¿Quitar este elemento guardado de este dispositivo?",
      removedToast: "Quitado del dispositivo",
      processingMsg: "Procesando subtítulos y diccionario HSK...",
      needTextMsg: "Pegá al menos una línea en chino.",
      badYtMsg: "No reconocí un enlace válido de YouTube.",
      noCuesMsg: "No encontré subtítulos válidos (.srt o .vtt) en ese archivo.",
      srtExportedToast: "Subtítulos .srt descargados",
    },
    en: {
      docTitle: "Chino TV · Study Mandarin on your phone or browser",
      brandTitle: "Back to library",
      readyPill: "● Ready offline",
      loadingDictPill: "● Loading dictionary...",
      homeBtn: "Home",
      heroTitle: "Study Mandarin on your phone",
      heroDesc: "Open videos from your device, pair a YouTube video with subtitles, or study Chinese text. Everything runs right on your device and works offline.",
      tone1: "1st", tone2: "2nd", tone3: "3rd", tone4: "4th", tone5: "neutral",
      tabVideo: "🎬 Device video",
      tabYt: "▶ YouTube + subtitles",
      tabText: "📝 Chinese text",
      lblVideo: "1. Video (.mp4, .mov, .webm)",
      lblZhSub: "2. Chinese subtitles (.srt or .vtt)",
      lblTrSub: "3. EN/ES translation (optional)",
      lblYtUrl: "1. YouTube link",
      ytUrlPh: "https://www.youtube.com/watch?v=...",
      ytNote: "Plays directly from YouTube with triple subtitles synced below.",
      saveLocalCheck: "Save on this device for offline viewing",
      openStudyBtn: "▶ Open with triple subtitles",
      textTitlePh: "Title (optional)...",
      textAreaPh: "Paste Chinese sentences, dialogues, or lyrics (simplified or traditional)...\n早上好，好久不见！\n我们明天去北京吧。",
      studyTextBtn: "Generate pinyin & HSK cards",
      savedTitle: "On this device",
      wantPcBtn: "💻 Have a PC? Download Chino TV for Windows",
      demoTitle: "Interactive example · Chongqing (23rd floor)",
      demoBadge: "Sample ready",
      localBadge: "📱 On device",
      textBadge: "📝 Text",
      watchBtn: "▶ Watch",
      studyBtn: "▶ Study",
      cardsBtn: "🃏 Cards",
      backToLib: "← Library",
      exportSrtBtn: "⬇ Subtitles (.srt)",
      placeOverlay: "On video",
      placeBelow: "Below",
      placeBoth: "Both",
      posBottom: "⬇ Bottom",
      posTop: "⬆ Top",
      fullscreenShort: "Fullscreen",
      colorsBtn: "Colors",
      inspectWords: "🔍 Break down words",
      lookupTitle: "Word breakdown (HSK)",
      closeBtn: "Close ✕",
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
      filterAll: "All",
      viewList: "List",
      viewReview: "Study",
      resetDeck: "Reset deck",
      tapToFlip: "Tap to reveal answer",
      reviewLater: "Study again",
      iKnowIt: "✓ I know it",
      linesCount: (n) => `${n} lines`,
      lineOf: (i, n, t) => `Line ${i} of ${n}${t ? " · " + t : ""}`,
      listenScene: (t) => `▶ Play scene (${t})`,
      fcProgress: (k, t, r) => `${k} / ${t} learned · ${r} left`,
      fcNoCards: "No cards",
      fcTryOther: "Try another HSK level filter.",
      fcDoneBadge: "All done!",
      fcDoneDesc: "You reviewed every word in this filter.",
      vocabEmpty: "No words from this HSK level here.",
      noTranscriptMatch: "No lines match your search.",
      confirmDelete: "Remove this saved item from this device?",
      removedToast: "Removed from device",
      processingMsg: "Processing subtitles & HSK dictionary...",
      needTextMsg: "Paste at least one line in Chinese.",
      badYtMsg: "Could not recognize a valid YouTube link.",
      noCuesMsg: "No valid subtitles (.srt or .vtt) found in that file.",
      srtExportedToast: "Downloaded .srt subtitles",
    },
  };

  // Ejemplo integrado (Chongqing 20s) para probar la experiencia completa en 1 toque
  const BUILTIN_DEMO_RAW = [
    { a: 0, b: 1850, zh: "给大家展示一下", es: "Les voy a mostrar algo", en: "Let me show you something" },
    { a: 1900, b: 4750, zh: "你从这里看，这完全是一楼对不对？", es: "Desde acá parece el primer piso, ¿no?", en: "From here it looks just like the 1st floor, right?" },
    { a: 4800, b: 7900, zh: "这么多高楼都是从这里拔地而起的", es: "Todos estos rascacielos suben desde acá", en: "All these skyscrapers rise right up from here" },
    { a: 7950, b: 10650, zh: "但是最神奇的是往这边转一下，来", es: "Pero lo más increíble es girar hacia acá, vení", en: "But the most amazing part is turning over here, come" },
    { a: 10700, b: 13300, zh: "到这个跟前看一看", es: "Vení a mirar acá de cerca", en: "Come take a close look right here" },
    { a: 13350, b: 16500, zh: "这里其实是二十三层", es: "En realidad acá es el piso 23", en: "This is actually the 23rd floor" },
    { a: 16550, b: 20400, zh: "看那个下面楼有多高", es: "Mirá lo altos que son los edificios de abajo", en: "Look how tall those buildings are below" },
  ];

  const state = {
    uiLang: localStorage.getItem("chinotv_ui_lang") === "en" ? "en" : "es",
    subLang: localStorage.getItem("chinotv_sub_lang") === "en" ? "en" : "es",
    mode: localStorage.getItem("chinotv_mode") || "completo",
    toneColors: localStorage.getItem("chinotv_colors") !== "0",
    fontSize: localStorage.getItem("chinotv_size") || "md",
    subPlace: localStorage.getItem("chinotv_sub_place_v2") || "overlay",
    overlayPos: localStorage.getItem("chinotv_overlay_pos") === "top" ? "top" : "bottom",
    dict: null,
    savedList: [],
    active: null, // { id, titulo, kind: "video"|"youtube"|"text", videoUrl, youtubeId, cues, palabras }
    activeObjectUrl: null,
    activeCueIndex: -1,
    hskFilter: "all",
    vocabView: "list",
    fcDeck: [],
    fcIndex: 0,
    fcKnown: new Set(),
    fcFlipped: false,
    ytPlayer: null,
    ytPollTimer: null,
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

  let toastTimer = null;
  function showToast(msg) {
    const el = $("toast");
    el.textContent = msg;
    el.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.remove("show"), 2600);
  }

  function parseYoutubeId(raw) {
    const s = String(raw || "").trim();
    const m = s.match(/(?:v=|youtu\.be\/|shorts\/|embed\/)([A-Za-z0-9_-]{11})/);
    if (m) return m[1];
    if (/^[A-Za-z0-9_-]{11}$/.test(s)) return s;
    return null;
  }

  function cueTranslation(c) {
    if (!c) return "";
    return state.subLang === "en" ? (c.en || c.es || "") : (c.es || c.en || "");
  }

  function showPyForMode() { return state.mode === "completo" || state.mode === "pinyin"; }
  function showTransForMode() { return state.mode === "completo" || state.mode === "espanol"; }

  function applyUiLanguage() {
    document.documentElement.lang = state.uiLang;
    document.title = t("docTitle");
    $("brandTagline").textContent = state.subLang === "en" ? "中文 · Pinyin · English" : "中文 · Pinyin · Español";
    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const k = el.dataset.i18n;
      if (t(k) !== undefined) el.textContent = t(k);
    });
    document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
      el.placeholder = t(el.dataset.i18nPlaceholder);
    });
    document.querySelectorAll("#uiLangSwitch .seg-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.uiLang === state.uiLang);
    });
    document.querySelectorAll("#subLangSwitch .seg-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.subLang === state.subLang);
    });
    $("overlayPosBtn").textContent = state.overlayPos === "top" ? t("posTop") : t("posBottom");
    renderLibrary();
    if (state.active) {
      renderCurrentCueBox();
      renderTranscript();
      renderVocab();
    }
  }

  async function ensureDict() {
    if (state.dict) return state.dict;
    $("dictStatusPill").textContent = t("loadingDictPill");
    state.dict = await window.ChinoOffline.loadDict("mandarin-dict.json");
    $("dictStatusPill").textContent = t("readyPill");
    return state.dict;
  }

  async function refreshSavedList() {
    try {
      state.savedList = await window.ChinoOffline.dbListSummaries();
    } catch {
      state.savedList = [];
    }
    renderLibrary();
  }

  function renderLibrary() {
    const items = [
      {
        id: "__demo__",
        titulo: t("demoTitle"),
        badge: t("demoBadge"),
        dur: "0:20",
        thumb: "../demo-poster.jpg?v=256",
        isDemo: true,
        isText: false,
      },
      ...state.savedList.map((v) => ({
        id: v.id,
        titulo: v.titulo,
        badge: v.has_video ? t("localBadge") : t("textBadge"),
        dur: v.duracion ? window.ChinoOffline.fmtTimeShort(v.duracion * 1000) : "",
        thumb: v.thumb_data_url || "icono-192.png",
        isDemo: false,
        isText: !v.has_video && !v.youtube_id,
      })),
    ];

    $("videoCount").textContent = String(items.length);
    $("videoGrid").innerHTML = items.map((item) => `
      <article class="video-card">
        <div class="thumb-wrap" data-open-item="${escapeHtml(item.id)}">
          <img src="${escapeHtml(item.thumb)}" alt="" loading="lazy">
          <span class="pill ${item.isDemo ? "pill-green" : "pill-blue"} thumb-status">${escapeHtml(item.badge)}</span>
          ${item.dur ? `<span class="thumb-dur">${escapeHtml(item.dur)}</span>` : ""}
          <div class="thumb-play"><div class="thumb-play-circle">▶</div></div>
        </div>
        <div class="video-card-body">
          <div class="video-card-title" data-open-item="${escapeHtml(item.id)}">${escapeHtml(item.titulo)}</div>
          <div class="video-card-actions">
            <button type="button" class="btn btn-primary btn-sm" data-open-item="${escapeHtml(item.id)}">${escapeHtml(item.isText ? t("studyBtn") : t("watchBtn"))}</button>
            <button type="button" class="btn btn-subtle btn-sm" data-open-vocab="${escapeHtml(item.id)}">${escapeHtml(t("cardsBtn"))}</button>
            ${item.isDemo ? "" : `<button type="button" class="btn btn-ghost btn-sm" data-del-item="${escapeHtml(item.id)}">🗑</button>`}
          </div>
        </div>
      </article>
    `).join("");
  }

  // ==================== REPRODUCTOR YOUTUBE IFRAME (OPCIONAL) ====================
  let _ytApiReady = null;
  function loadYoutubeApi() {
    if (window.YT && window.YT.Player) return Promise.resolve();
    if (!_ytApiReady) {
      _ytApiReady = new Promise((resolve) => {
        window.onYouTubeIframeAPIReady = () => resolve();
        const s = document.createElement("script");
        s.src = "https://www.youtube.com/iframe_api";
        document.head.appendChild(s);
      });
    }
    return _ytApiReady;
  }

  function destroyYtPlayer() {
    clearInterval(state.ytPollTimer);
    state.ytPollTimer = null;
    if (state.ytPlayer && state.ytPlayer.destroy) {
      try { state.ytPlayer.destroy(); } catch {}
    }
    state.ytPlayer = null;
    $("ytPlayerMount").innerHTML = "";
  }

  async function mountYtPlayer(ytId) {
    destroyYtPlayer();
    await loadYoutubeApi();
    $("ytPlayerMount").innerHTML = '<div id="ytInnerDiv"></div>';
    state.ytPlayer = new window.YT.Player("ytInnerDiv", {
      width: "100%",
      height: "100%",
      videoId: ytId,
      playerVars: { playsinline: 1, rel: 0, modestbranding: 1 },
      events: {
        onReady: () => {
          state.ytPollTimer = setInterval(() => {
            if (!state.ytPlayer || !state.ytPlayer.getCurrentTime) return;
            syncCueForMs((state.ytPlayer.getCurrentTime() || 0) * 1000, false);
          }, 200);
        },
      },
    });
  }

  // ==================== REPRODUCTOR Y SUBTITULOS ====================
  async function openStudyItem(item, initialTab = "transcript") {
    closeMediaOnly();
    state.active = item;
    state.activeCueIndex = item.kind === "text" ? 0 : -1;
    state.fcKnown = new Set();

    $("libraryView").style.display = "none";
    $("playerView").style.display = "block";
    $("lookupPanel").style.display = "none";
    $("playerTitle").textContent = item.titulo;
    $("playerSubtitleMeta").textContent = t("linesCount", item.cues.length);

    if (item.kind === "video") {
      $("videoShell").style.display = "block";
      $("ytShell").style.display = "none";
      $("subPlaceSwitch").style.display = "inline-flex";
      $("fullscreenBtn").style.display = "inline-flex";
      $("speedSelect").style.display = "inline-block";
      $("videoEl").src = item.videoUrl;
    } else if (item.kind === "youtube") {
      $("videoShell").style.display = "none";
      $("ytShell").style.display = "block";
      $("subPlaceSwitch").style.display = "none";
      $("overlayPosBtn").style.display = "none";
      $("fullscreenBtn").style.display = "none";
      $("speedSelect").style.display = "inline-block";
      mountYtPlayer(item.youtubeId);
    } else {
      $("videoShell").style.display = "none";
      $("ytShell").style.display = "none";
      $("subPlaceSwitch").style.display = "none";
      $("overlayPosBtn").style.display = "none";
      $("fullscreenBtn").style.display = "none";
      $("speedSelect").style.display = "none";
    }

    $("vocabTabCount").textContent = item.palabras.length ? `(${item.palabras.length})` : "";
    setSideTab(initialTab);
    applyStudyPrefs();
    rebuildFlashcardDeck();
    renderTranscript();
    renderVocab();
    renderCurrentCueBox();
    window.scrollTo({ top: 0, behavior: "instant" });
  }

  function closeMediaOnly() {
    const v = $("videoEl");
    v.pause();
    v.removeAttribute("src");
    v.load();
    destroyYtPlayer();
    if (state.activeObjectUrl) {
      URL.revokeObjectURL(state.activeObjectUrl);
      state.activeObjectUrl = null;
    }
  }

  function closePlayer() {
    closeMediaOnly();
    state.active = null;
    $("playerView").style.display = "none";
    $("libraryView").style.display = "block";
    refreshSavedList();
  }

  function applyStudyPrefs() {
    document.body.classList.toggle("no-tone-colors", !state.toneColors);
    $("toggleColorsBtn").classList.toggle("active-toggle", state.toneColors);
    $("subStage").dataset.size = state.fontSize;

    const isLocalVideo = state.active && state.active.kind === "video";
    const showOverlay = isLocalVideo && (state.subPlace === "overlay" || state.subPlace === "both");
    const showBelow = !isLocalVideo || state.subPlace === "below" || state.subPlace === "both";

    const ov = $("videoOverlaySubs");
    ov.style.display = showOverlay ? "block" : "none";
    ov.dataset.size = state.fontSize;
    ov.dataset.pos = state.overlayPos;

    $("stageLines").style.display = showBelow ? "flex" : "none";
    $("subStage").classList.toggle("compact", !showBelow);
    $("overlayPosBtn").style.display = showOverlay ? "inline-flex" : "none";
    $("overlayPosBtn").textContent = state.overlayPos === "top" ? t("posTop") : t("posBottom");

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
    const cues = state.active && state.active.cues;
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
    const cues = state.active && state.active.cues;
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
    const timeLbl = state.active.kind === "text" ? "" : window.ChinoOffline.fmtTimeShort(c.a);
    $("cueCounter").textContent = t("lineOf", idx + 1, cues.length, timeLbl);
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

  function syncCueForMs(ms, force) {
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

  function jumpToCue(idx) {
    const cues = state.active && state.active.cues;
    if (!cues || idx < 0 || idx >= cues.length) return;
    const c = cues[idx];
    if (state.active.kind === "video") {
      const v = $("videoEl");
      v.currentTime = Math.max(0, c.a / 1000);
      v.play().catch(() => {});
      syncCueForMs(c.a, true);
    } else if (state.active.kind === "youtube" && state.ytPlayer && state.ytPlayer.seekTo) {
      state.ytPlayer.seekTo(c.a / 1000, true);
      state.ytPlayer.playVideo();
      syncCueForMs(c.a, true);
    } else {
      state.activeCueIndex = idx;
      renderCurrentCueBox();
      document.querySelectorAll(".cue-item.active").forEach((el) => el.classList.remove("active"));
      const curEl = document.querySelector(`.cue-item[data-cue="${idx}"]`);
      if (curEl) curEl.classList.add("active");
    }
  }

  function renderTranscript() {
    const cues = state.active && state.active.cues;
    const list = $("transcriptList");
    if (!cues || !cues.length) return;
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
      const timeLbl = state.active.kind === "text" ? `#${c.i + 1}` : window.ChinoOffline.fmtTimeShort(c.a);
      return `
        <div class="cue-item ${c.i === state.activeCueIndex ? "active" : ""}" data-cue="${c.i}">
          <div class="cue-item-head">
            <span>${escapeHtml(timeLbl)}</span>
            <button type="button" class="btn-link tiny" data-lookup-cue="${c.i}">🔍</button>
          </div>
          <div class="cue-item-zh">${escapeHtml(c.zh)}</div>
          ${showPy && c.py ? `<div class="cue-item-py">${c.pyc_html || escapeHtml(c.py)}</div>` : ""}
          ${showTr && tr ? `<div class="cue-item-es">${escapeHtml(tr)}</div>` : ""}
        </div>
      `;
    }).join("");
  }

  function wordMeaningsOrder(item) {
    if (state.subLang === "en") {
      return [item.significado_en || item.significado_es || "", item.significado_en ? (item.significado_es || "") : ""];
    }
    return [item.significado_es || item.significado_en || "", item.significado_es ? (item.significado_en || "") : ""];
  }

  async function inspectText(text) {
    const clean = (text || "").trim();
    if (!clean || clean === "···") return;
    if (state.active && state.active.kind === "video") {
      const v = $("videoEl");
      state.wasPlayingBeforeLookup = !v.paused;
      if (!v.paused) v.pause();
    }
    const dict = await ensureDict();
    const data = window.ChinoOffline.lookupWordOrChars(clean, dict);
    const hanTokens = (data.tokens || []).filter((tok) => tok.is_han);
    const panel = $("lookupPanel");
    const body = $("lookupBody");
    panel.style.display = "block";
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
            ${tok.nivel ? `<span class="hsk-pill">HSK ${tok.nivel}</span>` : ""}
          </div>
          <div class="word-chip-py">${tok.pinyin_html || escapeHtml(tok.pinyin_plain)}</div>
          ${primary ? `<div class="word-chip-es">${escapeHtml(primary)}</div>` : ""}
          ${secondary ? `<div class="word-chip-en">${escapeHtml(secondary)}</div>` : (!primary ? `<div class="word-chip-en">${escapeHtml(t("noHskEntry"))}</div>` : "")}
        </div>
      `;
    }).join("");
  }

  function getFilteredVocab() {
    const all = (state.active && state.active.palabras) || [];
    if (state.hskFilter === "all") return all;
    const lv = Number(state.hskFilter);
    return lv >= 4 ? all.filter((w) => Number(w.nivel) >= 4) : all.filter((w) => Number(w.nivel) === lv);
  }

  function rebuildFlashcardDeck() {
    state.fcDeck = getFilteredVocab().slice();
    state.fcIndex = 0;
    state.fcFlipped = false;
  }

  function renderVocab() {
    const listPane = $("vocabListPane");
    const fcPane = $("flashcardPane");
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
      const ctxTr = state.subLang === "en" ? (w.contexto_en || w.contexto_es || "") : (w.contexto_es || w.contexto_en || "");
      return `
        <div class="vocab-card">
          <div class="vocab-card-top">
            <div><span class="vocab-hanzi">${escapeHtml(w.hanzi)}</span> <span class="vocab-py">${w.pinyin_html}</span></div>
            <span class="hsk-pill">HSK ${w.nivel}</span>
          </div>
          <div class="vocab-es">${escapeHtml(primary)}</div>
          ${secondary ? `<div class="vocab-en">${escapeHtml(secondary)}</div>` : ""}
          <div class="vocab-ctx">
            <div>${w.contexto_zh_html}</div>
            <div class="vocab-ctx-foot">
              <span class="muted small">${escapeHtml(ctxTr)}</span>
              <button type="button" class="btn btn-subtle btn-xs" data-jump-ms="${w.tiempo_ms}">▶ ${escapeHtml(w.tiempo_str)}</button>
            </div>
          </div>
        </div>
      `;
    }).join("");
  }

  function currentFlashcard() {
    const rem = state.fcDeck.filter((w) => !state.fcKnown.has(w.hanzi));
    return rem.length ? rem[state.fcIndex % rem.length] : null;
  }

  function renderFlashcard() {
    const rem = state.fcDeck.filter((w) => !state.fcKnown.has(w.hanzi));
    const total = state.fcDeck.length;
    $("fcProgressText").textContent = t("fcProgress", total - rem.length, total, rem.length);
    if (!total) {
      $("fcHsk").textContent = ""; $("fcHanzi").textContent = t("fcNoCards"); $("fcCtxZh").textContent = t("fcTryOther"); $("fcBack").style.display = "none"; return;
    }
    if (!rem.length) {
      $("fcHsk").textContent = t("fcDoneBadge"); $("fcHanzi").textContent = "太棒了！"; $("fcCtxZh").textContent = t("fcDoneDesc"); $("fcBack").style.display = "none"; return;
    }
    if (state.fcIndex >= rem.length) state.fcIndex = 0;
    const w = rem[state.fcIndex];
    const [primary, secondary] = wordMeaningsOrder(w);
    const ctxTr = state.subLang === "en" ? (w.contexto_en || w.contexto_es || "") : (w.contexto_es || w.contexto_en || "");
    $("fcHsk").textContent = `HSK ${w.nivel}`;
    $("fcHanzi").textContent = w.hanzi;
    $("fcCtxZh").innerHTML = w.contexto_zh_html;
    $("fcPinyin").innerHTML = w.pinyin_html;
    $("fcMeaningPrimary").textContent = primary;
    $("fcMeaningSecondary").textContent = secondary;
    $("fcCtxPy").innerHTML = w.contexto_py_html;
    $("fcCtxTrans").textContent = ctxTr;
    $("fcBack").style.display = state.fcFlipped ? "block" : "none";
    $("fcJumpBtn").dataset.jumpMs = String(w.tiempo_ms);
    $("fcJumpBtn").textContent = t("listenScene", w.tiempo_str);
  }

  function setSideTab(tab) {
    document.querySelectorAll(".side-tab").forEach((b) => b.classList.toggle("active", b.dataset.tab === tab));
    $("transcriptTab").style.display = tab === "transcript" ? "flex" : "none";
    $("vocabTab").style.display = tab === "vocab" ? "flex" : "none";
  }

  async function openById(id, initialTab = "transcript") {
    const dict = await ensureDict();
    if (id === "__demo__") {
      const cues = BUILTIN_DEMO_RAW.map((r, i) => {
        const ann = window.ChinoOffline.annotateLine(r.zh, dict);
        return { i, a: r.a, b: r.b, zh: ann.zh, py: ann.py, pyc_html: ann.pyc_html, pyc: ann.pyc, es: r.es, en: r.en };
      });
      const palabras = window.ChinoOffline.extractVocabFromCues(cues, { hskMax: 6, dict });
      await openStudyItem({
        id: "__demo__",
        titulo: t("demoTitle"),
        kind: "video",
        videoUrl: "../demo.mp4?v=256",
        cues,
        palabras,
      }, initialTab);
      return;
    }

    const rec = await window.ChinoOffline.dbGetVideo(id);
    if (!rec) return;
    let videoUrl = "";
    if (rec.video_blob) {
      videoUrl = URL.createObjectURL(rec.video_blob);
      state.activeObjectUrl = videoUrl;
    }
    const palabras = (rec.vocab && rec.vocab.palabras) || window.ChinoOffline.extractVocabFromCues(rec.cues || [], { hskMax: 6, dict });
    await openStudyItem({
      id: rec.id,
      titulo: rec.titulo,
      kind: videoUrl ? "video" : (rec.youtube_id ? "youtube" : "text"),
      videoUrl,
      youtubeId: rec.youtube_id || "",
      cues: rec.cues || [],
      palabras,
    }, initialTab);
  }

  function showNotice(msg) {
    const el = $("formNotice");
    if (!msg) { el.style.display = "none"; return; }
    el.textContent = msg;
    el.style.display = "block";
  }

  function bindEvents() {
    $("brandBtn").addEventListener("click", () => { if (state.active) closePlayer(); });
    $("backToLibBtn").addEventListener("click", closePlayer);

    $("uiLangSwitch").addEventListener("click", (e) => {
      const btn = e.target.closest("[data-ui-lang]");
      if (!btn) return;
      state.uiLang = btn.dataset.uiLang;
      state.subLang = state.uiLang;
      localStorage.setItem("chinotv_ui_lang", state.uiLang);
      localStorage.setItem("chinotv_sub_lang", state.subLang);
      applyUiLanguage();
    });

    $("subLangSwitch").addEventListener("click", (e) => {
      const btn = e.target.closest("[data-sub-lang]");
      if (!btn) return;
      state.subLang = btn.dataset.subLang;
      localStorage.setItem("chinotv_sub_lang", state.subLang);
      applyUiLanguage();
    });

    $("studySourceTabs").addEventListener("click", (e) => {
      const btn = e.target.closest("[data-src-tab]");
      if (!btn) return;
      const tab = btn.dataset.srcTab;
      document.querySelectorAll("#studySourceTabs .seg-btn").forEach((b) => b.classList.toggle("active", b === btn));
      $("localVideoForm").style.display = tab === "video" ? "block" : "none";
      $("ytSubForm").style.display = tab === "youtube" ? "block" : "none";
      $("textStudyForm").style.display = tab === "text" ? "block" : "none";
      showNotice("");
    });

    $("localVideoForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const vf = $("localVideoFile").files && $("localVideoFile").files[0];
      const zf = $("localZhFile").files && $("localZhFile").files[0];
      const tf = $("localTrFile").files && $("localTrFile").files[0];
      if (!vf || !zf) return;
      $("localVideoBtn").disabled = true;
      showNotice(t("processingMsg"));
      try {
        await ensureDict();
        const zhText = await zf.text();
        const trText = tf ? await tf.text() : "";
        const rec = await window.ChinoOffline.importLocalVideo({
          videoFile: vf,
          zhSrtText: zhText,
          esSrtText: state.uiLang === "en" ? "" : trText,
          enSrtText: state.uiLang === "en" ? trText : "",
          dictUrl: "mandarin-dict.json",
          persist: $("localSaveCheck").checked,
        });
        if (!rec.cues.length) { showNotice(t("noCuesMsg")); return; }
        showNotice("");
        $("localVideoForm").reset();
        const url = URL.createObjectURL(vf);
        state.activeObjectUrl = url;
        await openStudyItem({
          id: rec.id,
          titulo: rec.titulo,
          kind: "video",
          videoUrl: url,
          cues: rec.cues,
          palabras: rec.vocab.palabras,
        });
      } catch (err) {
        showNotice(err.message || "Error");
      } finally {
        $("localVideoBtn").disabled = false;
      }
    });

    $("ytSubForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const ytId = parseYoutubeId($("ytUrlInput").value);
      const zf = $("ytZhFile").files && $("ytZhFile").files[0];
      const tf = $("ytTrFile").files && $("ytTrFile").files[0];
      if (!ytId) { showNotice(t("badYtMsg")); return; }
      if (!zf) return;
      $("ytStudyBtn").disabled = true;
      showNotice(t("processingMsg"));
      try {
        const dict = await ensureDict();
        const zhText = await zf.text();
        const trText = tf ? await tf.text() : "";
        const cues = window.ChinoOffline.buildCuesFromSrt(zhText, {
          esRaw: state.uiLang === "en" ? "" : trText,
          enRaw: state.uiLang === "en" ? trText : "",
          dict,
        });
        if (!cues.length) { showNotice(t("noCuesMsg")); return; }
        const palabras = window.ChinoOffline.extractVocabFromCues(cues, { hskMax: 6, dict });
        showNotice("");
        await openStudyItem({
          id: "yt_" + ytId,
          titulo: `YouTube · ${ytId}`,
          kind: "youtube",
          youtubeId: ytId,
          cues,
          palabras,
        });
      } catch (err) {
        showNotice(err.message || "Error");
      } finally {
        $("ytStudyBtn").disabled = false;
      }
    });

    $("textStudyForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const raw = ($("textStudyArea").value || "").trim();
      if (!raw) { showNotice(t("needTextMsg")); return; }
      $("textStudyBtn").disabled = true;
      showNotice(t("processingMsg"));
      try {
        const dict = await ensureDict();
        const cues = window.ChinoOffline.buildCuesFromPlainText(raw, dict);
        const palabras = window.ChinoOffline.extractVocabFromCues(cues, { hskMax: 6, dict });
        const title = ($("textTitleInput").value || "").trim() || cues[0].zh.slice(0, 26);
        const id = "loc_txt_" + Date.now().toString(36);
        if ($("textSaveCheck").checked) {
          await window.ChinoOffline.dbPutVideo({
            id, source: "local", titulo: title, canal: "", duracion: 0, tamano: 0,
            saved_at: Date.now(), thumb_data_url: "", video_blob: null, cues, has_en: false,
            vocab: { video_id: id, ready: true, total: palabras.length, palabras },
          });
        }
        showNotice("");
        await openStudyItem({ id, titulo: title, kind: "text", cues, palabras });
      } catch (err) {
        showNotice(err.message || "Error");
      } finally {
        $("textStudyBtn").disabled = false;
      }
    });

    $("videoGrid").addEventListener("click", async (e) => {
      const openEl = e.target.closest("[data-open-item]");
      if (openEl) { openById(openEl.dataset.openItem, "transcript"); return; }
      const vocEl = e.target.closest("[data-open-vocab]");
      if (vocEl) { openById(vocEl.dataset.openVocab, "vocab"); return; }
      const delEl = e.target.closest("[data-del-item]");
      if (delEl) {
        if (!confirm(t("confirmDelete"))) return;
        await window.ChinoOffline.dbDeleteVideo(delEl.dataset.delItem);
        showToast(t("removedToast"));
        refreshSavedList();
      }
    });

    const v = $("videoEl");
    v.addEventListener("timeupdate", () => syncCueForMs((v.currentTime || 0) * 1000, false));
    v.addEventListener("seeked", () => syncCueForMs((v.currentTime || 0) * 1000, true));

    $("stageZh").addEventListener("click", () => {
      if (state.active && state.activeCueIndex >= 0) inspectText(state.active.cues[state.activeCueIndex].zh);
    });
    $("ovZh").addEventListener("click", (e) => {
      e.stopPropagation();
      if (state.active && state.activeCueIndex >= 0) inspectText(state.active.cues[state.activeCueIndex].zh);
    });
    $("inspectCurrentBtn").addEventListener("click", () => {
      if (state.active && state.activeCueIndex >= 0) inspectText(state.active.cues[state.activeCueIndex].zh);
    });
    $("closeLookupBtn").addEventListener("click", () => {
      $("lookupPanel").style.display = "none";
      if (state.wasPlayingBeforeLookup && state.active && state.active.kind === "video") {
        $("videoEl").play().catch(() => {});
        state.wasPlayingBeforeLookup = false;
      }
    });

    $("exportSrtBtn").addEventListener("click", () => {
      if (!state.active || !state.active.cues.length) return;
      const srt = window.ChinoOffline.buildSrtText(state.active.cues, {
        mode: state.mode, lang: state.subLang, colors: state.toneColors,
      });
      const blob = new Blob([srt], { type: "application/x-subrip;charset=utf-8" });
      const u = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = u;
      a.download = `${(state.active.titulo || "chino-tv").replace(/[\\/:*?"<>|]+/g, "_")}.srt`;
      a.click();
      setTimeout(() => URL.revokeObjectURL(u), 2000);
      showToast(t("srtExportedToast"));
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
    $("speedSelect").addEventListener("change", (e) => {
      const rate = Number(e.target.value) || 1;
      $("videoEl").playbackRate = rate;
      if (state.ytPlayer && state.ytPlayer.setPlaybackRate) state.ytPlayer.setPlaybackRate(rate);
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
    $("fullscreenBtn").addEventListener("click", () => {
      const shell = $("videoShell");
      if (document.fullscreenElement) document.exitFullscreen().catch(() => {});
      else if (shell.requestFullscreen) shell.requestFullscreen().catch(() => {});
      else if (shell.webkitRequestFullscreen) shell.webkitRequestFullscreen();
    });

    $("modeBar").addEventListener("click", (e) => {
      const btn = e.target.closest(".mode-btn");
      if (!btn) return;
      state.mode = btn.dataset.mode;
      localStorage.setItem("chinotv_mode", state.mode);
      applyStudyPrefs();
    });
    $("prevCueBtn").addEventListener("click", () => {
      if (!state.active) return;
      jumpToCue(Math.max(0, (state.activeCueIndex < 0 ? 0 : state.activeCueIndex) - 1));
    });
    $("repeatCueBtn").addEventListener("click", () => {
      if (!state.active) return;
      jumpToCue(Math.max(0, state.activeCueIndex));
    });
    $("nextCueBtn").addEventListener("click", () => {
      if (!state.active) return;
      jumpToCue(Math.min(state.active.cues.length - 1, (state.activeCueIndex < 0 ? -1 : state.activeCueIndex) + 1));
    });

    document.querySelectorAll(".side-tab").forEach((b) => b.addEventListener("click", () => setSideTab(b.dataset.tab)));
    $("transcriptSearch").addEventListener("input", renderTranscript);
    $("transcriptList").addEventListener("click", (e) => {
      const lk = e.target.closest("[data-lookup-cue]");
      if (lk && state.active) { e.stopPropagation(); inspectText(state.active.cues[Number(lk.dataset.lookupCue)].zh); return; }
      const it = e.target.closest(".cue-item");
      if (it) jumpToCue(Number(it.dataset.cue));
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
      if (!btn || !state.active) return;
      const ms = Number(btn.dataset.jumpMs);
      const idx = state.active.cues.findIndex((c) => c.a === ms);
      if (idx >= 0) jumpToCue(idx);
    });
    $("flashcardBox").addEventListener("click", () => {
      if (!currentFlashcard()) return;
      state.fcFlipped = !state.fcFlipped;
      renderFlashcard();
    });
    $("fcJumpBtn").addEventListener("click", () => {
      if (!state.active) return;
      const ms = Number($("fcJumpBtn").dataset.jumpMs || 0);
      const idx = state.active.cues.findIndex((c) => c.a === ms);
      if (idx >= 0) jumpToCue(idx);
    });
    $("fcAgainBtn").addEventListener("click", () => {
      if (!currentFlashcard()) return;
      state.fcIndex += 1; state.fcFlipped = false; renderFlashcard();
    });
    $("fcKnowBtn").addEventListener("click", () => {
      const w = currentFlashcard();
      if (!w) return;
      state.fcKnown.add(w.hanzi); state.fcFlipped = false; renderFlashcard();
    });
    $("fcResetBtn").addEventListener("click", () => {
      state.fcKnown.clear(); state.fcIndex = 0; state.fcFlipped = false; renderFlashcard();
    });
  }

  async function init() {
    bindEvents();
    applyUiLanguage();
    await refreshSavedList();
    ensureDict().catch(() => {});
    if ("serviceWorker" in navigator) {
      navigator.serviceWorker.register("sw.js").catch(() => {});
    }
  }

  init();
})();
