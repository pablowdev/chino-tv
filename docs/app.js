(() => {
  "use strict";

  const I18N = {
    es: {
      docTitle: "Zimu Subtitler · Aprendé mandarín mirando tus videos",
      navHow: "Cómo funciona",
      navFaq: "Preguntas",
      eyebrow: "Gratis · Windows, celular y TV",
      heroTitle: "Aprendé mandarín mirando tus videos",
      heroLead: "Pegá cualquier enlace de YouTube o Bilibili, o mirá películas y series con subtítulos triples (中文 simplificado + Pinyin con colores por tono + Español o Inglés), diccionario HSK al tocar y tarjetas para Anki. Miralo en tu PC, tu celular o tu TV con Stremio.",
      dlBtn: "Descargar para Windows",
      dlAndroidBtn: "Descargar para Android",
      winNote: "Para Windows 10/11 y Android · 100% gratis",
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
      s1Title: "Instalá en tu PC o Android",
      s1Desc: "Descargá Zimu Subtitler para Windows o instalá la app en tu celular Android. En pocos minutos queda listo.",
      s2Title: "Agregá cualquier video",
      s2Desc: "Pegá un enlace de YouTube o Bilibili, o tocá Compartir → Zimu Subtitler. Si usás PC y celular, sincronizalos en un toque con el código QR.",
      s3Title: "Mirá y estudiá donde quieras",
      s3Desc: "Estudiá con los 3 subtítulos sincronizados, diccionario HSK al tocar, tarjetas de repaso, modo sin conexión o Stremio en tu TV.",
      featTitle: "Todo lo que incluye",
      f1Title: "Tres subtítulos sincronizados",
      f1Desc: "Chino simplificado, pinyin con colores por tono y traducción en Español o Inglés, debajo o sobre el video.",
      f2Title: "Videos de YouTube y Bilibili en HD",
      f2Desc: "Pegás cualquier enlace desde el celular o la PC. Si el video no trae subtítulos en chino, los genera automáticamente a partir del audio.",
      f3Title: "Diccionario HSK y tarjetas Anki",
      f3Desc: "Tocá cualquier frase para ver el significado y nivel HSK de cada palabra, repasá tarjetas en la app o exportalas a Anki.",
      f4Title: "Compatible con TV (Stremio)",
      f4Desc: "Conectá Stremio en tu tele en un toque para ver películas, series y tus videos con los mismos 3 subtítulos.",
      f5Title: "Traducción con inteligencia artificial",
      f5Desc: "Cuando no hay subtítulos hechos por personas, los traduce una inteligencia artificial que tiene en cuenta toda la conversación, no cada frase suelta. Funciona en tu propia PC, gratis.",
      f6Title: "Películas y series con el subtítulo a tiempo",
      f6Desc: "¿El subtítulo va atrasado, o no hay en tu idioma? Zimu Subtitler escucha un poco del video y lo acomoda. Si no existe, lo traduce o lo escribe. Sirve para cualquier película o serie de Stremio, en español o inglés.",
      faqTitle: "Preguntas frecuentes",
      q9: "¿Cómo pongo a tiempo el subtítulo de una película?",
      a9: "En Stremio, entrá en Subtítulos, después en Español, y elegí «Zimu Subtitler». Tu PC escucha un poco del video y lo acomoda: en un minuto, más o menos, volvé a elegirlo. La PC tiene que estar prendida y en la misma conexión que tu tele. Si usás RealDebrid, conectalo antes desde la ventana de Zimu Subtitler. Si tu PC no puede escuchar el video, elige el subtítulo que coincide con la mayoría.",
      q8: "¿Cómo se hacen las traducciones?",
      a8: "Si ya hay subtítulos hechos por personas, se usan esos. El resto lo traduce una inteligencia artificial en tu PC: es gratis y no manda nada a internet. Se baja sola la primera vez (de 1,3 a 5,4 GB, según tu PC) y necesita al menos 8 GB de memoria. Mientras no está lista, o en una PC con menos memoria, se usa una traducción más simple. Como toda traducción automática, puede tener errores.",
      q1: "¿Es gratis?",
      a1: "Sí, 100% gratis y sin suscripciones. Todo funciona directamente desde tu propia computadora.",
      q2: "¿Cómo lo uso desde el celular fuera de casa?",
      a2: "Desde Zimu Subtitler en tu PC activás el acceso desde el celular en un clic. Te da un código QR y una clave personal para entrar por Wi-Fi o datos móviles.",
      q3: "¿Mis videos y mi cuenta son privados?",
      a3: "Sí. Todo queda en tu propia PC protegido con tu clave personal, sin subir nada a servidores externos.",
      q4: "¿Mi PC tiene que estar prendida para mirar en el celular o la TV?",
      a4: "Sí, mientras mirás online. Si querés estudiar sin conexión, podés descargar el video, los subtítulos y las tarjetas directamente al celular.",
      q6: "¿Puedo usar Zimu Subtitler solo en Android sin computadora?",
      a6: "Sí. Instalás la app de Android, pegás cualquier enlace de YouTube y trae los subtítulos triples, el diccionario HSK y las tarjetas directo en tu teléfono. Si además tenés Zimu Subtitler en tu PC, se sincronizan entre sí escaneando el código QR.",
      q7: "¿Tengo que bajar cada versión nueva?",
      a7: "No. Zimu Subtitler se actualiza sola en Windows y en Android. En Android, la primera vez te pide permiso.",
      q5: "¿Qué hago si Windows muestra un aviso al abrir el instalador?",
      a5: "Como es un proyecto gratuito e independiente, Windows puede mostrar un aviso la primera vez. Tocá «Más información» y luego «Ejecutar de todas formas».",
      footText: "Proyecto gratuito para aprender chino mandarín simplificado.",
    },
    en: {
      docTitle: "Zimu Subtitler · Learn Mandarin by watching your videos",
      navHow: "How it works",
      navFaq: "FAQ",
      eyebrow: "Free · Windows, phone & TV",
      heroTitle: "Learn Mandarin by watching your videos",
      heroLead: "Paste any YouTube or Bilibili link, or watch movies and shows with triple subtitles (Simplified 中文 + tone-colored Pinyin + English or Spanish), tap-to-lookup HSK dictionary, and Anki flashcards. Watch on your PC, phone, or TV with Stremio.",
      dlBtn: "Download for Windows",
      dlAndroidBtn: "Download for Android",
      winNote: "For Windows 10/11 & Android · 100% free",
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
      s1Title: "Install on PC or Android",
      s1Desc: "Download Zimu Subtitler for Windows or install the Android app on your phone. Ready in just a few minutes.",
      s2Title: "Add any video",
      s2Desc: "Paste a YouTube or Bilibili link, or tap Share → Zimu Subtitler. If you use both PC and phone, sync them in one tap with the QR code.",
      s3Title: "Watch and study anywhere",
      s3Desc: "Study with triple synced subtitles, tap-to-lookup HSK dictionary, flashcards, offline mode, or Stremio on your TV.",
      featTitle: "Everything included",
      f1Title: "Triple synced subtitles",
      f1Desc: "Simplified Chinese, tone-colored Pinyin, and English or Spanish translation, below or right over the video.",
      f2Title: "YouTube and Bilibili videos in HD",
      f2Desc: "Paste any link from your phone or PC. If a video doesn't have Chinese captions, subtitles are generated automatically from the audio.",
      f3Title: "HSK dictionary & Anki cards",
      f3Desc: "Tap any line to see the meaning and HSK level of every word, study flashcards right in the app, or export them to Anki.",
      f4Title: "TV ready (Stremio)",
      f4Desc: "Connect Stremio on your Smart TV with one tap to watch movies, series, and your videos with the same triple subtitles.",
      f5Title: "AI translation",
      f5Desc: "When there are no human-made subtitles, an AI translates them with the whole conversation in mind, not one line at a time. It runs on your own PC, for free.",
      f6Title: "Movies and series with subtitles on time",
      f6Desc: "Subtitles out of sync, or none in your language? Zimu Subtitler listens to a bit of the video and puts them on time. If there are none, it translates or writes them. Works with any movie or series in Stremio, in Spanish or English.",
      faqTitle: "Frequently asked questions",
      q9: "How do I put a movie's subtitles on time?",
      a9: "In Stremio, open Subtitles, then your language (Spanish or English), and choose “Zimu Subtitler”. Your PC listens to a bit of the video and fixes the timing: choose it again after about a minute. Your PC must be on and share your TV's internet connection. If you use RealDebrid, connect it first from the Zimu Subtitler window. If your PC can't listen to the video, it picks the subtitle that matches most of the others.",
      q8: "How are the translations made?",
      a8: "If human-made subtitles already exist, those are used. An AI on your PC translates the rest: it's free and nothing is sent online. It downloads by itself the first time (1.3 to 5.4 GB, depending on your PC) and needs at least 8 GB of memory. Until it's ready, or on PCs with less memory, a simpler translation is used. Like any automatic translation, it can make mistakes.",
      q1: "Is it free?",
      a1: "Yes, 100% free with no subscriptions. Everything runs directly on your own computer.",
      q2: "How do I use it on my phone away from home?",
      a2: "Turn on phone access in one click from Zimu Subtitler on your PC. You get a QR code and a personal passcode to connect over Wi-Fi or mobile data.",
      q3: "Are my videos and account private?",
      a3: "Yes. Everything stays on your own PC protected by your personal passcode, with nothing uploaded to external servers.",
      q4: "Does my PC need to stay on while watching on my phone or TV?",
      a4: "Yes, while streaming. To study offline, you can download the video, subtitles, and flashcards straight to your phone.",
      q6: "Can I use Zimu Subtitler on Android without a computer?",
      a6: "Yes. Install the Android app, paste any YouTube link, and it automatically loads triple subtitles, HSK lookup, and flashcards right on your phone. If you also run Zimu Subtitler on your PC, both stay synced with a quick QR scan.",
      q7: "Do I have to download every new version?",
      a7: "No. Zimu Subtitler updates itself on Windows and Android. On Android, it asks for your permission the first time.",
      q5: "What if Windows shows a warning when opening the installer?",
      a5: "Because this is a free independent app, Windows may show a security notice the first time. Click “More info” and then “Run anyway”.",
      footText: "Free project for learning Simplified Mandarin Chinese.",
    },
  };

  // Subtitulos sincronizados al audio real de demo.mp4 (Chongqing 3D, 0.0s .. 20.2s)
  const CUES = [
    {
      start: 0.0,
      end: 1.85,
      es: "Les voy a mostrar algo",
      en: "Let me show you something",
      words: [
        { hz: "给", py: '<span class="t3">gěi</span>', hsk: "HSK 1", es: "a / para", en: "to / for" },
        { hz: "大家", py: '<span class="t4">dà</span><span class="t1">jiā</span>', hsk: "HSK 2", es: "todos / ustedes", en: "everyone" },
        { hz: "展示", py: '<span class="t3">zhǎn</span><span class="t4">shì</span>', hsk: "HSK 5", es: "mostrar / exhibir", en: "to show / display" },
        { hz: "一下", py: '<span class="t2">yí</span><span class="t4">xià</span>', hsk: "HSK 1", es: "un momento / un poco", en: "for a moment / a bit" },
      ],
    },
    {
      start: 1.9,
      end: 4.75,
      es: "Desde acá parece el primer piso, ¿no?",
      en: "From here it looks just like the 1st floor, right?",
      words: [
        { hz: "你", py: '<span class="t3">nǐ</span>', hsk: "HSK 1", es: "vos / tú", en: "you" },
        { hz: "从", py: '<span class="t2">cóng</span>', hsk: "HSK 2", es: "desde", en: "from" },
        { hz: "这里", py: '<span class="t4">zhè</span><span class="t3">lǐ</span>', hsk: "HSK 1", es: "acá / aquí", en: "here" },
        { hz: "看", py: '<span class="t4">kàn</span>', hsk: "HSK 1", es: "mirar / ver", en: "to look / see" },
        { hz: "，", punct: true },
        { hz: "这", py: '<span class="t4">zhè</span>', hsk: "HSK 1", es: "esto", en: "this" },
        { hz: "完全", py: '<span class="t2">wán</span><span class="t2">quán</span>', hsk: "HSK 4", es: "totalmente / por completo", en: "completely" },
        { hz: "是", py: '<span class="t4">shì</span>', hsk: "HSK 1", es: "ser", en: "to be" },
        { hz: "一楼", py: '<span class="t1">yī</span><span class="t2">lóu</span>', hsk: "HSK 2", es: "primer piso / planta baja", en: "first floor / ground floor" },
        { hz: "对不对", py: '<span class="t4">duì</span><span class="t5">bu</span><span class="t4">duì</span>', hsk: "HSK 1", es: "¿verdad? / ¿no?", en: "right? / isn't it?" },
        { hz: "？", punct: true },
      ],
    },
    {
      start: 4.8,
      end: 7.9,
      es: "Todos estos rascacielos suben desde acá",
      en: "All these skyscrapers rise right up from here",
      words: [
        { hz: "这么", py: '<span class="t4">zhè</span><span class="t5">me</span>', hsk: "HSK 2", es: "tan / así de", en: "so / this much" },
        { hz: "多", py: '<span class="t1">duō</span>', hsk: "HSK 1", es: "muchos", en: "many" },
        { hz: "高楼", py: '<span class="t1">gāo</span><span class="t2">lóu</span>', hsk: "HSK 3", es: "edificio alto / rascacielos", en: "high-rise / skyscraper" },
        { hz: "都", py: '<span class="t1">dōu</span>', hsk: "HSK 1", es: "todos", en: "all" },
        { hz: "是", py: '<span class="t4">shì</span>', hsk: "HSK 1", es: "ser", en: "to be" },
        { hz: "从", py: '<span class="t2">cóng</span>', hsk: "HSK 2", es: "desde", en: "from" },
        { hz: "这里", py: '<span class="t4">zhè</span><span class="t3">lǐ</span>', hsk: "HSK 1", es: "acá / aquí", en: "here" },
        { hz: "拔地而起", py: '<span class="t2">bá</span><span class="t4">dì</span><span class="t2">ér</span><span class="t3">qǐ</span>', hsk: "HSK 6", es: "alzarse desde el suelo", en: "rise straight from the ground" },
        { hz: "的", py: '<span class="t5">de</span>', hsk: "HSK 1", es: "(partícula)", en: "(emphasis particle)" },
      ],
    },
    {
      start: 7.95,
      end: 10.65,
      es: "Pero lo más increíble es girar hacia acá, vení",
      en: "But the most amazing part is turning over here, come",
      words: [
        { hz: "但是", py: '<span class="t4">dàn</span><span class="t4">shì</span>', hsk: "HSK 2", es: "pero", en: "but" },
        { hz: "最", py: '<span class="t4">zuì</span>', hsk: "HSK 2", es: "el más", en: "most" },
        { hz: "神奇", py: '<span class="t2">shén</span><span class="t2">qí</span>', hsk: "HSK 5", es: "increíble / mágico", en: "amazing / magical" },
        { hz: "的", py: '<span class="t5">de</span>', hsk: "HSK 1", es: "lo (que)", en: "(nominalizer)" },
        { hz: "是", py: '<span class="t4">shì</span>', hsk: "HSK 1", es: "es", en: "is" },
        { hz: "往", py: '<span class="t3">wǎng</span>', hsk: "HSK 2", es: "hacia", en: "towards" },
        { hz: "这边", py: '<span class="t4">zhè</span><span class="t1">biān</span>', hsk: "HSK 2", es: "por acá / este lado", en: "this side / over here" },
        { hz: "转", py: '<span class="t3">zhuǎn</span>', hsk: "HSK 4", es: "girar / doblar", en: "to turn" },
        { hz: "一下", py: '<span class="t2">yí</span><span class="t4">xià</span>', hsk: "HSK 1", es: "un poco", en: "a bit" },
        { hz: "，", punct: true },
        { hz: "来", py: '<span class="t2">lái</span>', hsk: "HSK 1", es: "vení / venir", en: "come" },
      ],
    },
    {
      start: 10.7,
      end: 13.3,
      es: "Vení a mirar acá de cerca",
      en: "Come take a close look right here",
      words: [
        { hz: "到", py: '<span class="t4">dào</span>', hsk: "HSK 2", es: "hasta / llegar a", en: "to / up to" },
        { hz: "这个", py: '<span class="t4">zhè</span><span class="t5">ge</span>', hsk: "HSK 1", es: "este / esto", en: "this" },
        { hz: "跟前", py: '<span class="t1">gēn</span><span class="t2">qián</span>', hsk: "HSK 6", es: "justo enfrente / de cerca", en: "right in front / close up" },
        { hz: "看一看", py: '<span class="t4">kàn</span> <span class="t2">yí</span> <span class="t4">kàn</span>', hsk: "HSK 1", es: "echar un vistazo", en: "take a look" },
      ],
    },
    {
      start: 13.35,
      end: 16.5,
      es: "En realidad acá es el piso 23",
      en: "This is actually the 23rd floor",
      words: [
        { hz: "这里", py: '<span class="t4">zhè</span><span class="t3">lǐ</span>', hsk: "HSK 1", es: "acá / aquí", en: "here" },
        { hz: "其实", py: '<span class="t2">qí</span><span class="t2">shí</span>', hsk: "HSK 3", es: "en realidad / de hecho", en: "actually / in fact" },
        { hz: "是", py: '<span class="t4">shì</span>', hsk: "HSK 1", es: "es", en: "is" },
        { hz: "二十三", py: '<span class="t4">èr</span><span class="t2">shí</span><span class="t1">sān</span>', hsk: "HSK 1", es: "veintitrés (23)", en: "twenty-three (23)" },
        { hz: "层", py: '<span class="t2">céng</span>', hsk: "HSK 3", es: "piso / planta", en: "floor / story" },
      ],
    },
    {
      start: 16.55,
      end: 20.5,
      es: "Mirá lo altos que son los edificios de abajo",
      en: "Look how tall those buildings are below",
      words: [
        { hz: "看", py: '<span class="t4">kàn</span>', hsk: "HSK 1", es: "mirá / mirar", en: "look" },
        { hz: "那个", py: '<span class="t4">nà</span><span class="t5">ge</span>', hsk: "HSK 1", es: "ese / aquel", en: "that" },
        { hz: "下面", py: '<span class="t4">xià</span><span class="t4">miàn</span>', hsk: "HSK 1", es: "abajo", en: "below / underneath" },
        { hz: "楼", py: '<span class="t2">lóu</span>', hsk: "HSK 2", es: "edificio", en: "building" },
        { hz: "有", py: '<span class="t3">yǒu</span>', hsk: "HSK 1", es: "tener (medida)", en: "to be (as tall as)" },
        { hz: "多高", py: '<span class="t1">duō</span> <span class="t1">gāo</span>', hsk: "HSK 2", es: "qué tan alto", en: "how tall / how high" },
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
    const dur = video.duration || 20.2;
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
    const dur = video.duration || 20.2;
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
