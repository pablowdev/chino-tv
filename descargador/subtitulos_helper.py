import json
import os
import re
import threading
from pathlib import Path
from typing import Callable

LogFn = Callable[[str], None]

CUE_SPLIT_RE = re.compile(r"\r?\n\s*\r?\n")
TIMESTAMP_RE = re.compile(r"^\d{2}:\d{2}:\d{2}[,\.]\d{3}\s*-->\s*\d{2}:\d{2}:\d{2}[,\.]\d{3}")
ARGOS_PKG_ROOT = Path.home() / ".local" / "share" / "argos-translate" / "packages"

_MODEL_LOCK = threading.Lock()
_LOADED_MODELS: dict[tuple[str, str], tuple] = {}


def parse_srt(path: Path) -> list[tuple[str, str, str]]:
    """Parse an SRT file into a list of (index, timestamp_line, text)."""
    raw = path.read_text(encoding="utf-8-sig", errors="replace").strip()
    if not raw:
        return []

    cues: list[tuple[str, str, str]] = []
    for block in CUE_SPLIT_RE.split(raw):
        lines = [ln.rstrip() for ln in block.splitlines() if ln.strip() != ""]
        if len(lines) < 2:
            continue
        if TIMESTAMP_RE.match(lines[0]):
            idx = str(len(cues) + 1)
            ts = lines[0]
            text = " ".join(lines[1:]).strip()
        elif len(lines) >= 3 and TIMESTAMP_RE.match(lines[1]):
            idx = lines[0].strip()
            ts = lines[1]
            text = " ".join(lines[2:]).strip()
        else:
            continue
        if text:
            cues.append((idx, ts, text))
    return cues


def write_srt(path: Path, cues: list[tuple[str, str, str]]) -> None:
    parts = []
    for i, (_idx, ts, text) in enumerate(cues, start=1):
        parts.append(f"{i}\n{ts}\n{text}\n")
    path.write_text("\n".join(parts), encoding="utf-8")


def convert_srt_to_zh_hans(src: Path, dst: Path) -> bool:
    import zhconv

    cues = parse_srt(src)
    if not cues:
        return False
    converted = [(idx, ts, zhconv.convert(text, "zh-cn")) for idx, ts, text in cues]
    write_srt(dst, converted)
    return True


def _discover_argos_packages() -> dict[tuple[str, str], Path]:
    pkgs: dict[tuple[str, str], Path] = {}
    if not ARGOS_PKG_ROOT.is_dir():
        return pkgs
    for d in sorted(ARGOS_PKG_ROOT.iterdir()):
        meta = d / "metadata.json"
        if meta.is_file():
            try:
                m = json.loads(meta.read_text(encoding="utf-8"))
                pkgs[(m["from_code"], m["to_code"])] = d
            except Exception:
                continue
    return pkgs


def _load_pair_model(src_lang: str, dst_lang: str):
    key = (src_lang, dst_lang)
    with _MODEL_LOCK:
        if key in _LOADED_MODELS:
            return _LOADED_MODELS[key]

        pkgs = _discover_argos_packages()
        pkg_dir = pkgs.get(key)
        if pkg_dir is None:
            raise FileNotFoundError(
                f"No está instalado el paquete de traducción local {src_lang}->{dst_lang}."
            )

        import ctranslate2

        translator = ctranslate2.Translator(
            str(pkg_dir / "model"),
            device="cpu",
            compute_type="int8",
            intra_threads=max(4, os.cpu_count() or 4),
        )

        spm_file = pkg_dir / "sentencepiece.model"
        bpe_file = pkg_dir / "bpe.model"
        if spm_file.is_file():
            import sentencepiece as spm

            sp = spm.SentencePieceProcessor(model_file=str(spm_file))
            bundle = ("spm", sp, translator)
        elif bpe_file.is_file():
            from argostranslate.tokenizer import BPETokenizer

            tok = BPETokenizer(bpe_file, src_lang, dst_lang)
            bundle = ("bpe", tok, translator)
        else:
            raise FileNotFoundError(f"No se encontró tokenizador en {pkg_dir}")

        _LOADED_MODELS[key] = bundle
        return bundle


def _clean_decoded(text: str, dst_lang: str) -> str:
    text = text.replace("\u2581", " ")
    text = re.sub(r"\s+", " ", text).strip()
    if dst_lang == "zh":
        # Remove unnecessary spaces between Chinese characters
        text = re.sub(r"(?<=[\u4e00-\u9fff])\s+(?=[\u4e00-\u9fff])", "", text)
    return text


