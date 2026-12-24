"""
Agrega a Anki las palabras de un episodio. Lo llama server.py con el Python del propio Anki
(misma version que la aplicacion), y solo cuando Anki esta cerrado.

    <AnkiProgramFiles>\\.venv\\Scripts\\python.exe anki_helper.py trabajo.json

- Crea (una sola vez) el tipo de nota "Chino - Stremio" y el mazo "Chino - Stremio::<serie>".
- Saltea las palabras que ya estudiaste en cualquier mazo (tarjetas con repasos) y las que ya agrego antes.
- Antes de la primera escritura guarda una copia de la coleccion en anki\\coleccion-antes-de-stremio.anki2.
Imprime en la ultima linea un JSON con el resultado.
"""
import json
import os
import re
import shutil
import sys

sys.stdout.reconfigure(encoding="utf-8")

NOTETYPE = "Chino - Stremio"
FIELDS = ["Hanzi", "Pinyin", "Significado", "HSK", "Contexto", "ContextoPinyin", "ContextoEs", "Fuente"]
QFMT = """<div class="hanzi">{{Hanzi}}</div>
{{#Contexto}}<div class="ctx-zh">{{Contexto}}</div>{{/Contexto}}"""
AFMT = """{{FrontSide}}
<hr id="answer">
<div class="pinyin">{{Pinyin}}</div>
<div class="meaning">{{Significado}}</div>
<div class="hsk-badge">{{HSK}}</div>
{{#ContextoEs}}<div class="context"><div class="ctx-py">{{ContextoPinyin}}</div><div class="ctx-es">{{ContextoEs}}</div></div>{{/ContextoEs}}
<div class="source">{{Fuente}}</div>"""
CSS = """.card {
    font-family: -apple-system, "PingFang SC", "Microsoft YaHei", sans-serif;
    text-align: center;
    color: #1a1a1a;
    background-color: #fafafa;
    padding: 20px;
}
.hanzi { font-size: 56px; margin: 16px 0 8px; }
.ctx-zh { font-size: 24px; color: #333; margin: 8px auto; max-width: 640px; line-height: 1.5; }
.ctx-zh b { color: #c62828; }
.pinyin { font-size: 24px; margin: 8px 0; }
.meaning { font-size: 19px; color: #222; margin: 8px 0; }
.meaning .en { font-size: 14px; color: #888; margin-top: 4px; }
.hsk-badge {
    display: inline-block;
    background: #e8f0fe;
    color: #1a56db;
    font-size: 13px;
    padding: 3px 12px;
    border-radius: 12px;
    margin: 6px 0;
}
.context { margin: 14px auto 0; max-width: 640px; padding: 10px 14px; background: #eef0f3; border-radius: 10px; }
.ctx-py { font-size: 16px; }
.ctx-es { font-size: 16px; color: #333; margin-top: 6px; }
.mt { font-size: 12px; color: #999; }
.source { font-size: 12px; color: #999; margin-top: 12px; }
.t1 { color: #e53935; } .t2 { color: #2e9e44; } .t3 { color: #1e6fd9; } .t4 { color: #8e44ad; } .t5 { color: #888; }
.nightMode.card, .nightMode .card { background-color: #1e1e1e; color: #eee; }
.nightMode .ctx-zh, .nightMode .meaning, .nightMode .ctx-es { color: #ddd; }
.nightMode .context { background: #2b2d31; }
.nightMode .ctx-zh b { color: #ff7a7a; }
.nightMode .t1 { color: #ff6b6b; } .nightMode .t2 { color: #7ce07c; } .nightMode .t3 { color: #6cb8ff; }
.nightMode .t4 { color: #d59bff; } .nightMode .t5 { color: #aaa; }"""

HAN_WORD = re.compile(r"^[㐀-鿿]{1,8}$")
STRIP = re.compile(r"<[^>]+>|&nbsp;|\[sound:[^\]]*\]")
HSK_DECK = re.compile(r"^HSK (\d)(?:\s*-\s*9)?$")


def ensure_notetype(col):
    mm = col.models
    m = mm.by_name(NOTETYPE)
    if m:
        return m
    m = mm.new(NOTETYPE)
    for f in FIELDS:
        mm.add_field(m, mm.new_field(f))
    t = mm.new_template("Lectura")
    t["qfmt"], t["afmt"] = QFMT, AFMT
    mm.add_template(m, t)
    m["css"] = CSS
    mm.add(m)
    return mm.by_name(NOTETYPE)


def han_fields(flds):
    for f in flds.split("\x1f"):
        f = STRIP.sub("", f).strip()
        if HAN_WORD.match(f):
            yield f


def main():
    job = json.load(open(sys.argv[1], encoding="utf-8"))
    path = job["coleccion"]
    if job.get("respaldo") and not os.path.exists(job["respaldo"]) and os.path.exists(path):
        shutil.copy2(path, job["respaldo"])

    from anki.collection import Collection

    try:
        col = Collection(path)
    except Exception as e:  # Anki abierto (la coleccion queda bloqueada) u otro problema
        print(json.dumps({"error": "bloqueada", "detalle": repr(e)}, ensure_ascii=False))
        return
    try:
        m = ensure_notetype(col)
        mid = m["id"]
        # palabras que ya estudiaste (cualquier mazo, tarjetas con al menos un repaso)
        known = set()
        for (flds,) in col.db.all(
            "select n.flds from notes n where n.mid != ? and exists "
            "(select 1 from cards c where c.nid = n.id and (c.reps > 0 or c.queue in (1, 2, 3)))", mid):
            known.update(han_fields(flds))
        mine = {STRIP.sub("", f.split("\x1f")[0]).strip() for f in col.db.list("select flds from notes where mid = ?", mid)}
        # nivel HSK segun tus propios mazos (p. ej. "...::HSK 3::Meaning"), si la palabra esta ahi
        deck_level = {}
        for d in col.decks.all_names_and_ids():
            lv = next((int(HSK_DECK.match(p).group(1)) for p in d.name.split("::") if HSK_DECK.match(p)), None)
            if lv:
                deck_level[d.id] = lv
        word_level = {}
        if deck_level:
            for flds, did in col.db.all("select n.flds, c.did from cards c join notes n on n.id = c.nid"):
                lv = deck_level.get(did)
                if lv:
                    for w in han_fields(flds):
                        word_level[w] = min(lv, word_level.get(w, 99))
        words = []
        for k, w in enumerate(job["palabras"]):
            lv = word_level.get(w["Hanzi"], w["nivel"])
            words.append((lv, k, w))
        words.sort(key=lambda x: (x[0], x[1]))
        did = col.decks.id(job["mazo"])
        added, skipped = [], 0
        for lv, _k, w in words:
            if len(added) >= job["max"]:
                break
            if w["Hanzi"] in known or w["Hanzi"] in mine:
                skipped += 1
                continue
            note = col.new_note(m)
            for f in FIELDS:
                if f != "HSK":
                    note[f] = w.get(f, "")
            note["HSK"] = "HSK 7-9" if lv >= 7 else f"HSK {lv}"
            note.tags = job["etiquetas"] + [f"HSK{lv if lv < 7 else '7-9'}"]
            col.add_note(note, did)
            added.append(w["Hanzi"])
            mine.add(w["Hanzi"])
        print(json.dumps({"agregadas": added, "salteadas_ya_sabidas": skipped, "conocidas": len(known)}, ensure_ascii=False))
    finally:
        col.close()


if __name__ == "__main__":
    main()
