(() => {
  "use strict";

  const I18N = {
    es: {
      docTitle: "Chino TV · Aprendé mandarín mirando tus videos",
      navHow: "Cómo funciona",
      navFaq: "Preguntas",
      eyebrow: "Gratis · Windows, celular y TV",
      heroTitle: "Aprendé mandarín mirando tus videos",
      heroLead: "Pegá cualquier enlace de YouTube o mirá películas y series con subtítulos triples (中文 simplificado + Pinyin con colores por tono + Español o Inglés), diccionario HSK al tocar y tarjetas para Anki. Miralo en tu PC, tu celular o tu TV con Stremio.",
      dlBtn: "Descargar para Windows",
      seeSteps: "Cómo funciona",
      winNote: "Para Windows 10 y 11 · 100% gratis",
      demoBadge: "Vista previa · Tocá una palabra",
      demoUnmute: "Escuchar audio",
      demoMute: "Silenciar",
      mFull: "Completo",
      mNoTr: "Sin traducción",
      mNoPy: "Sin pinyin",
      mZh: "Solo chino",
      mPlaceBelow: "Debajo",
      mPlaceOverlay: "Sobre video",
      mColorsOn: "Colores: Sí",
      mColorsOff: "Colores: No",
      stepsTitle: "Empezá en 3 pasos",
      stepsSub: "Se instala una sola vez en tu PC y tus videos quedan siempre en tu equipo.",
      s1Title: "Instalá en tu PC",
      s1Desc: "Descargá Chino TV y abrí el instalador. En unos minutos queda listo el ícono en tu Escritorio.",
      s2Title: "Conectá tu celular",
      s2Desc: "Abrí Chino TV en tu PC, activá el acceso desde el celular y escaneá el código QR.",
      s3Title: "Mirá y estudiá donde quieras",
      s3Desc: "Pegá cualquier enlace de YouTube para verlo con los 3 subtítulos, repasá tarjetas de vocabulario o conectá Stremio en tu TV.",
      featTitle: "Todo lo que incluye",
      f1Title: "Tres subtítulos sincronizados",
      f1Desc: "Chino simplificado, pinyin con colores por tono y traducción en Español o Inglés, debajo o sobre el video.",
      f2Title: "Cualquier video de YouTube en HD",
      f2Desc: "Pegás cualquier enlace desde el celular o la PC. Si el video no trae subtítulos en chino, los genera automáticamente a partir del audio.",
      f3Title: "Diccionario HSK y tarjetas Anki",
      f3Desc: "Tocá cualquier frase para ver el significado y nivel HSK de cada palabra, repasá tarjetas en la app o exportalas a Anki.",
      f4Title: "Compatible con TV (Stremio)",
      f4Desc: "Conectá Stremio en tu tele en un toque para ver películas, series y tus videos con los mismos 3 subtítulos.",
      faqTitle: "Preguntas frecuentes",
      q1: "¿Es gratis?",
      a1: "Sí, 100% gratis y sin suscripciones. Todo funciona directamente desde tu propia computadora.",
      q2: "¿Cómo lo uso desde el celular fuera de casa?",
      a2: "Desde Chino TV en tu PC activás el acceso desde el celular en un clic. Te da un código QR y una clave personal para entrar por Wi-Fi o datos móviles.",
      q3: "¿Mis videos y mi cuenta son privados?",
      a3: "Sí. Todo queda en tu propia PC protegido con tu clave personal, sin subir nada a servidores externos.",
      q4: "¿Mi PC tiene que estar prendida para mirar en el celular o la TV?",
      a4: "Sí, mientras mirás online. Si querés estudiar sin conexión, podés descargar el video, los subtítulos y las tarjetas directamente al celular.",
      q5: "¿Qué hago si Windows muestra un aviso al abrir el instalador?",
      a5: "Como es un proyecto gratuito e independiente, Windows puede mostrar un aviso la primera vez. Tocá «Más información» y luego «Ejecutar de todas formas».",
      footText: "Proyecto gratuito para aprender chino mandarín simplificado.",
    },
    en: {
      docTitle: "Chino TV · Learn Mandarin by watching your videos",
      navHow: "How it works",
      navFaq: "FAQ",
      eyebrow: "Free · Windows, phone & TV",
      heroTitle: "Learn Mandarin by watching your videos",
      heroLead: "Paste any YouTube link or watch movies and shows with triple subtitles (Simplified 中文 + tone-colored Pinyin + English or Spanish), tap-to-lookup HSK dictionary, and Anki flashcards. Watch on your PC, phone, or TV with Stremio.",
      dlBtn: "Download for Windows",
      seeSteps: "How it works",
      winNote: "For Windows 10 & 11 · 100% free",
      demoBadge: "Live preview · Tap any word",
      demoUnmute: "Turn on sound",
      demoMute: "Mute",
      mFull: "Full (3 lines)",
      mNoTr: "No translation",
      mNoPy: "No pinyin",
      mZh: "Chinese only",
      mPlaceBelow: "Below",
      mPlaceOverlay: "On video",
      mColorsOn: "Colors: On",
      mColorsOff: "Colors: Off",
      stepsTitle: "Get started in 3 steps",
      stepsSub: "Install it once on your PC — your videos always stay on your own computer.",
      s1Title: "Install on your PC",
      s1Desc: "Download Chino TV and run the installer. In a few minutes the icon will be ready on your Desktop.",
      s2Title: "Connect your phone",
      s2Desc: "Open Chino TV on your PC, turn on phone access, and scan the QR code.",
      s3Title: "Watch and study anywhere",
      s3Desc: "Paste any YouTube link to watch with triple subtitles, review vocabulary cards, or connect Stremio on your TV.",
      featTitle: "Everything included",
      f1Title: "Triple synced subtitles",
      f1Desc: "Simplified Chinese, tone-colored Pinyin, and English or Spanish translation, below or right over the video.",
      f2Title: "Any YouTube video in HD",
      f2Desc: "Paste any link from your phone or PC. If a video doesn't have Chinese captions, subtitles are generated automatically from the audio.",
      f3Title: "HSK dictionary & Anki cards",
      f3Desc: "Tap any line to see the meaning and HSK level of every word, study flashcards right in the app, or export them to Anki.",
      f4Title: "TV ready (Stremio)",
      f4Desc: "Connect Stremio on your Smart TV with one tap to watch movies, series, and your videos with the same triple subtitles.",
      faqTitle: "Frequently asked questions",
      q1: "Is it free?",
      a1: "Yes, 100% free with no subscriptions. Everything runs directly on your own computer.",
      q2: "How do I use it on my phone away from home?",
      a2: "Turn on phone access in one click from Chino TV on your PC. You get a QR code and a personal passcode to connect over Wi-Fi or mobile data.",
      q3: "Are my videos and account private?",
      a3: "Yes. Everything stays on your own PC protected by your personal passcode, with nothing uploaded to external servers.",
      q4: "Does my PC need to stay on while watching on my phone or TV?",
      a4: "Yes, while streaming. To study offline, you can download the video, subtitles, and flashcards straight to your phone.",
      q5: "What if Windows shows a warning when opening the installer?",
      a5: "Because this is a free independent app, Windows may show a security notice the first time. Click “More info” and then “Run anyway”.",
      footText: "Free project for learning Simplified Mandarin Chinese.",
    },
  };

  // Subtitulos sincronizados al audio real de demo.mp4 (0.0s .. 18.2s)
  const CUES = [
    {
      start: 0.0,
      end: 3.45,
      es: "Ahora son las 7 de la mañana",
      en: "It's 7 in the morning now",
      words: [
        { hz: "现在", py: '<span class="t4">xiàn</span><span class="t4">zài</span>', hsk: "HSK 1", es: "ahora", en: "now" },
        { hz: "是", py: '<span class="t4">shì</span>', hsk: "HSK 1", es: "ser", en: "to be" },
        { hz: "早上", py: '<span class="t3">zǎo</span><span class="t5">shang</span>', hsk: "HSK 2", es: "mañana (temprano)", en: "morning" },
        { hz: "七点", py: '<span class="t1">qī</span> <span class="t3">diǎn</span>', hsk: "HSK 1", es: "las siete", en: "7 o'clock" },
      ],
    },
    {
      start: 3.5,
      end: 6.1,
      es: "Me acabo de levantar",
      en: "I just woke up",
      words: [
        { hz: "我", py: '<span class="t3">wǒ</span>', hsk: "HSK 1", es: "yo", en: "I / me" },
        { hz: "刚", py: '<span class="t1">gāng</span>', hsk: "HSK 3", es: "recién / acabar de", en: "just now" },
        { hz: "起床", py: '<span class="t3">qǐ</span><span class="t2">chuáng</span>', hsk: "HSK 2", es: "levantarse", en: "to get up / wake up" },
      ],
    },
    {
      start: 6.4,
      end: 12.15,
      es: "Primero, hago lo de todos los días",
      en: "First, I do the usual everyday things",
      words: [
        { hz: "首先", py: '<span class="t3">shǒu</span><span class="t1">xiān</span>', hsk: "HSK 4", es: "primero / antes que nada", en: "first of all" },
        { hz: "，", punct: true },
        { hz: "还是", py: '<span class="t2">hái</span><span class="t4">shì</span>', hsk: "HSK 2", es: "como siempre / todavía", en: "still / as usual" },
        { hz: "做", py: '<span class="t4">zuò</span>', hsk: "HSK 1", es: "hacer", en: "to do" },
        { hz: "那些", py: '<span class="t4">nà</span><span class="t1">xiē</span>', hsk: "HSK 1", es: "esas / aquellos", en: "those" },
        { hz: "每天", py: '<span class="t3">měi</span><span class="t1">tiān</span>', hsk: "HSK 2", es: "todos los días", en: "every day" },
        { hz: "必须", py: '<span class="t4">bì</span><span class="t1">xū</span>', hsk: "HSK 3", es: "tener que / deber", en: "must / have to" },
        { hz: "做", py: '<span class="t4">zuò</span>', hsk: "HSK 1", es: "hacer", en: "to do" },
        { hz: "的", py: '<span class="t5">de</span>', hsk: "HSK 1", es: "(partícula)", en: "(modifier particle)" },
        { hz: "事", py: '<span class="t4">shì</span>', hsk: "HSK 1", es: "cosas / asuntos", en: "things / matters" },
      ],
    },
    {
      start: 12.2,
      end: 13.95,
      es: "Lavarme los dientes",
      en: "Brush my teeth",
      words: [
        { hz: "刷牙", py: '<span class="t1">shuā</span><span class="t2">yá</span>', hsk: "HSK 3", es: "lavarse los dientes", en: "to brush teeth" },
      ],
    },
    {
      start: 14.0,
      end: 15.45,
      es: "Lavarme la cara",
      en: "Wash my face",
      words: [
        { hz: "洗脸", py: '<span class="t3">xǐ</span><span class="t3">liǎn</span>', hsk: "HSK 2", es: "lavarse la cara", en: "to wash one's face" },
      ],
    },
    {
      start: 15.5,
      end: 18.3,
      es: "Y después maquillarme",
      en: "And then put on makeup",
      words: [
        { hz: "然后", py: '<span class="t2">rán</span><span class="t4">hòu</span>', hsk: "HSK 3", es: "después / luego", en: "and then" },
        { hz: "化妆", py: '<span class="t4">huà</span><span class="t1">zhuāng</span>', hsk: "HSK 5", es: "maquillarse", en: "to put on makeup" },
      ],
    },
  ];

  let lang = "es";
  let mode = "full";
  let colors = true;
  let placement = "overlay";
  let activeCueIdx = 0;
  let wasPlayingBeforeLookup = false;

  const $ = (id) => document.getElementById(id);

  function cueForTime(sec) {
    for (let i = 0; i < CUES.length; i++) {
      if (sec >= CUES[i].start && sec <= CUES[i].end) return i;
    }
    return -1;
  }

  function renderCueMarkup(cue) {
    const zhHtml = cue
      ? cue.words
          .map((w, i) => (w.punct ? w.hz : `<span class="demo-word" data-w="${i}">${w.hz}</span>`))
          .join("")
      : "";
    const showPy = mode === "full" || mode === "notr";
    const showTr = mode === "full" || mode === "nopy";
    const pyHtml = cue && showPy ? cue.words.filter((w) => !w.punct).map((w) => w.py).join(" ") : "";
    const trText = cue && showTr ? cue[lang] : "";
    return { zhHtml, pyHtml, trText };
  }

  function renderDemo(force) {
    const cue = activeCueIdx >= 0 ? CUES[activeCueIdx] : null;
    const { zhHtml, pyHtml, trText } = renderCueMarkup(cue);

    const ov = $("demoOverlay");
    const below = $("demoBelowStage");
    const isOverlay = placement === "overlay";
    ov.style.display = isOverlay ? "block" : "none";
    below.style.display = isOverlay ? "none" : "flex";

    ov.classList.toggle("empty", !cue);
    ov.classList.toggle("no-colors", !colors);
    below.classList.toggle("no-colors", !colors);

    $("demoZh").innerHTML = zhHtml;
    $("demoPy").innerHTML = pyHtml;
    $("demoTr").textContent = trText;

    $("demoBelowZh").innerHTML = zhHtml || "···";
    $("demoBelowPy").innerHTML = pyHtml;
    $("demoBelowTr").textContent = trText;

    $("demoColorsBtn").textContent = I18N[lang][colors ? "mColorsOn" : "mColorsOff"];
    $("demoPlaceBtn").textContent = I18N[lang][isOverlay ? "mPlaceBelow" : "mPlaceOverlay"];
    if (force) {
      $("demoLookup").style.display = "none";
    }
  }

  function syncVideoControls() {
    const vid = $("demoVideo");
    const muted = vid.muted;
    const btn = $("demoMuteBtn");
    btn.classList.toggle("demo-fab-cta", muted);
    btn.innerHTML = `${muted ? "🔊" : "🔇"} <span>${I18N[lang][muted ? "demoUnmute" : "demoMute"]}</span>`;
    $("demoPlayBtn").textContent = vid.paused ? "▶" : "⏸";
  }

  function applyLang() {
    document.documentElement.lang = lang;
    document.title = I18N[lang].docTitle;
    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const k = el.dataset.i18n;
      if (I18N[lang][k]) el.textContent = I18N[lang][k];
    });
    document.querySelectorAll("#langToggle button").forEach((b) => {
      b.classList.toggle("active", b.dataset.lang === lang);
    });
    syncVideoControls();
    renderDemo(true);
  }

  function onWordClick(e) {
    const wEl = e.target.closest("[data-w]");
    if (!wEl || activeCueIdx < 0) return;
    const w = CUES[activeCueIdx].words[Number(wEl.dataset.w)];
    if (!w || w.punct) return;

    const vid = $("demoVideo");
    if (!vid.paused) {
      wasPlayingBeforeLookup = true;
      vid.pause();
      syncVideoControls();
    }

    document.querySelectorAll(".demo-word").forEach((el) => el.classList.toggle("active", el === wEl));
    const box = $("demoLookup");
    box.style.display = "flex";
    box.innerHTML = `
      <div>
        <strong style="font-size:1.15rem; margin-right:8px;">${w.hz}</strong>
        <span>${w.py}</span>
        <span style="margin-left:10px; color:#e5eefc;">${lang === "en" ? w.en : w.es}</span>
      </div>
      <div class="demo-lookup-right">
        <span class="hsk-pill">${w.hsk}</span>
        <button type="button" class="demo-lookup-close" id="demoLookupClose" aria-label="Close">✕</button>
      </div>
    `;
    $("demoLookupClose").addEventListener("click", () => {
      box.style.display = "none";
      document.querySelectorAll(".demo-word.active").forEach((el) => el.classList.remove("active"));
      if (wasPlayingBeforeLookup) {
        wasPlayingBeforeLookup = false;
        vid.play().catch(() => {});
        syncVideoControls();
      }
    });
  }

  const video = $("demoVideo");
  function updateSync() {
    const dur = video.duration || 18.2;
    const pct = Math.min(100, Math.max(0, (video.currentTime / dur) * 100));
    $("demoProgressFill").style.width = `${pct}%`;
    const idx = cueForTime(video.currentTime);
    if (idx !== activeCueIdx) {
      activeCueIdx = idx;
      renderDemo(false);
    }
  }
  video.addEventListener("timeupdate", updateSync);
  video.addEventListener("seeked", updateSync);
  video.addEventListener("play", syncVideoControls);
  video.addEventListener("pause", syncVideoControls);

  video.addEventListener("click", () => {
    if (video.muted) {
      video.muted = false;
      if (video.paused) video.play().catch(() => {});
    } else if (video.paused) {
      video.play().catch(() => {});
    } else {
      video.pause();
    }
    syncVideoControls();
  });

  $("demoMuteBtn").addEventListener("click", () => {
    video.muted = !video.muted;
    if (!video.muted && video.paused) {
      video.play().catch(() => {});
    }
    syncVideoControls();
  });

  $("demoPlayBtn").addEventListener("click", () => {
    if (video.paused) video.play().catch(() => {});
    else video.pause();
    syncVideoControls();
  });

  $("demoProgressTrack").addEventListener("click", (e) => {
    const rect = e.currentTarget.getBoundingClientRect();
    const frac = Math.min(1, Math.max(0, (e.clientX - rect.left) / rect.width));
    const dur = video.duration || 18.2;
    video.currentTime = frac * dur;
    updateSync();
  });

  $("langToggle").addEventListener("click", (e) => {
    const btn = e.target.closest("[data-lang]");
    if (!btn) return;
    lang = btn.dataset.lang;
    applyLang();
  });

  $("demoModes").addEventListener("click", (e) => {
    const btn = e.target.closest("[data-mode]");
    if (!btn) return;
    mode = btn.dataset.mode;
    document.querySelectorAll("#demoModes button").forEach((b) => b.classList.toggle("active", b === btn));
    renderDemo(false);
  });

  $("demoColorsBtn").addEventListener("click", () => {
    colors = !colors;
    renderDemo(false);
  });

  $("demoPlaceBtn").addEventListener("click", () => {
    placement = placement === "overlay" ? "below" : "overlay";
    renderDemo(false);
  });

  $("demoZh").addEventListener("click", onWordClick);
  $("demoBelowZh").addEventListener("click", onWordClick);

  applyLang();
  video.play().catch(() => {});
})();