def _translate_list_direct(
    texts: list[str],
    src_lang: str,
    dst_lang: str,
    label: str,
    log_cb: LogFn | None = None,
) -> list[str]:
    kind, tokenizer, translator = _load_pair_model(src_lang, dst_lang)
    total = len(texts)
    chunk_size = 256
    outputs: list[str] = []

    for start in range(0, total, chunk_size):
        batch = texts[start : start + chunk_size]
        if kind == "spm":
            tokenized = [tokenizer.encode(t, out_type=str) for t in batch]
        else:
            tokenized = [tokenizer.encode(t) for t in batch]

        results = translator.translate_batch(
            tokenized,
            max_batch_size=64,
            beam_size=1,
            max_decoding_length=160,
        )

        for orig, res in zip(batch, results):
            hyp = res.hypotheses[0] if res.hypotheses else []
            if kind == "spm":
                raw_out = "".join(hyp)
            else:
                raw_out = tokenizer.decode(hyp)
            cleaned = _clean_decoded(raw_out, dst_lang)
            outputs.append(cleaned or orig)

        done = min(start + chunk_size, total)
        if log_cb:
            log_cb(f"[Subtítulos] Traduciendo a {label} ({done}/{total} líneas)...")

    return outputs


def _normalize_lang_code(lang_tag: str) -> str:
    low = (lang_tag or "").lower()
    if low.startswith("zh"):
        return "zh"
    if low.startswith("es"):
        return "es"
    if low.startswith("en"):
        return "en"
    return low.split("-")[0]


def translate_texts_offline(
    texts: list[str],
    src_lang: str,
    dst_lang: str,
    label: str,
    log_cb: LogFn | None = None,
) -> list[str]:
    src = _normalize_lang_code(src_lang)
    dst = _normalize_lang_code(dst_lang)
    if src == dst:
        return list(texts)

    pkgs = _discover_argos_packages()
    if (src, dst) in pkgs:
        return _translate_list_direct(texts, src, dst, label, log_cb=log_cb)

    # Pivot through English (e.g., zh -> en -> es or es -> en -> zh)
    if (src, "en") in pkgs and ("en", dst) in pkgs:
        if log_cb:
            log_cb(f"[Subtítulos] Traduciendo {src} -> en -> {dst} ({label})...")
        mid = _translate_list_direct(texts, src, "en", f"{label} (paso 1/2)", log_cb=log_cb)
        return _translate_list_direct(mid, "en", dst, f"{label} (paso 2/2)", log_cb=log_cb)

    raise RuntimeError(f"No hay modelo local disponible para traducir {src} -> {dst}.")


def translate_srt(
    src: Path,
    dst: Path,
    src_lang: str,
    dst_lang: str,
    label: str,
    log_cb: LogFn | None = None,
) -> bool:
    cues = parse_srt(src)
    if not cues:
        return False

    texts = [c[2] for c in cues]
    translated = translate_texts_offline(texts, src_lang, dst_lang, label, log_cb=log_cb)
    out_cues = [(idx, ts, new_txt) for (idx, ts, _old), new_txt in zip(cues, translated)]
    write_srt(dst, out_cues)
    return True


def _lang_from_srt(srt_path: Path, stem: str) -> str:
    prefix = stem + "."
    name = srt_path.name
    if name.startswith(prefix) and name.endswith(".srt"):
        return name[len(prefix) : -4]
    parts = srt_path.name.rsplit(".", 2)
    return parts[1] if len(parts) == 3 else ""


