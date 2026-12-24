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
      demoBadge: "Vista previa interactiva · Tocá una palabra",
      demoHint: "Probá cambiar de modo o idioma abajo",
      mFull: "Completo",
      mNoTr: "Sin traducción",
      mNoPy: "Sin pinyin",
      mZh: "Solo chino",
      mColorsOn: "Colores: Sí",
      mColorsOff: "Colores: No",
      mNext: "Otra frase ↻",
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
      demoBadge: "Interactive preview · Tap any Chinese word",
      demoHint: "Try switching modes or language below",
      mFull: "Full (3 lines)",
      mNoTr: "No translation",
      mNoPy: "No pinyin",
      mZh: "Chinese only",
      mColorsOn: "Colors: On",
      mColorsOff: "Colors: Off",
      mNext: "Next line ↻",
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

  const SAMPLES = [
    {
      es: "Vamos a Pekín mañana",
      en: "Let's go to Beijing tomorrow",
      words: [
        { hz: "我们", py: '<span class="t3">wǒ</span><span class="t5">men</span>', hsk: "HSK 1", es: "nosotros", en: "we / us" },
        { hz: "明天", py: '<span class="t2">míng</span><span class="t1">tiān</span>', hsk: "HSK 1", es: "mañana", en: "tomorrow" },
        { hz: "去", py: '<span class="t4">qù</span>', hsk: "HSK 1", es: "ir", en: "to go" },
        { hz: "北京", py: '<span class="t3">Běi</span><span class="t1">jīng</span>', hsk: "HSK 1", es: "Pekín", en: "Beijing" },
        { hz: "吧", py: '<span class="t5">ba</span>', hsk: "HSK 2", es: "(sugerencia)", en: "(suggestion particle)" },
      ],
    },
    {
      es: "Hoy el clima está muy bueno",
      en: "The weather is really nice today",
      words: [
        { hz: "今天", py: '<span class="t1">jīn</span><span class="t1">tiān</span>', hsk: "HSK 1", es: "hoy", en: "today" },
        { hz: "天气", py: '<span class="t1">tiān</span><span class="t4">qì</span>', hsk: "HSK 1", es: "clima / tiempo", en: "weather" },
        { hz: "很", py: '<span class="t3">hěn</span>', hsk: "HSK 1", es: "muy", en: "very" },
        { hz: "好", py: '<span class="t3">hǎo</span>', hsk: "HSK 1", es: "bueno / bien", en: "good / well" },
      ],
    },
  ];

  let lang = "es";
  let mode = "full";
  let colors = true;
  let sampleIdx = 0;

  const $ = (id) => document.getElementById(id);

  function renderDemo() {
    const s = SAMPLES[sampleIdx];
    const zhEl = $("demoZh");
    zhEl.innerHTML = s.words.map((w, i) => `<span class="demo-word" data-w="${i}">${w.hz}</span>`).join("");
    const showPy = mode === "full" || mode === "notr";
    const showTr = mode === "full" || mode === "nopy";
    $("demoPy").innerHTML = showPy ? s.words.map((w) => w.py).join(" ") : "";
    $("demoTr").textContent = showTr ? s[lang] : "";
    $("demoOverlay").classList.toggle("no-colors", !colors);
    $("demoColorsBtn").textContent = I18N[lang][colors ? "mColorsOn" : "mColorsOff"];
    $("demoLookup").style.display = "none";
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
    renderDemo();
  }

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
    renderDemo();
  });

  $("demoColorsBtn").addEventListener("click", () => {
    colors = !colors;
    renderDemo();
  });

  $("demoNextBtn").addEventListener("click", () => {
    sampleIdx = (sampleIdx + 1) % SAMPLES.length;
    renderDemo();
  });

  $("demoZh").addEventListener("click", (e) => {
    const wEl = e.target.closest("[data-w]");
    if (!wEl) return;
    const w = SAMPLES[sampleIdx].words[Number(wEl.dataset.w)];
    document.querySelectorAll(".demo-word").forEach((el) => el.classList.toggle("active", el === wEl));
    const box = $("demoLookup");
    box.style.display = "flex";
    box.innerHTML = `
      <div>
        <strong style="font-size:1.15rem; margin-right:8px;">${w.hz}</strong>
        <span>${w.py}</span>
        <span style="margin-left:10px; color:#e5eefc;">${lang === "en" ? w.en : w.es}</span>
      </div>
      <span class="hsk-pill">${w.hsk}</span>
    `;
  });

  applyLang();
})();
