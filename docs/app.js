(() => {
  "use strict";

  const I18N = {
    es: {
      docTitle: "Chino TV · Aprendé mandarín mirando tus videos",
      navHow: "Cómo funciona",
      navFaq: "Preguntas",
      eyebrow: "Gratis · Código abierto · Corre en tu propia PC",
      heroTitle: "Aprendé mandarín mirando tus videos",
      heroLead: "Pegá cualquier enlace de YouTube o mirá películas y series con subtítulos triples (中文 simplificado + Pinyin con colores por tono + Español o Inglés), diccionario HSK al tocar y tarjetas Anki. Desde tu PC, tu celular (4G/Wi-Fi, sin Tailscale) o tu TV con Stremio.",
      dlBtn: "Descargar instalador para Windows (Gratis)",
      seeSteps: "Ver los 3 pasos",
      winNote: "Un solo archivo (Chino-TV-Setup.exe · ~1 MB) · Windows 10/11 · Sin descomprimir nada · Si Windows muestra SmartScreen la primera vez: «Más información → Ejecutar de todas formas».",
      demoBadge: "Vista previa interactiva · Tocá una palabra",
      demoHint: "Probá cambiar de modo o idioma abajo",
      mFull: "Completo",
      mNoTr: "Sin traducción",
      mNoPy: "Sin pinyin",
      mZh: "Solo chino",
      mColorsOn: "Colores: Sí",
      mColorsOff: "Colores: No",
      mNext: "Otra frase ↻",
      stepsTitle: "Cómo funciona en 3 pasos simples",
      stepsSub: "Cada persona lo instala una sola vez en su propia PC. Tu cuenta de Google y tus videos quedan siempre en tu equipo.",
      s1Title: "Bajá y abrí el instalador",
      s1Desc: "Hacé doble clic en Chino-TV-Setup.exe y tocá «Instalar Chino TV». Sin descomprimir archivos ni tocar consolas: configura todo solo y crea el ícono de Chino TV en tu Escritorio.",
      s2Title: "Abrí el Panel y escaneá el QR",
      s2Desc: "Abrí Chino TV en tu Escritorio, elegí tu navegador para YouTube (ej. Firefox), tocá «Activar acceso remoto» (te genera una clave personal) y escaneá el código QR con tu celular.",
      s3Title: "Mirá en tu celu, PC o TV",
      s3Desc: "Pegá cualquier enlace de YouTube desde tu celular (anda con 4G/5G o Wi-Fi, sin Tailscale). Estudiá ahí mismo con los 3 subtítulos, descargá mazos .apkg para Anki o conectá Stremio en tu TV.",
      featTitle: "Todo lo que trae adentro",
      f1Title: "Tres subtítulos sincronizados",
      f1Desc: "Chino simplificado + pinyin separado por palabras con colores por tono (estilo Pleco) + traducción en Español o Inglés, debajo o sobre el video.",
      f2Title: "Cualquier video de YouTube en HD",
      f2Desc: "Pegás cualquier enlace desde el celular o la PC. Si el video no trae subtítulos en chino, tu propia PC transcribe el audio con Whisper.",
      f3Title: "Diccionario HSK y tarjetas Anki",
      f3Desc: "Tocá cualquier frase para ver cada palabra con nivel HSK, repasá tarjetas directo en la web o bajá el mazo listo (.apkg) para Anki y AnkiDroid.",
      f4Title: "Compatible con TV (Stremio)",
      f4Desc: "Desde el mismo Panel podés conectar Stremio en tu tele en un toque para ver películas, series y tus videos con los mismos 3 subtítulos.",
      faqTitle: "Preguntas frecuentes",
      q1: "¿Es realmente gratis? ¿Necesito crear cuentas pagas?",
      a1: "Sí, 100% gratis. Todo corre en tu propia PC usando herramientas libres (yt-dlp, Whisper, Argos Translate y Cloudflare Tunnel rápido sin cuentas).",
      q2: "¿Necesito instalar Tailscale o abrir puertos del router?",
      a2: "No. El Panel de Control incluye un botón de «Activar acceso remoto» que abre un enlace HTTPS seguro protegido con tu clave personal para que entres desde tu celular por 4G/5G o cualquier Wi-Fi.",
      q3: "¿Comparto mi cuenta de Google o mis videos con alguien?",
      a3: "Nunca. Cada persona corre Chino TV en su propia PC, con su propia conexión y su propia clave personal. Nada pasa por servidores de terceros.",
      q4: "¿Tiene que quedar prendida mi PC mientras miro en el celular o la TV?",
      a4: "Sí, igual que Plex: tu PC es tu servidor personal. También podés descargar el video (.mp4), los subtítulos (.srt) y las tarjetas (.apkg) al celular para usarlos sin conexión.",
      footText: "Proyecto libre para aprender chino mandarín simplificado.",
    },
    en: {
      docTitle: "Chino TV · Learn Mandarin by watching your videos",
      navHow: "How it works",
      navFaq: "FAQ",
      eyebrow: "Free · Open source · Runs on your own PC",
      heroTitle: "Learn Mandarin by watching your videos",
      heroLead: "Paste any YouTube link or watch movies and shows with triple subtitles (Simplified 中文 + tone-colored Pinyin + English or Spanish), tap-to-lookup HSK dictionary and Anki decks. On PC, phone (4G/Wi-Fi, no Tailscale) or TV with Stremio.",
      dlBtn: "Download Windows Installer (Free)",
      seeSteps: "See the 3 steps",
      winNote: "Single installer (Chino-TV-Setup.exe · ~1 MB) · Windows 10/11 · Nothing to unzip · On first run Windows SmartScreen may ask: “More info → Run anyway”.",
      demoBadge: "Interactive preview · Tap any Chinese word",
      demoHint: "Try switching modes or language below",
      mFull: "Full (3 lines)",
      mNoTr: "No translation",
      mNoPy: "No pinyin",
      mZh: "Chinese only",
      mColorsOn: "Colors: On",
      mColorsOff: "Colors: Off",
      mNext: "Next line ↻",
      stepsTitle: "How it works in 3 simple steps",
      stepsSub: "Everyone installs it once on their own PC. Your Google account and your videos always stay on your own computer.",
      s1Title: "Download & run the installer",
      s1Desc: "Double-click Chino-TV-Setup.exe and click “Install Chino TV”. No unzipping or terminal needed: it sets everything up automatically and creates the Chino TV icon on your Desktop.",
      s2Title: "Open the Panel & scan the QR",
      s2Desc: "Open Chino TV from your Desktop, pick your YouTube browser (e.g. Firefox), click “Enable remote access” (creates your personal key) and scan the QR code with your phone.",
      s3Title: "Watch on phone, PC or TV",
      s3Desc: "Paste any YouTube link from your phone (works over 4G/5G or Wi-Fi, no Tailscale). Study right in the web player, export .apkg Anki decks, or connect Stremio on your TV.",
      featTitle: "Everything included",
      f1Title: "Triple synced subtitles",
      f1Desc: "Simplified Chinese + word-segmented tone-colored Pinyin (Pleco colors) + English or Spanish translation, below or right over the video.",
      f2Title: "Any YouTube video in HD",
      f2Desc: "Paste any link from your phone or PC. If a video has no Chinese captions, your own PC transcribes the audio locally with Whisper.",
      f3Title: "HSK dictionary & Anki decks",
      f3Desc: "Tap any line to inspect every word with its HSK level, study interactive flashcards in the browser, or download ready-to-import .apkg decks for Anki / AnkiDroid.",
      f4Title: "TV ready (Stremio)",
      f4Desc: "Connect Stremio on your Smart TV with one tap from the Control Panel to watch movies, series and your videos with the exact same triple subtitles.",
      faqTitle: "Frequently asked questions",
      q1: "Is it really free? Do I need paid accounts?",
      a1: "Yes, 100% free. Everything runs on your own PC using free open tools (yt-dlp, Whisper, Argos Translate and zero-account Cloudflare Quick Tunnel).",
      q2: "Do I need Tailscale or router port forwarding?",
      a2: "No. The Control Panel has a one-click remote access button that opens a secure HTTPS link protected by your personal key so you can connect from 4G/5G or any Wi-Fi.",
      q3: "Do I share my Google account or videos with anyone?",
      a3: "Never. Every person runs Chino TV on their own PC with their own internet connection and personal key. Nothing goes through third-party servers.",
      q4: "Does my PC need to stay on while watching on my phone or TV?",
      a4: "Yes, just like Plex: your PC acts as your personal server. You can also download the MP4, .srt subtitles and .apkg flashcards to your phone for offline use.",
      footText: "Free open project for learning Simplified Mandarin Chinese.",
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