def ensure_requested_subtitles(
    video_dir: Path,
    video_stem: str,
    want_es: bool,
    want_en: bool,
    want_zh: bool,
    log_cb: LogFn | None = None,
) -> list[str]:
    """Ensure .es.srt, .en.srt, and .zh-Hans.srt exist inside video_dir using local offline models."""
    if not video_dir.is_dir():
        return []

    srt_files = [
        p for p in sorted(video_dir.glob("*.srt"))
        if p.is_file() and p.stat().st_size > 0
    ]
    if not srt_files:
        if log_cb:
            log_cb("[Subtítulos] Este video no tiene subtítulos disponibles en YouTube.")
        return []

    by_lang: dict[str, Path] = {}
    for p in srt_files:
        lang = _lang_from_srt(p, video_stem)
        if lang:
            by_lang[lang] = p

    def find_match(prefixes: tuple[str, ...]) -> tuple[str, Path] | None:
        for lang, p in by_lang.items():
            low = lang.lower()
            for pref in prefixes:
                if low == pref or low.startswith(pref + "-"):
                    return lang, p
        return None

    es_match = find_match(("es",))
    en_match = find_match(("en",))
    zh_hans_match = find_match(("zh-hans", "zh-cn", "zh-sg", "zh"))
    if zh_hans_match is not None and zh_hans_match[0].lower().startswith(("zh-tw", "zh-hant", "zh-hk")):
        zh_hans_match = None
    zh_hant_match = find_match(("zh-tw", "zh-hant", "zh-hk"))

    cleanup_candidates: list[Path] = []

    # 1. Simplified Chinese (instant offline conversion from zh-TW/zh-Hant if available)
    if want_zh and zh_hans_match is None:
        dst_zh = video_dir / f"{video_stem}.zh-Hans.srt"
        if zh_hant_match is not None:
            if log_cb:
                log_cb("[Subtítulos] Convirtiendo chino tradicional -> chino simplificado (local)...")
            try:
                if convert_srt_to_zh_hans(zh_hant_match[1], dst_zh):
                    zh_hans_match = ("zh-Hans", dst_zh)
                    by_lang["zh-Hans"] = dst_zh
                    cleanup_candidates.append(zh_hant_match[1])
            except Exception as exc:
                if log_cb:
                    log_cb(f"[Subtítulos] Error convirtiendo a chino simplificado: {exc}")
        else:
            src_pair = en_match or es_match or (_lang_from_srt(srt_files[0], video_stem), srt_files[0])
            try:
                if translate_srt(src_pair[1], dst_zh, src_pair[0], "zh", "Chino simplificado", log_cb):
                    zh_hans_match = ("zh-Hans", dst_zh)
                    by_lang["zh-Hans"] = dst_zh
            except Exception as exc:
                if log_cb:
                    log_cb(f"[Subtítulos] Error traduciendo a chino simplificado: {exc}")

    # 2. English (generate English BEFORE Spanish when source is Chinese, so Spanish can translate directly from English without doing zh->en twice!)
    if want_en and en_match is None:
        src_pair = zh_hans_match or es_match or zh_hant_match or (_lang_from_srt(srt_files[0], video_stem), srt_files[0])
        dst_en = video_dir / f"{video_stem}.en.srt"
        try:
            if translate_srt(src_pair[1], dst_en, src_pair[0], "en", "Inglés", log_cb):
                en_match = ("en", dst_en)
                by_lang["en"] = dst_en
        except Exception as exc:
            if log_cb:
                log_cb(f"[Subtítulos] Error traduciendo a Inglés: {exc}")

    # 3. Spanish (reuses English directly if available -> 2x faster!)
    if want_es and es_match is None:
        src_pair = en_match or zh_hans_match or zh_hant_match or (_lang_from_srt(srt_files[0], video_stem), srt_files[0])
        dst_es = video_dir / f"{video_stem}.es.srt"
        try:
            if translate_srt(src_pair[1], dst_es, src_pair[0], "es", "Español", log_cb):
                es_match = ("es", dst_es)
                by_lang["es"] = dst_es
        except Exception as exc:
            if log_cb:
                log_cb(f"[Subtítulos] Error traduciendo a Español: {exc}")

    # Remove intermediate fallback tracks (e.g. zh-TW once zh-Hans exists)
    for cand in cleanup_candidates:
        try:
            if cand.exists():
                cand.unlink()
        except Exception:
            pass

    for lang, p in list(by_lang.items()):
        low = lang.lower()
        keep = (
            (want_es and (low == "es" or low.startswith("es-")))
            or (want_en and (low == "en" or low.startswith("en-")))
            or (
                want_zh
                and (
                    low in ("zh", "zh-hans", "zh-cn", "zh-sg")
                    or low.startswith(("zh-hans-", "zh-cn-", "zh-sg-"))
                )
            )
        )
        if not keep and p.exists() and (es_match or en_match or zh_hans_match):
            try:
                p.unlink()
            except Exception:
                pass

    return [p.name for p in sorted(video_dir.glob("*.srt"))]
