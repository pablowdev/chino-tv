"""
El arreglo de subtitulos de Zimu Subtitler: para cualquier pelicula o serie de Stremio, un subtitulo en el idioma del usuario que
vaya a tiempo con lo que se oye. En Stremio es una opcion mas, dentro de "Español" (o "English").

1. Apenas se elige, y sin tocar el video: por el nombre del archivo se reconoce de que version es, y los subtitulos de esa misma
   version, en cualquier idioma, dicen los tiempos (versiones). El que esta en el idioma del usuario se acomoda a esos (traduccion).
2. Si se puede leer el video (con RealDebrid conectado, o si Stremio lo baja por torrent), de fondo se leen unos pedazos (fuente.py),
   se escuchan con Whisper y se buscan esas frases en los subtitulos del idioma que se habla: el que mejor va es la referencia
   (referencia). Es lo unico seguro del todo. Tarda cerca de un minuto.
3. Si no hay ninguno en el idioma del usuario, traduce. Si no hay ninguno que vaya, escribe uno escuchando todo.
"""
import bisect
import collections
import contextlib
import functools
import gc
import hashlib
import os
import re
import subprocess
import threading
import time
import urllib.parse
from concurrent.futures import ThreadPoolExecutor, wait

import fuente
from fuente import SEGUIDAS, nombre_simple, palabras

# Las mismas velocidades que server.SCALES: 23,976 / 24 / 25 cuadros por segundo
ESCALAS = (1.0, 1.001001, 1 / 1.001001, 25 / 23.976, 23.976 / 25, 25 / 24, 24 / 25)


# ---------------------------------------------------------------- acomodar un subtitulo
def con_momento(lineas):
    """Las palabras de un subtitulo, seguidas: (palabras, segundo en que se dice cada una, que linea empieza ahi o -1).
    La linea suele quedar en pantalla mas de lo que dura la frase: se calcula por lo que se tarda en decirla."""
    pal, mom, empieza = [], [], []
    for k, c in enumerate(lineas):
        p = palabras(" ".join(c["lines"]))
        if not p:
            continue
        a, b = c["a"] / 1000, c["b"] / 1000
        largo = sum(4 if SEGUIDAS.match(x) else len(x) + 1 for x in p)
        dura, va = min(b - a, max(0.5, largo / 15)), 0
        for n, x in enumerate(p):
            pal.append(x)
            mom.append(a + dura * va / largo)
            empieza.append(k if n == 0 else -1)
            va += 4 if SEGUIDAS.match(x) else len(x) + 1
    return pal, mom, empieza


# En el segundo `video` se dice lo que el subtitulo muestra en el segundo `sub`. `palabras`: cuantas de las `total` escuchadas coinciden;
# `desde` y `hasta`: el momento de la primera y de la ultima, en segundos del subtitulo
Ancla = collections.namedtuple("Ancla", "video sub palabras total desde hasta", defaults=(None, None))


def anclar(oido, lineas):
    """Busca adentro de un subtitulo lo que se escucho en cada pedazo del video. oido: [(desde, [(texto, empieza, termina)])], en
    segundos del video. Cada grupito de palabras que esta en los dos lados "vota" por una diferencia de tiempo, y su voto se reparte
    entre todos los lugares donde aparece: una frase rara pesa mucho y "que" casi nada. Un pedazo de 15 segundos ya alcanza: lo
    verdadero junta unas 30 veces mas votos que cualquier otro lugar."""
    import numpy as np

    s_pal, s_mom, s_emp = con_momento(lineas)
    if len(s_pal) < 40:
        return []
    s_mom, letras = np.array(s_mom), sum(bool(SEGUIDAS.match(x)) for x in s_pal) > len(s_pal) / 2
    largos, donde = (2, 3, 4) if letras else (1, 2, 3), {}
    for n in largos:
        for j in range(len(s_pal) - n + 1):
            donde.setdefault(tuple(s_pal[j:j + n]), []).append(j)
    fin = float(s_mom[-1]) + 30
    out = []
    for desde, dicho in oido:
        pal, mom = [], []
        for texto, a, b in dicho:
            ps = palabras(texto)
            pal += ps
            mom += [a + (b - a) * k / len(ps) for k in range(len(ps))]
        pi, pj, peso, largo = [], [], [], []
        for n in largos:
            for i in range(len(pal) - n + 1):
                js = donde.get(tuple(pal[i:i + n]), ())
                pi += [i] * len(js)
                pj += js
                peso += [1 / max(1, len(js))] * len(js)
                largo += [n] * len(js)
        if len(pal) < 6 or not pi:
            continue
        pi, pj, largo = np.array(pi), np.array(pj), np.array(largo)
        d = np.array(mom)[pi] - s_mom[pj]
        votos, bordes = np.histogram(d, bins=np.arange(desde - fin, desde + 60, 0.25), weights=peso)
        suave = np.convolve(votos, np.ones(5), "same")
        k = int(suave.argmax())
        off = float(bordes[k] + 0.125)
        otro = float(suave[np.abs(bordes[:-1] - bordes[k]) > 4].max())
        frase = largo >= largos[1]
        for ancho in (1.5, 1.0):
            cerca = frase & (np.abs(d - off) < ancho)
            if cerca.sum() < 3:
                break
            off += float(np.median(d[cerca] - off))
        cerca = frase & (np.abs(d - off) < 1.2)
        dichas = {i + x for i, n in zip(pi[cerca], largo[cerca]) for x in range(n)}
        if len(dichas) < 5 or suave[k] < 3 * otro:
            continue
        # el comienzo de cada linea es lo unico que el subtitulo dice con exactitud: con eso se afina
        ini = {int(pi[k]): float(d[k]) for k in np.nonzero(cerca)[0] if s_emp[pj[k]] >= 0}
        if len(ini) >= 3:
            off = float(np.median(list(ini.values())))
        cuando = [mom[i] for i in dichas]
        medio, primera, ultima = float(np.median(cuando)), *np.percentile(cuando, (3, 97)).tolist()  # alguna suelta coincide de casualidad
        out.append(Ancla(medio, medio - off, len(dichas), len(pal), primera - off, ultima - off))
    return out


# t_video = escala * t_sub + corrimiento, desde el segundo `desde` del subtitulo. Un mapa es una lista de estos tramos
Tramo = collections.namedtuple("Tramo", "desde escala corrimiento")
SALTO = 0.8  # lo que tiene que mejorar la suma de errores (en segundos) para creer que el video tiene algo de mas o de menos
RARO = 1.5  # lo maximo que cuenta el error de un solo pedazo: uno mal ubicado, entre otros que coinciden, no hace un salto


def _en_tramos(r):
    """Parte una serie de diferencias en tramos parejos: ([(empieza, termina, nivel)], costo). Cada diferencia puede ser el nivel de un
    tramo; se queda con la sucesion de niveles que menos error suma, y cambiar de nivel cuesta SALTO."""
    import numpy as np

    r = np.asarray(r, float)
    error, todos = np.minimum(np.abs(r[:, None] - r[None, :]), RARO), np.arange(len(r))
    suma, viene = error[0].copy(), [todos]
    for e in error[1:]:
        k = int(suma.argmin())
        salta = suma[k] + SALTO < suma
        viene.append(np.where(salta, k, todos))
        suma = np.where(salta, suma[k] + SALTO, suma) + e
    nivel = [int(suma.argmin())]
    for v in viene[:0:-1]:
        nivel.append(int(v[nivel[-1]]))
    nivel, out, i = nivel[::-1], [], 0
    for j in range(1, len(r) + 1):
        if j == len(r) or nivel[j] != nivel[i]:
            x = r[i:j]
            out.append((i, j, float(np.median(x[np.abs(x - r[nivel[i]]) <= RARO]))))
            i = j
    return out, float(suma.min())


def trazar(anclas, lineas=()):
    """De los pedazos ubicados a la linea de tiempo entera: (mapa, saltos, cuanto se aparta en promedio). Lo comun es una sola recta;
    si el video tiene otro corte (sin las propagandas, con una escena mas) hay saltos."""
    import numpy as np

    x = sorted(anclas, key=lambda a: a.sub)
    x = [a for k, a in enumerate(x) if k == 0 or a.sub - x[k - 1].sub > 1]
    if not x:
        return [], 0, 0.0
    v, t = np.array([a.video for a in x]), np.array([a.sub for a in x])
    escalas = [(e, 0.0 if e == 1 else 0.3, False) for e in ESCALAS]  # en tramos cortos, 1,001 y 1 son casi lo mismo: ante la duda, 1
    if len(x) >= 4:  # alguna velocidad que no es de las conocidas
        pasos = [(v[j] - v[i]) / (t[j] - t[i]) for i in range(len(x)) for j in range(i + 1, len(x)) if t[j] - t[i] > 120]
        for e in (pasos, np.diff(v) / np.diff(t)):
            if len(e) >= 3 and 0.9 < np.median(e) < 1.1:
                escalas.append((float(np.median(e)), 0.7, True))
    # una velocidad rara solo se cree si con ella alcanza una sola recta: si no, son saltos
    opciones = [(costo + mas, partes, e) for e, mas, rara in escalas for partes, costo in [_en_tramos(v - e * t)] if not rara or len(partes) == 1]
    _, partes, e = min(opciones, key=lambda o: o[0])
    for k in range(1, len(partes) - 1):  # se va lejos y vuelve al mismo lugar: son pedazos mal ubicados, no el video
        i, j, nivel = partes[k]
        if j - i <= max(1, len(x) // 6) and abs(partes[k - 1][2] - partes[k + 1][2]) < 2 < abs(nivel - partes[k - 1][2]):
            return trazar(x[:i] + x[j:], lineas)
    if len(partes) == 1 and len(x) >= 5:  # una recta: se aprovecha todo para afinarla
        m, antes = np.polyfit(t, v - e * t, 1), float(np.abs(v - e * t - partes[0][2]).mean())
        if abs(m[0]) * (t[-1] - t[0]) > 0.25 and np.abs(v - e * t - np.polyval(m, t)).mean() < 0.6 * antes:
            e += float(m[0])
            partes = [(0, len(x), float(np.median(v - e * t)))]
    sueltos = [abs(v[k] - e * t[k] - n) for i, j, n in partes for k in range(i, j)]
    error = float(np.mean([x for x in sueltos if x < RARO] or [RARO]))
    mapa = [Tramo(0.0, e, partes[0][2])]
    for k, _, nivel in partes[1:]:
        mapa.append(Tramo(_donde_salta(x[k - 1], x[k], e, mapa[-1].corrimiento - nivel, lineas), e, nivel))
    return mapa, len(partes) - 1, error


def _duda(antes, despues):
    """Entre que segundos del subtitulo esta el salto: desde la ultima palabra que coincide con un pedazo hasta la primera del otro."""
    desde, hasta = antes.sub if antes.hasta is None else antes.hasta, despues.sub if despues.desde is None else despues.desde
    return (desde, hasta) if desde < hasta else (antes.sub, despues.sub)


def _donde_salta(antes, despues, escala, falta, lineas):
    """En que segundo del subtitulo cambia la diferencia de tiempo: donde nadie habla. Si al video le `falta` una escena (en segundos),
    tiene que haber silencio donde empieza y tambien donde termina."""
    desde, hasta = _duda(antes, despues)
    if falta > 2 and lineas:
        tramos = [(c["a"] / 1000, c["b"] / 1000) for c in lineas if desde - 60 < c["a"] / 1000 < hasta + 60]
        silencio = lambda t: min((max(a - t, t - b) for a, b in tramos), default=0)
        libre = max(0.0, hasta - desde - falta / escala)  # lo que dura en el video lo que no se escucho
        n = max(1, int(libre / 0.2))
        # hasta 3 segundos: un silencio mas largo no dice mas, y ante la duda va al medio
        return max((desde + libre * k / n for k in range(n + 1)), key=lambda t: (
            round(min(3, silencio(t)) + min(3, silencio(t + falta / escala)), 1), -abs(t - desde - libre / 2)))
    entre = [c for c in lineas if desde - 0.5 <= c["a"] / 1000 <= hasta + 0.5]
    hueco = max(zip(entre, entre[1:]), key=lambda p: p[1]["a"] - p[0]["b"], default=None)
    return hueco[1]["a"] / 1000 - 0.001 if hueco else (desde + hasta) / 2


def componer(uno, dos):
    """Primero `uno` y despues `dos`, en un solo mapa."""
    out = []
    for t, sigue in zip(uno, [*uno[1:], None]):
        cortes = [(x.desde - t.corrimiento) / t.escala for x in dos[1:]]
        for c in [t.desde, *(c for c in cortes if t.desde < c and (sigue is None or c < sigue.desde))]:
            x = next((x for x in reversed(dos) if t.escala * c + t.corrimiento >= x.desde - 1e-6), dos[0])
            out.append(Tramo(c, t.escala * x.escala, x.escala * t.corrimiento + x.corrimiento))
    return out


def llevar(mapa, seg):
    """Un segundo del subtitulo, en el video."""
    tr = next((x for x in reversed(mapa) if seg >= x.desde), mapa[0])
    return tr.escala * seg + tr.corrimiento


def mover(lineas, mapa):
    """El subtitulo con los tiempos del video. Lo que quedo en un pedazo que el video no tiene, se saca."""
    out, ultimo = [], -1.0
    topes = [(t.desde, llevar([antes], t.desde) - 0.3) for antes, t in zip(mapa, mapa[1:])]  # cuando es cada salto, en el video
    for c in lineas:
        a = llevar(mapa, c["a"] / 1000)
        if a < max([0.0, ultimo - 0.5, *(x for desde, x in topes if c["a"] / 1000 >= desde)]):
            continue
        ultimo = max(ultimo, a)
        dura = (c["b"] - c["a"]) / 1000 * mapa[0].escala
        out.append({**c, "a": round(a * 1000), "b": round((a + dura) * 1000)})
    for c, d in zip(out, out[1:]):  # despues de un salto para atras
        if c["b"] > d["a"] > c["a"] and c["b"] - d["a"] > 300:
            c["b"] = d["a"]
    return out


def comparar(ref, otro):
    """Como mover `otro` para que vaya con `ref` mirando solo cuando empieza cada linea: sirve entre idiomas distintos. Devuelve
    (mapa, saltos, que parte de las lineas de `otro` empieza junto con una de `ref`)."""
    import numpy as np

    a, b = (np.array(sorted({c["a"] for c in x}), float) / 1000 for x in (ref, otro))
    if min(len(a), len(b)) < 40:
        return [], 0, 0.0
    mejor = (0, [])
    for esc in (1.0, 25 / 23.976, 23.976 / 25):
        anclas, fuerza, total = [], 0, 0
        for k in range(0, max(1, len(b) - 25), 25):  # de a 50 lineas, unos tres minutos: adentro no hay saltos, casi nunca
            x = b[k:k + 50]
            total += len(x)
            i, j = np.searchsorted(a, (esc * x[0] - 400, esc * x[-1] + 400))
            d = (a[None, i:j] - esc * x[:, None]).ravel()
            if not len(d):
                continue
            votos, bordes = np.bincount(((d[np.abs(d) < 399.9] + 400) * 10).astype(int), minlength=8000), np.arange(-400, 400.05, 0.1)
            suave = np.convolve(votos, np.ones(5), "same")
            j = int(suave.argmax())
            if suave[j] < max(0.4 * len(x), 1.2 * suave[np.abs(bordes[:-1] - bordes[j]) > 1.5].max()):
                continue
            off = float(np.median(d[np.abs(d - bordes[j] - 0.05) < 0.35]))
            medio = float(np.median(x))
            anclas.append(Ancla(esc * medio + off, medio, int(suave[j]), len(x)))
            fuerza += int(suave[j])
        if fuerza > mejor[0]:
            mejor = (fuerza, anclas)
        if fuerza > 0.5 * total:
            break
    if len(mejor[1]) < max(2, len(b) / 25 * 0.3):
        return [], 0, 0.0
    mapa, saltos, _ = trazar(mejor[1], otro)

    def lejos(movido):
        k = np.clip(np.searchsorted(a, movido), 1, len(a) - 1)
        return np.minimum(np.abs(movido - a[k - 1]), np.abs(movido - a[k]))

    for n in range(1, len(mapa)):  # aca se puede ser mas exacto: el salto va donde mas lineas empiezan juntas, de los dos lados
        t, hasta = mapa[n], mapa[n + 1].desde if n + 1 < len(mapa) else 1e9
        x = b[(b > max(mapa[n - 1].desde, t.desde - 180)) & (b < min(hasta, t.desde + 180))]
        antes, despues = ((lejos(y.escala * x + y.corrimiento) < 0.35).astype(int) for y in (mapa[n - 1], t))
        if len(x):
            suma = np.concatenate(([0], np.cumsum(antes))) + np.concatenate((np.cumsum(despues[::-1])[::-1], [0]))
            k = max(np.flatnonzero(suma == suma.max()), key=lambda k: -abs(k - int(np.searchsorted(x, t.desde))))
            mapa[n] = t._replace(desde=float(x[k]) - 0.001 if k < len(x) else float(x[-1]) + 0.5)
    return mapa, saltos, float((lejos(np.array([llevar(mapa, x) for x in b])) < 0.5).mean())


def cubre(ref, otro):
    """Que parte de las lineas de `ref` tiene algo de `otro` en pantalla (los dos con los mismos tiempos)."""
    import numpy as np

    a, b = (np.array(sorted((c["a"], c["b"]) for c in x), float) for x in (ref, otro))
    if not len(a) or not len(b):
        return 0.0
    hasta = np.maximum.accumulate(b[:, 1])
    k = np.searchsorted(b[:, 0], a[:, 1]) - 1  # el ultimo que empezo antes de que esta termine
    return float(((k >= 0) & (hasta[np.clip(k, 0, None)] > a[:, 0])).mean())


Opcion = collections.namedtuple("Opcion", "sub lineas parecido")  # sub: lo que dice OpenSubtitles de ese archivo; parecido: ver parecido()


def referencia(oido, opciones):
    """De los subtitulos en el idioma que se habla, el que mejor va con lo escuchado: (opcion, mapa, que parte coincide) o None."""
    mejor, con_habla = None, sum(sum(len(palabras(t)) for t, _, _ in dicho) >= 6 for _, dicho in oido)
    for o in opciones:
        anclas = anclar(oido, o.lineas)
        if len(anclas) < max(2, 0.5 * con_habla):
            continue
        mapa, saltos, error = trazar(anclas, o.lineas)
        coincide = sum(a.palabras for a in anclas) / sum(a.total for a in anclas)
        if coincide < 0.3 or saltos > len(anclas) / 3:
            continue
        nota = saltos + 3 * error - 2 * coincide + 0.3 * (con_habla - len(anclas))
        if mejor is None or nota < mejor[0]:
            mejor = (nota, o, mapa, coincide)
    return mejor and mejor[1:]


def traduccion(ref, opciones):
    """De los subtitulos hechos por personas en el idioma del usuario, el que mejor acompana a `ref`: (opcion, mapa) o None. El mapa
    lo lleva a los tiempos de `ref`."""
    mejor = None
    for o in opciones:
        mapa, saltos, coincide = comparar(ref, o.lineas)
        if not mapa or coincide < 0.4:
            continue
        cuanto = cubre(ref, mover(o.lineas, mapa))
        nota = coincide + 1.5 * cuanto - 0.1 * saltos + 0.1 * o.parecido + 0.1 * es_latino(o.sub)
        if cuanto >= 0.75 and (mejor is None or nota > mejor[0]):  # menos que eso es media pelicula, o solo los carteles
            mejor = (nota, o, mapa)
    return mejor and mejor[1:]


def es_latino(sub):
    return bool(re.search(r"lat(?:in|am|\b)|419|mex", f"{sub.get('subtitleFileName', '')} {sub.get('movieReleaseName', '')}", re.I))


# ---------------------------------------------------------------- de que version del video es cada subtitulo
# Un mismo video circula en varias versiones: la del disco, la de cada servicio, una con otro corte. Casi todos los subtitulos dicen para
# cual se hicieron, y los de una misma version tienen los mismos tiempos en cualquier idioma: si hay uno en noruego, ya se sabe como
# acomodar el que esta en español, sin escuchar nada. Lo que se midio esta en docs/PROYECTO.md.
FUENTES = {"disco": r"blu-?ray|\bb[dr]-?rip|\bbd-?remux|\bbdr?\b|\buhd\b", "web": r"\bweb(?:-?dl|-?rip)?\b|webdl|webrip", "dvd": r"dvd|\br5\b",
           "tele": r"hdtv|pdtv|\bdsr\b|tv-?rip|satrip", "cine": r"\b(?:hd|hq)?cam(?:rip)?\b|telesync|\b(?:hd)?ts\b|telecine|\btc\b|screener|scr\b"}
SERVICIOS = {"netflix": r"\bnf\b|netflix", "amazon": r"amzn|amazon", "disney": r"dsnp|disney", "hbo": r"hmax|\bmax\b|\bhbo\b", "apple": r"\batvp?\b|apple.?tv",
             "hulu": r"\bhulu\b", "peacock": r"pcok|peacock", "paramount": r"\bpmtp\b|paramount", "itunes": r"\bit\b|itunes", "movies": r"(?<!hd[ ._-])\bma\b",
             "crunchyroll": r"\bcr\b|crunchyroll", "stan": r"\bstan\b", "viki": r"\bviki\b", "viu": r"\bviu\b", "iqiyi": r"\biq\b|iqiyi", "wetv": r"wetv",
             "bilibili": r"b-?global|bilibili"}
EDICIONES = (r"extended|unrated|uncut|director'?s|theatrical|special[ ._-]edition|final[ ._-]cut|\bimax\b|remastered|criterion|open[ ._-]matte|hybrid|"
             r"international[ ._-](?:version|cut)")
DOBLADAS = r"\b(?:german|french|truefrench|vff|italian|ita|spanish|castellano|latino|korean|hindi|polish|russian|nordic|danish|swedish|dutch|japanese|chinese)\b"
Pistas = collections.namedtuple("Pistas", "simple todo grupo fuentes servicios edicion doblada calidad")
MISMA = 0.7  # desde que parecido se cree que es de la misma version


@functools.lru_cache(maxsize=4096)
def pistas(nombre):
    """Lo que el nombre de un archivo dice de su version: "Peli.2024.1080p.AMZN.WEB-DL.H.264-FLUX.mkv", o "[Grupo] Peli [1080p NF]" en los de anime."""
    n = re.sub(r"\.(?:srt|ass|sub|mkv|mp4|avi|m4v|ts)$", "", (nombre or "").strip(), flags=re.I)
    adelante = re.match(r"\[([^\]]{2,25})\](?=[^\[(]*[a-z]{2})", n, re.I)  # pero "[REC] (2007)" es el titulo
    m = re.compile(r"(?:19|20)\d\d|s\d\d?e\d\d|\b\d{3,4}p\b|\[", re.I).search(n, adelante.end() if adelante else 1)
    cola = n[m.start():] if m else ""  # sin el titulo: "Mad Max" no es de Max
    hay = lambda que, donde=cola: frozenset(re.sub(r"[\W_]", "", x.lower()) for x in re.findall(que, donde, re.I))
    de = lambda cuales: frozenset(k for k, que in cuales.items() if re.search(que, cola, re.I))
    grupos = [x[1].lower() for x in (re.search(r"-\s?([a-z0-9]{2,20})(?:[\[(][^\])]*[\])]|_[a-z]{2,12})*$", n, re.I), adelante) if x]
    grupos = [x for x in grupos if not re.fullmatch(r"dl|rip|ray|web|hd|ma|es|cc|sdh|\d+p?|[xh]?26[45]|(?:s\d+)?(?:e\d+)?", x)]
    grupo = "yts" if re.search(r"\byts\b|\byify\b", n, re.I) else (grupos or [""])[0]
    servicios = de(SERVICIOS)
    return Pistas(nombre_simple(n), n, grupo, de(FUENTES) or (frozenset({"web"}) if servicios else frozenset()), servicios, hay(EDICIONES, n), hay(DOBLADAS),
                  hay(r"\b(?:480|720|1080|2160)p\b"))


def parecido(nombre, sub):
    """De 0 a 1: cuanto se parece el nombre del archivo que se mira al de la version para la que se hizo el subtitulo."""
    p, q, q2 = (pistas(x or "") for x in (nombre, sub.get("movieReleaseName"), sub.get("subtitleFileName")))
    if p.simple in (q.simple, q2.simple) and (p.fuentes or p.calidad):  # "Parasite.mkv" no dice de que version es
        return 1.0
    fuentes, servicios = q.fuentes or q2.fuentes, q.servicios | q2.servicios
    nota = 0.25 if p.fuentes & fuentes else -0.3 if p.fuentes and fuentes else 0.0
    if p.grupo and (p.grupo in (q.grupo, q2.grupo) or (len(p.grupo) > 2 and re.search(rf"\b{re.escape(p.grupo)}\b", f"{q.todo} {sub.get('releaseGroup') or ''}", re.I))):
        nota += 0.5
    if p.servicios and servicios:
        nota += 0.2 if p.servicios & servicios else -0.1
    nota -= 0.1 * (p.edicion != q.edicion) + 0.1 * (p.doblada != q.doblada)
    return max(0.0, min(0.95, nota + 0.05 * bool(p.calidad & q.calidad)))


def comienzos(lineas):
    import numpy as np

    return np.array(sorted({c["a"] for c in lineas}), float) / 1000


def a_la_par(a, b):
    """Si dos subtitulos (ver comienzos) van juntos toda la pelicula: cuantos segundos despues empiezan las lineas de `b`, o None. Es mil
    veces mas rapido que comparar(), que ademas encuentra los corridos."""
    import numpy as np

    if min(len(a), len(b)) < 30:
        return None
    k = np.clip(np.searchsorted(a, b), 1, len(a) - 1)
    d = np.where(np.abs(b - a[k - 1]) < np.abs(b - a[k]), b - a[k - 1], b - a[k])  # hasta la mas cercana
    corre, juntas = [], []
    for x in np.array_split(d, max(3, min(8, len(b) // 40))):  # en cada parte de la pelicula
        votos, bordes = np.histogram(x, bins=np.arange(-1.05, 1.06, 0.1))
        cerca = x[np.abs(x - bordes[int(np.convolve(votos, np.ones(5), "same").argmax())] - 0.05) < 0.3]
        corre.append(float(np.median(cerca)) if len(cerca) else 9.0)
        juntas.append(len(cerca) / len(x))
    medio = float(np.median(corre))
    parejo = np.mean([abs(x - medio) < 0.35 for x in corre])
    return medio if abs(medio) <= 0.6 and parejo >= 0.75 and np.median(juntas) >= 0.45 else None


# lineas: con los tiempos de esa version. parte: de 0 a 1, cuanto pesa entre todas. segura: hay con que creer que es la del video
Version = collections.namedtuple("Version", "lineas parte segura")


def versiones(opciones):
    """Sin escuchar el video: junta los subtitulos que tienen los mismos tiempos, en cualquier idioma, y devuelve una Version por grupo,
    primero la que mas probablemente sea la del video. Pesan mucho mas los que se hicieron para una version que se llama como el archivo."""
    peso, cuando = lambda o: 0.15 + 6 * o.parecido ** 2, {id(o): comienzos(o.lineas) for o in opciones}
    libres, grupos = sorted(opciones, key=lambda o: (-o.parecido, -len(o.lineas))), []
    while libres:
        base, juntos, resto = libres[0], [], []
        for o in libres:
            corre = 0.0 if o is base else a_la_par(cuando[id(base)], cuando[id(o)])
            if corre is None:
                resto.append(o)
            else:
                juntos.append((corre, peso(o), o))
        grupos.append((sum(p for _, p, _ in juntos), juntos))
        libres = resto
    grupos.sort(key=lambda g: -g[0])
    total, out = sum(p for p, _ in grupos), []
    for pesa, juntos in grupos:
        va, medio = 0.0, 0.0
        for corre, p, _ in sorted(juntos, key=lambda x: x[0]):  # adentro de un grupo hay decimas de diferencia: lo del medio
            va, medio = va + p, corre
            if va >= pesa / 2:
                break
        lineas = [{**c, "a": c["a"] + round(medio * 1000), "b": c["b"] + round(medio * 1000)} for c in juntos[0][2].lineas]
        misma = max(o.parecido for _, _, o in juntos) >= MISMA
        out.append(Version(lineas, pesa / total, (misma and pesa >= 0.6 * total) or (len(juntos) >= 4 and pesa >= 0.9 * total)))
    return out


def donde_escuchar(lineas, dura, cuantos, largo):
    """En que segundos del video conviene escuchar: repartidos por toda la pelicula y donde mas se habla. Como todavia no se sabe
    cuanto esta corrido el subtitulo, se mira cuanto se habla en el minuto y medio de alrededor."""
    import numpy as np

    dura = dura or (lineas[-1]["b"] / 1000 if lineas else 0)
    habla = np.zeros(int(dura) + 1)
    for c in lineas:
        a, b = int(c["a"] / 1000), int(c["b"] / 1000) + 1
        habla[a:b] += len(" ".join(c["lines"])) / max(1, b - a)
    suave = np.convolve(np.minimum(habla, 25), np.hanning(91), "same")
    desde, hasta = dura * 0.03, dura * 0.93 - largo
    zona = (hasta - desde) / cuantos
    out = []
    for n in range(cuantos):
        a = int(desde + zona * n)
        k = suave[a:int(a + zona)]
        out.append(float(max(0, (a + int(k.argmax()) if len(k) and k.max() > 0 else a + zona / 2) - largo / 2)))
    return out


# ---------------------------------------------------------------- idiomas, carteles y texto
# Cada uno los escribe a su manera: OpenSubtitles "spl", el archivo de video "spa", Whisper "es"
IDIOMAS = {
    "es": "spa spn spl ea es esp es-es es-mx es-419 es-la", "en": "eng en", "zh": "zho chi zh zht zhs ze zh-cn zh-tw cmn", "fr": "fre fra fr",
    "de": "ger deu de", "it": "ita it", "pt": "por pob pt pt-br pb", "ja": "jpn ja", "ko": "kor ko", "ru": "rus ru", "ar": "ara ar",
    "hi": "hin hi", "tr": "tur tr", "nl": "dut nld nl", "sv": "swe sv", "no": "nor nob nno no nb", "da": "dan da", "fi": "fin fi",
    "pl": "pol pl", "cs": "cze ces cs", "hu": "hun hu", "ro": "rum ron ro", "el": "gre ell el", "he": "heb he iw", "th": "tha th",
    "vi": "vie vi", "id": "ind id", "uk": "ukr uk", "fa": "per fas fa", "bg": "bul bg", "hr": "hrv scr hr", "sr": "srp scc sr",
    "sk": "slo slk sk", "sl": "slv sl", "ca": "cat ca", "ms": "may msa ms", "ta": "tam ta", "te": "tel te", "ml": "mal ml", "bn": "ben bn",
    "et": "est et", "lv": "lav lv", "lt": "lit lt", "is": "ice isl is", "eu": "baq eus eu", "gl": "glg gl",
}
_DE_CODIGO = {c: k for k, v in IDIOMAS.items() for c in v.split()}


def lengua(codigo):
    """"spl" -> "es"; "" si no se conoce."""
    return _DE_CODIGO.get((codigo or "").lower(), "")


Z = "Zimu Subtitler: "
AVISOS = {
    "es": {
        "escuchando": Z + "estoy escuchando el video para poner este subtítulo a tiempo. En un minuto, retrocedé un poco o volvé a elegirlo.",
        "preparando": Z + "estoy preparando este subtítulo. En un minuto, retrocedé un poco o volvé a elegirlo.",
        "traduciendo": Z + "no hay subtítulos en español, así que los estoy traduciendo. En un minuto, retrocedé un poco o volvé a elegir este.",
        "escribiendo": Z + "ningún subtítulo sirve para este video, así que lo estoy escribiendo mientras lo escucho. En {n} minutos, retrocedé un poco "
                           "o volvé a elegir este.",
        "sigue": Z + "hasta acá llegué por ahora. Para seguir, retrocedé un poco o volvé a elegir este subtítulo.",
        "mejor": Z + "en unos {n} minutos va a estar mejor traducido: retrocedé un poco o volvé a elegir este subtítulo.",
        "sin_cuenta": Z + "puede que este subtítulo no vaya a tiempo. Si usás RealDebrid, conectalo en Zimu Subtitler de tu PC y lo acomodo "
                          "escuchando el video.",
        "otra_conexion": Z + "puede que este subtítulo no vaya a tiempo. No puedo escuchar el video, porque tu PC está en otra conexión a internet.",
        "no_encontrado": Z + "puede que este subtítulo no vaya a tiempo. No encontré el video en tu RealDebrid para escucharlo.",
        "no_pude": Z + "puede que este subtítulo no vaya a tiempo. No pude escuchar el video para acomodarlo.",
        "no_coincide": Z + "ningún subtítulo coincide con este video. Este es el más parecido.",
        "nada": Z + "no hay subtítulos para este video, y no pude escucharlo para escribirlos.",
        "nada_sin_cuenta": Z + "no hay subtítulos para este video. Si usás RealDebrid, conectalo en Zimu Subtitler de tu PC y los escribo escuchándolo.",
        "nada_ocupado": Z + "ahora no puedo bajar los subtítulos. En unos minutos, retrocedé un poco o volvé a elegir este.",
    },
    "en": {
        "escuchando": Z + "I'm listening to the video to put this subtitle on time. In a minute, go back a little or choose it again.",
        "preparando": Z + "I'm preparing this subtitle. In a minute, go back a little or choose it again.",
        "traduciendo": Z + "there are no English subtitles, so I'm translating them. In a minute, go back a little or choose this one again.",
        "escribiendo": Z + "no subtitle works for this video, so I'm writing it while I listen. In {n} minutes, go back a little or choose this one again.",
        "sigue": Z + "this is as far as I got. To continue, go back a little or choose this subtitle again.",
        "mejor": Z + "in about {n} minutes the translation will be better: go back a little or choose this subtitle again.",
        "sin_cuenta": Z + "this subtitle may not be on time. If you use RealDebrid, connect it in Zimu Subtitler on your PC and I'll fix it by "
                          "listening to the video.",
        "otra_conexion": Z + "this subtitle may not be on time. I can't listen to the video, because your PC is on another internet connection.",
        "no_encontrado": Z + "this subtitle may not be on time. I couldn't find the video in your RealDebrid to listen to it.",
        "no_pude": Z + "this subtitle may not be on time. I couldn't listen to the video to fix it.",
        "no_coincide": Z + "no subtitle matches this video. This is the closest one.",
        "nada": Z + "there are no subtitles for this video, and I couldn't listen to it to write them.",
        "nada_sin_cuenta": Z + "there are no subtitles for this video. If you use RealDebrid, connect it in Zimu Subtitler on your PC and I'll write them while I listen.",
        "nada_ocupado": Z + "I can't download the subtitles right now. In a few minutes, go back a little or choose this one again.",
    },
}

# Propaganda de los sitios de subtitulos: con una direccion de internet, en cualquier lado; las firmas, solo al principio y al final
SITIOS = re.compile(r"opensubtitles|osdb\.|www\.|https?:|\w\.(?:com|net|org|tv)\b|addic7ed|subscene|podnapisi|subdivx|argenteam|tusubtitulo", re.I)
FIRMAS = re.compile(r"(?:sync|correct|ripp|encod|translat|subtitl|transcri|caption)\w*(?: (?:and|&) \w+)?:? by\b|support us and become vip|advertise your"
                    r"|(?:subt[ií]tul\w+|traducci[oó]n|traducid\w|sincroni\w+|correcci[oó]n\w*|correg\w+|adaptaci[oó]n)(?: y \w+)?(?: por| de|:)", re.I)
RUIDO = re.compile(r"\[[^\]]*\]|\([^)]*\)|[♪♫]")  # "[musica]", "(rie)": lo que agregan los subtitulos para sordos


def _para_traducir(c):
    t = " ".join(RUIDO.sub(" ", " ".join(c["lines"])).split())
    t = re.sub(r"^(?:- )+(?=- )|(?: -)+$", "", t)  # el guion de lo que se saco
    return t if t.count("- ") > 1 else t.removeprefix("- ")


def sin_propaganda(lineas):
    fin, out = lineas[-1]["a"] if lineas else 0, []
    for c in lineas:
        t = " ".join(c["lines"])
        if not (SITIOS.search(t) or (FIRMAS.search(t) and (c["a"] < 240000 or c["a"] > fin - 360000))):
            out.append(c)
    return out


def renglones(dicho, letras=80, segundos=7.0):
    """Lo que escucho Whisper, [(palabra, empieza, termina)], en lineas de subtitulo: una por oracion y, si es larga, partida en pedazos
    parejos, donde haya una coma o una pausa."""
    if sum(bool(SEGUIDAS.match(w[0].strip())) for w in dicho) > len(dicho) / 2:
        letras = 24
    punto = lambda w: re.search(r"[.!?…。！？][\"'”’»)]*$", w[0].strip()) and not re.search(r"\b(?:mr|mrs|ms|dr|sr|sra|st)\.$", w[0].strip(), re.I)
    oraciones, cur = [], []
    for w in dicho:
        if cur and w[1] - cur[-1][2] > 2 and not punto(cur[-1]) and len(cur) < 3:  # "Are we ... going?": la primera quedo suelta antes de la musica
            cur = [(x[0], w[1] - 0.2 * (len(cur) - k), w[1] - 0.2 * (len(cur) - k - 1)) for k, x in enumerate(cur)]
        elif cur and w[1] - cur[-1][2] > 1.5 and (punto(cur[-1]) or len(cur) > 2):
            oraciones.append(cur)
            cur = []
        cur.append(w)
        if punto(w):
            oraciones.append(cur)
            cur = []
    oraciones.append(cur)

    def partir(x):
        largos = [len(w[0]) for w in x]
        if len(x) < 2 or (sum(largos) <= letras and x[-1][2] - x[0][1] <= segundos):
            return [x]

        def costo(k):
            pausa = min(1.0, x[k][1] - x[k - 1][2])
            return abs(sum(largos[:k]) / sum(largos) - 0.5) - (0.3 if re.search(r"[,;:，、；：]$", x[k - 1][0].strip()) else 0) - 0.4 * max(0, pausa)

        k = min(range(1, len(x)), key=costo)
        return partir(x[:k]) + partir(x[k:])

    out = []
    for x in (y for o in oraciones for y in partir(o)):
        texto = " ".join("".join(w[0] for w in x).split())
        if palabras(texto):
            out.append({"a": round(x[0][1] * 1000), "b": round(max(x[-1][2], x[0][1] + 1) * 1000), "lines": [texto]})
    for c, d in zip(out, out[1:]):
        c["b"] = min(c["b"], max(d["a"], c["a"] + 300))
    return out


def con_avisos(lineas, aviso, cada, hasta=0, desde=0):
    """[(empieza, termina, texto)] con el aviso cada tantos segundos, lo que lleva leerlo: donde menos se habla, y si justo se dice algo,
    arriba de eso."""
    fin, dura = max(hasta, lineas[-1][1] if lineas else 0), min(10000, max(4000, 55 * len(aviso)))
    out, sueltos, comienzos = list(lineas), [], [x[0] for x in lineas]
    larga = max((x[1] - x[0] for x in lineas), default=0)

    def durante(a, b):
        return [n for n in range(bisect.bisect_left(comienzos, a - larga), bisect.bisect_left(comienzos, b)) if lineas[n][1] > a]

    def tapa(a):
        return sum(min(lineas[n][1], a + dura) - max(lineas[n][0], a) for n in durante(a, a + dura)) // 1000

    for t in range(int(desde), int(fin), int(cada * 1000)):
        medio = t + int(cada * 500)
        a = min([t, *(lineas[n][1] for n in durante(t, medio) if lineas[n][1] < medio)], key=lambda a: (tapa(a), a))
        va = a + 100
        for n in durante(a, a + dura):
            x, y, texto = lineas[n]
            if x - va > 500:
                sueltos.append((va, x - 100, aviso))
            out[n], va = (x, y, aviso + "\n" + texto), max(va, y + 100)
        if a + dura - va > 500:
            sueltos.append((va, a + dura, aviso))
    return sorted(out + sueltos)


# ---------------------------------------------------------------- el servicio
VERSION = 1  # cambiarlo vuelve a hacer los que estaban listos
FRENO = 600  # segundos sin bajar nada cuando OpenSubtitles pide parar
ESPERA = 5.0  # lo que se hace esperar a la tele: a los 8 segundos se rinde
MB_POR_PEDAZO = 45
APURO = 45  # segundos que se le dedican, como mucho, a ubicar los cortes
EN_DUDA = 6  # lineas entre los dos pedazos que rodean a un corte: con esas pocas ya no se busca mas
# Lo que no se guarda en el disco.  desde: la direccion del que mira; probado: cuando se intento sin exito, y a_pedido: si fue eligiendolo;
# rapido: ya se miro que version es, y frenado: sin poder bajar todo, asi que hay que mirarlo de nuevo
DE_AHORA = {"desde": "?", "elegido": 0, "paso": "", "motivo": "", "rapido": False, "frenado": False, "probado": 0, "a_pedido": False, "cedio": False}


class Cede(Exception):
    """Abrieron otro video: ese va primero."""


class Arreglos:
    def __init__(self, srv, rd=None):
        self.srv = srv
        self.carpeta = os.path.join(srv.CACHE, "arreglo")
        os.makedirs(self.carpeta, exist_ok=True)
        self.rd = rd or fuente.RealDebrid(os.path.join(srv.DATOS, "realdebrid.json"), srv.log)
        self._cond = threading.Condition(threading.RLock())
        self._fichas, self._cola, self._haciendo, self._ultima = {}, [], "", ""  # la cola, de menor a mayor apuro
        self._rapidos, self._subs, self._frenado = set(), collections.OrderedDict(), 0.0
        self._hilo = None
        self.rd.al_conectar = self._prepararse
        self._uso = srv.read_json(os.path.join(self.carpeta, "uso.json")) or {}
        for x in list(os.scandir(self.carpeta)):  # lo que no se mira hace meses
            if x.is_file() and time.time() - x.stat().st_mtime > 90 * 86400:
                os.remove(x.path)

    # ---- la ficha de cada video
    def _ficha(self, clave):
        with self._cond:
            r = self._fichas.get(clave)
            if r is None and re.fullmatch(r"[0-9a-f]{20}", clave or ""):
                d = self.srv.read_json(os.path.join(self.carpeta, clave + ".json"))
                if d:
                    r = self._nueva(clave, *(d.get(k) for k in ("kind", "vid", "nombre", "bytes", "idioma")))
                    if d.get("v") == VERSION and d["como"] != "mayoria":  # hasta la 2.14.0 se elegia el que coincidia con mas
                        # si no era seguro, se vuelve a mirar: a los estrenos les van subiendo subtitulos
                        r.update(d, paso="listo" if d["listo"] else "", rapido=d["como"] not in ("", "version") or bool(d.get("segura")))
                    self._fichas[clave] = r
            return r

    @staticmethod
    def _nueva(clave, kind, vid, nombre, bytes_, idioma):
        # como: "" / "version" (sin escuchar) / "a_tiempo" (lineas) o "traducido" / "escrito" (el texto va en otro archivo, que la IA completa)
        # segura: se reconocio de que version es el video, y no hace falta avisar nada
        return {"v": VERSION, "clave": clave, "kind": kind, "vid": vid, "nombre": nombre, "bytes": bytes_ or 0, "idioma": idioma, "titulo": "",
                "listo": False, "como": "", "segura": False, "archivo": "", "lineas": [], "hasta": 0, "chino": None, "escuchado": False, **DE_AHORA}

    def _poner(self, r, guardar=False, **cambios):
        with self._cond:
            r.update(cambios)
            if guardar:
                self.srv.write_json(os.path.join(self.carpeta, r["clave"] + ".json"), {k: v for k, v in r.items() if k not in DE_AHORA})
            self._cond.notify_all()

    def titulo(self, clave):
        """(nombre, capitulo), como server.video_title."""
        r = self._ficha(clave) or {"titulo": "", "kind": "movie", "vid": ""}
        if not r["titulo"] and r["vid"]:
            r["titulo"] = list(self.srv.video_title(r["kind"], r["vid"]))
        return tuple(r["titulo"] or ("", ""))

    def texto(self, clave):
        """Donde va el texto traducido o escrito: con la misma forma que los subtitulos chinos, asi la IA lo completa igual."""
        return os.path.join(self.carpeta, clave + ".texto.json")

    # ---- lo que llama el addon
    def anotar(self, kind, vid, extra, desde):
        """Stremio pide los subtitulos de un video: se anota cual es. Devuelve la clave para la direccion del subtitulo. Lo pide dos
        veces: la primera con el nombre del archivo y, un segundo despues, tambien con el tamano."""
        e = urllib.parse.parse_qs(extra or "")
        uno, idioma = lambda k: (e.get(k) or [""])[0], self.srv.idioma()
        nombre, bytes_ = uno("filename"), int(uno("videoSize")) if uno("videoSize").isdigit() else 0
        clave = hashlib.sha1("|".join((kind, vid, nombre, idioma)).encode()).hexdigest()[:20]
        with self._cond:
            r = self._ficha(clave) or self._nueva(clave, kind, vid, nombre, 0, idioma)
            self._fichas.pop(clave, None)
            self._fichas[clave], self._ultima = r, clave
            for vieja in list(self._fichas)[:-30]:  # estan en el disco
                if vieja not in self._cola and vieja not in self._rapidos and vieja != self._haciendo:
                    del self._fichas[vieja]
            self._poner(r, guardar=True, desde=desde, bytes=bytes_ or r["bytes"])
        if not r["listo"] and time.time() - self._uso.get("ultimo", 0) < 30 * 86400:  # lo usa: se va adelantando
            self._empezar(r)
        return clave

    def pedir(self, clave, desde):
        """El subtitulo, para entregar ya mismo: el definitivo si esta, y si no lo mejor que haya, con un cartel. None si no se conoce.
        La tele lo vuelve a pedir sola cada vez que se adelanta o se retrocede el video: asi le llega el definitivo."""
        r = self._ficha(clave)
        if r is None:
            return None
        self._uso["ultimo"] = time.time()
        self.srv.write_json(os.path.join(self.carpeta, "uso.json"), self._uso)
        self._poner(r, desde=desde, elegido=time.time())
        if not r["listo"]:
            self._empezar(r, elegido=True)
            fin = time.time() + ESPERA
            with self._cond:
                while time.time() < fin and not r["listo"] and not (r["rapido"] and (r["segura"] or r["paso"] not in ("", "buscando"))):
                    self._cond.wait(max(0.01, fin - time.time()))
        return self._mostrar(r)

    def acomodar_chino(self, clave, i, d):
        """El subtitulo chino numero i de los cuatro modos, a tiempo con el video si ya se pudo escuchar."""
        c = (self._ficha(clave) or {}).get("chino")
        if not c or c["i"] != i or not c["mapa"]:
            return d
        return {**d, "cues": mover(d["cues"], [Tramo(*t) for t in c["mapa"]])}

    def eligio_chino(self, clave, desde):
        """Eligio uno de los cuatro modos en chino: tambien se escucha el video, para ver si ese subtitulo va a tiempo."""
        r = self._ficha(clave)
        if r and not r["listo"] and r["chino"] is None and self.rd.conectado():
            self._poner(r, desde=desde)
            self._empezar(r)

    def _prepararse(self):
        """Recien conecto RealDebrid: se baja lo que hace falta para escuchar, si no estaba."""
        try:
            with self._oyente():
                pass
        except Exception as e:
            self.srv.log("Subtítulo a tiempo: no pude preparar lo que escucha:", repr(e)[:200])

    def estado(self):
        r = self._fichas.get(self._haciendo)
        return {"realdebrid": self.rd.estado(), "haciendo": " ".join(self.titulo(r["clave"])).strip() if r else ""}

    # ---- repartir el trabajo
    def _empezar(self, r, elegido=False):
        clave = r["clave"]
        with self._cond:
            if self._hilo is None:
                self._hilo = threading.Thread(target=self._trabajar, daemon=True)
                self._hilo.start()
            if clave not in self._rapidos and (not r["rapido"] or (r["frenado"] and time.time() > self._frenado)):
                r["rapido"] = False
                self._rapidos.add(clave)
                threading.Thread(target=self._rapido, args=(r,), daemon=True).start()
            if elegido:
                if clave != self._haciendo and (time.time() - r["probado"] > 20 or not r["a_pedido"]):
                    self._cola = [c for c in self._cola if c != clave] + [clave]
                    r["paso"] = ""
                    self._cond.notify_all()
            elif self.rd.conectado() and not r["probado"]:
                t = threading.Timer(12, self._solo, (clave,))  # puede que solo este mirando que hay
                t.daemon = True
                t.start()

    def _solo(self, clave):
        with self._cond:
            r = self._fichas.get(clave)
            if not r or self.srv.traductor.con_bateria():
                return
            if clave == self._ultima and clave not in self._cola and clave != self._haciendo and not r["listo"] and not r["probado"]:
                self._cola.insert(0, clave)
                self._cond.notify_all()

    def _ceder(self, r, sin_perder=False):
        """Lo ultimo que eligieron va primero. El que ya cedio no vuelve a sacar a otro, salvo donde no se pierde nada: si no, con dos
        televisores se frenarian uno al otro sin terminar nunca."""
        with self._cond:
            otro = self._fichas[self._cola[-1]] if self._cola else r
            if otro["elegido"] > r["elegido"] and (sin_perder or not otro["cedio"]):
                raise Cede

    def _trabajar(self):
        while True:
            with self._cond:
                while not self._cola:
                    self._cond.wait()
                self._haciendo = clave = self._cola.pop()
                r = self._fichas[clave]
            try:
                self._hacer(r)
            except Cede:
                with self._cond:
                    self._cola.insert(0, clave)
                    r.update(paso="", cedio=True)
            except Exception as e:
                self.srv.log("Subtítulo a tiempo: no pude:", re.sub(r"https?://\S+", "...", repr(e))[:300])
                self._poner(r, paso="no", motivo="no_pude", probado=time.time(), a_pedido=bool(r["elegido"]))
            else:
                r["cedio"] = False
            finally:
                with self._cond:
                    self._haciendo = ""
                    self._cond.notify_all()

    # ---- los subtitulos que hay
    def _hay(self, r):
        return {lengua(s.get("lang")) for s in self.srv.os_list(r["kind"], r["vid"]) if not self.srv.is_forced(s)} - {""}

    def _lista(self, r):
        """[(parecido, subtitulo)], primero los hechos para una version del video que se llame como el archivo."""
        subs = [s for s in self.srv.os_list(r["kind"], r["vid"]) if not self.srv.is_forced(s)]
        return sorted(((parecido(r["nombre"], s), s) for s in subs), key=lambda x: -x[0])

    def _opciones(self, r, leng, cuantos=8):
        """Los subtitulos en ese idioma, bajados."""
        return self._bajados([x for x in self._lista(r) if lengua(x[1].get("lang")) == leng][:cuantos])

    def _bajados(self, con_nota):
        with ThreadPoolExecutor(4) as h:
            lineas = list(h.map(lambda x: self._bajar(x[1]["url"], lengua(x[1].get("lang"))), con_nota))
        out, vistos = [], set()
        for (nota, s), x in zip(con_nota, lineas):
            huella = tuple((c["a"], c["lines"][0]) for c in x[5:40])
            if len(x) >= 20 and huella not in vistos:
                vistos.add(huella)
                out.append(Opcion(s, x, nota))
        return out

    def _versiones(self, r):
        """Los tiempos que puede tener el video, sin escucharlo: ver versiones(). Con pocos subtitulos suele alcanzar; si no, baja mas."""
        lista, out = self._lista(r), []
        suyas = [x for x in lista if lengua(x[1].get("lang")) == r["idioma"]][:7]
        for cuantos in (6, 16):
            van, mas = collections.Counter(), []
            for nota, s in lista:  # que no sean todos de un mismo idioma, ni el mismo subtitulo subido varias veces
                leng, cual = lengua(s.get("lang")), pistas(s.get("movieReleaseName") or "").simple or s["url"]
                if van[leng] < 3 and not van[leng, cual]:
                    van.update((leng, (leng, cual)))
                    mas.append((nota, s))
                    if len(mas) == cuantos:
                        break
            ya = {s["url"] for _, s in suyas}
            out = versiones(self._bajados(suyas + [x for x in mas if x[1]["url"] not in ya]))
            if len(lista) <= cuantos or (out and out[0].segura):
                break
        return out

    def _bajar(self, url, leng):
        with self._cond:
            if url in self._subs:
                self._subs.move_to_end(url)
                return self._subs[url]
        srv = self.srv
        if time.time() < self._frenado:
            return []
        try:
            x = sin_propaganda(srv.parse_srt(getattr(srv.download, "__wrapped__", srv.download)(url)))
        except Exception as e:  # uno que no baja no frena a los demas
            codigo = getattr(getattr(e, "response", None), "status_code", 0)
            srv.log("Subtítulo a tiempo: uno no bajó:", type(e).__name__, codigo or "")
            if codigo in (403, 429):  # OpenSubtitles frena a esta conexion por pedir mucho: insistir lo alarga
                self._frenado = time.time() + FRENO
            return []
        if leng == "zh":  # todo en simplificado, y sin el ingles que traen algunos
            t2s = srv.tools()["t2s"].convert
            x = [{**c, "lines": [t2s(l) for l in c["lines"] if srv.HAN.search(l)]} for c in x if srv.han_ratio([c])]
        if leng != srv.idioma():
            x = [c for c in x if palabras(RUIDO.sub(" ", " ".join(c["lines"])))]
        with self._cond:
            self._subs[url] = x
            while len(self._subs) > 80:
                self._subs.popitem(last=False)
        return x

    # ---- 1. enseguida, sin el video
    def _rapido(self, r):
        try:
            t0, vs, suyas = time.time(), self._versiones(r), self._opciones(r, r["idioma"], 7)
            va = next(((v, *t) for v in vs for t in [traduccion(v.lineas, suyas)] if t), None)
            sub, lineas = (va[1].sub, mover(va[1].lineas, va[2])) if va else (suyas[0].sub, suyas[0].lineas) if suyas else ({}, [])
            segura = bool(va) and va[0] is vs[0] and va[0].segura
            with self._cond:
                if lineas and r["como"] in ("", "version"):
                    self._poner(r, guardar=True, como="version", segura=segura, lineas=plano(lineas), archivo=sub.get("subtitleFileName") or "")
            if vs:
                self.srv.log(f"Subtítulo a tiempo: {r['vid']}: por la versión, {'seguro' if segura else 'dudoso'} ({vs[0].parte:.0%}, entre {len(vs)}), "
                             f"{time.time() - t0:.1f}s")
        except Exception as e:
            self.srv.log("Subtítulo a tiempo: sin el rápido:", repr(e)[:200])
        finally:
            with self._cond:
                self._rapidos.discard(r["clave"])
                self._poner(r, rapido=True, frenado=time.time() < self._frenado and not r["segura"])

    # ---- 2. con el video
    def _hacer(self, r):
        srv, t0, pedido = self.srv, time.time(), bool(r["elegido"])
        self._poner(r, paso="buscando", motivo="")
        titulo = " ".join(self.titulo(r["clave"])).strip()
        url, motivo = self._video(r)
        if url:
            try:
                f = fuente.ficha(url)
                self._poner(r, paso="escuchando")
                ref = None if r["escuchado"] or r["como"] == "escrito" else self._referencia(r, url, f)
                if ref:
                    como = self._terminar(r, ref)
                    return srv.log(f"Subtítulo a tiempo: {titulo}: {como}, {ref['como']}, {time.time() - t0:.0f}s")
                motivo = "no_coincide"
                self._poner(r, guardar=True, escuchado=True)
                if r["elegido"] and self._se_puede_escribir(f):
                    return self._escribir(r, url, f)
            except (RuntimeError, OSError, ValueError, subprocess.SubprocessError) as e:
                srv.log("Subtítulo a tiempo: no pude con el video:", re.sub(r"https?://\S+", "...", repr(e))[:300])
                motivo = "no_pude"
        with self._cond:
            while not r["rapido"]:
                self._cond.wait(30)
        if pedido and not r["como"]:  # no hay ninguno en el idioma del usuario: se traduce uno, con los tiempos que mas probablemente sean
            vs = self._versiones(r)
            for leng in ("en", "zh", *sorted(self._hay(r) - {"en", "zh", r["idioma"]})):
                suyas = self._opciones(r, leng) if vs else []
                t = traduccion(vs[0].lineas, suyas) if suyas else None
                if suyas and self._traducir(r, mover(t[0].lineas, t[1]) if t else suyas[0].lineas, leng):
                    self._poner(r, segura=bool(t) and vs[0].segura)
                    break
        if r["frenado"] and not r["como"]:
            motivo = "ocupado"
        if r["elegido"] and not pedido:  # lo eligio mientras tanto: ahora si, todo
            return self._hacer(r)
        srv.log(f"Subtítulo a tiempo: {titulo}: sin escuchar el video ({motivo}), {time.time() - t0:.0f}s")
        self._poner(r, guardar=True, paso="no", motivo=motivo, probado=time.time(), a_pedido=pedido)

    def _video(self, r):
        """(enlace para leer el video, por que no hay)"""
        p, titulo, motivo = fuente.Pedido(r["kind"], r["vid"], r["nombre"], r["bytes"]), self.titulo(r["clave"])[0], "sin_cuenta"
        if self.rd.conectado():
            motivo = "otra_conexion"
            if fuente.misma_conexion(r["desde"]):
                motivo = "no_encontrado"
                try:
                    url = self.rd.buscar(p, titulo)
                    if url:
                        return url, ""
                except (OSError, ValueError) as e:  # los errores de requests son OSError
                    self.srv.log("RealDebrid: no pude buscar:", re.sub(r"https?://\S+", "...", repr(e))[:200])
                    motivo = "no_pude"
        url = fuente.buscar_torrent(p, titulo) if r["elegido"] else None
        return url, "" if url else motivo

    def _referencia(self, r, url, f):
        """Escucha unos pedazos y encuentra el subtitulo que va con ellos: {"leng", "lineas" (ya a tiempo), "sub", "oido", "como"} o None."""
        hay, suyo = self._hay(r), r["idioma"]
        if not hay:
            return None
        textos = [t for t in f["texto"] if not t["forzado"] and lengua(t["lengua"]) in hay]
        texto = min(textos, key=lambda t: (lengua(t["lengua"]) != suyo, lengua(t["lengua"]) != "en", t["pista"]), default=None)

        def orden(a):  # el idioma original suele ser el que tiene subtitulos y no es el del usuario: el doblaje no dice lo mismo
            leng = lengua(a["lengua"])
            return a["comentario"], -(2 * (leng in hay) + a["comun"] - 1.5 * (leng == suyo)), a["pista"]

        audios = [a for a in sorted(f["audio"], key=orden) if not a["comentario"]] or f["audio"]
        guia = max((o.lineas for leng in {"en", suyo} & hay for o in self._opciones(r, leng, 5)), key=len, default=[])
        mbps = f["bytes"] * 8e-6 / f["dura"] if f["bytes"] and f["dura"] else 8
        largo = max(8.0, min(20.0, MB_POR_PEDAZO * 8 / mbps))
        lugares = donde_escuchar(guia, f["dura"], 12, largo)
        hilos = (4 if mbps < 12 else 2 if mbps < 40 else 1) if url.startswith("https") else 1  # la tele, si baja por torrent, no da para mas
        for audio in audios[:2]:
            ref = self._oir_y_buscar(r, url, audio, texto, lugares, largo, hilos, hay)
            if ref:
                return ref
            texto = None  # ya se probo
        return None

    def _oir_y_buscar(self, r, url, audio, texto, lugares, largo, hilos, hay):
        srv, leng, modelo = self.srv, lengua(audio["lengua"]), None
        oido, escrito, sonidos, parar, h = [], [], [], threading.Event(), ThreadPoolExecutor(hilos)
        with contextlib.ExitStack() as pila:
            pila.callback(h.shutdown, wait=False, cancel_futures=True)
            pila.callback(parar.set)  # si se deja a medias, que no siga leyendo

            def leer(donde):
                return [(d, h.submit(fuente.pedazo, url, d, largo, audio["pista"], texto and texto["pista"], parar=parar)) for d in donde]

            def llegan(leyendo):
                """[(desde, sonido, subtitulos de adentro)]: los que se pudieron leer."""
                out = []
                for d, x in leyendo:
                    try:
                        so, crudo = x.result()
                        if len(so) < 5 * 16000:
                            raise RuntimeError("llegó muy poco")
                        out.append((d, so, crudo))
                    except (RuntimeError, OSError) as e:
                        srv.log("Subtítulo a tiempo: un pedazo no se pudo leer:", str(e)[:150])
                    self._ceder(r)
                return out

            for tanda in (lugares[::2], lugares[1::2]):
                t0, leyendo = time.time(), leer(tanda)
                if texto is None and modelo is None:
                    modelo = pila.enter_context(self._oyente())  # tarda en abrir: mientras, se va leyendo
                nuevos = llegan(leyendo)
                if len(nuevos) < len(tanda) / 2:
                    raise RuntimeError("no pude leer el video")
                if texto:  # el archivo trae subtitulos adentro: dicen lo mismo que se oye, con el momento justo, y sin escuchar nada
                    como = lengua(texto["lengua"])
                    dichos = lambda x: [(d, self._de_adentro(crudo, como)) for d, _, crudo in x if crudo]
                    escrito += dichos(nuevos)
                    ref = self._buscar(r, escrito, como)
                    if ref:
                        ref = self._afinar(ref, escrito, largo, lambda donde: dichos(llegan(leer(donde))))
                        return {**ref, "oido": escrito, "como": f"por los subtítulos de adentro ({como})"}
                    modelo = modelo or pila.enter_context(self._oyente())
                escuchar = lambda x: self._oir(modelo, [(d, so) for d, so, _ in x], leng) if x else []
                sonidos += [(d, so) for d, so, _ in nuevos]
                if not leng:
                    leng = self._que_idioma(modelo, sonidos)
                t1 = time.time()
                oido += escuchar(nuevos)
                srv.log(f"Subtítulo a tiempo: {len(nuevos)} pedazos de {largo:.0f}s ({leng}): leerlos {t1 - t0:.0f}s, escucharlos {time.time() - t1:.0f}s")
                ref = self._buscar(r, oido, leng) if leng in hay else None
                if ref:
                    ref = self._afinar(ref, oido, largo, lambda donde: escuchar(llegan(leer(donde))))
                    return {**ref, "oido": oido, "como": f"escuchando ({leng})"}
            # nada en el idioma que se habla, o nada que coincida: se busca lo mismo, traducido
            return self._buscar_traducido(r, modelo, sonidos, oido, leng, hay)

    def _de_adentro(self, crudo, leng):
        x = self.srv.parse_srt(crudo)
        if leng == "zh":
            t2s = self.srv.tools()["t2s"].convert
            x = [{**c, "lines": [t2s(l) for l in c["lines"]]} for c in x]
        pal, mom, _ = con_momento(x)
        return [(p, m, m + 0.1) for p, m in zip(pal, mom)]

    @contextlib.contextmanager
    def _oyente(self):
        """El modelo que pasa la voz a palabras. Mientras tanto la IA que traduce suelta la placa de video."""
        srv = self.srv
        with srv._whisper_lock, srv.placa_libre():
            modelo = srv.abrir_whisper()
            try:
                yield modelo
            finally:
                with contextlib.suppress(Exception):
                    modelo.model.unload_model()
                del modelo
                gc.collect()

    @staticmethod
    def _que_idioma(modelo, sonidos):
        votos = collections.Counter()
        for _, so in sonidos:
            cual, seguro, _ = modelo.detect_language(so)
            votos[cual] += seguro
        return votos.most_common(1)[0][0] if votos else ""

    def _oir(self, modelo, sonidos, leng, tarea="transcribe"):
        """[(desde, sonido)] -> [(desde, [(palabra, empieza, termina)])], en segundos del video. Pedazos de hasta 30 segundos, o uno solo
        largo; van todos en una pasada, que tarda la tercera parte."""
        import numpy as np
        from faster_whisper import BatchedInferencePipeline

        t2s = self.srv.tools()["t2s"].convert if leng == "zh" and tarea == "transcribe" else str
        cortes = np.cumsum([0] + [len(so) for _, so in sonidos]) / 16000
        que = {"vad_filter": True} if cortes[-1] > 30 * len(sonidos) else {
            "vad_filter": False, "clip_timestamps": [{"start": float(a), "end": float(b)} for a, b in zip(cortes, cortes[1:])]}
        for tanda in (8, 1):
            try:
                partes = list(BatchedInferencePipeline(modelo).transcribe(
                    np.concatenate([so for _, so in sonidos]), language=leng or None, task=tarea, word_timestamps=True,
                    condition_on_previous_text=False, batch_size=tanda, **que)[0])
                break
            except RuntimeError as e:  # no entra en la memoria de la placa
                if tanda == 1:
                    raise
                self.srv.log("Subtítulo a tiempo: de a uno:", str(e)[:120])
        out = [(desde, []) for desde, _ in sonidos]
        for p in partes:
            k = min(len(out) - 1, max(0, int(np.searchsorted(cortes, (p.start + p.end) / 2)) - 1))
            corre = sonidos[k][0] - float(cortes[k])
            out[k][1].extend((t2s(w.word), corre + float(w.start), corre + float(w.end)) for w in p.words or ())
        return out

    def _buscar(self, r, oido, leng):
        """El subtitulo en ese idioma que va con lo escuchado. Primero entre los mas parecidos; si no alcanza, entre todos."""
        ref, total = None, sum(lengua(s.get("lang")) == leng for s in self.srv.os_list(r["kind"], r["vid"]))
        for cuantos in (8, 16, 30):
            ref = referencia(oido, self._opciones(r, leng, cuantos))
            if cuantos >= total or (ref and ref[2] >= 0.5 and len(ref[1]) == 1):
                break
        return ref and {"leng": leng, "opcion": ref[0], "mapa": ref[1], "coincide": ref[2]}

    @staticmethod
    def _afinar(ref, oido, largo, mas):
        """El video tiene otro corte que el subtitulo: se escucha un poco mas, donde se habla. Entre los dos pedazos que rodean a cada
        salto, hasta saber bien donde esta; y otro mas del lado que se apoya en uno solo, que puede estar mal medido (se equivocan 0,1
        segundos, pero alguno llega a 0,8)."""
        lineas, t0, tardo = ref["opcion"].lineas, time.time(), 0.0
        letras = lambda desde: sum(len("".join(c["lines"])) for c in lineas if desde <= c["a"] / 1000 < desde + largo - 3)
        for _ in range(6):
            mapa, anclas, donde, t1 = ref["mapa"][:8], sorted(anclar(oido, lineas)), [], time.time()
            if len(mapa) < 2 or t1 - t0 + tardo > APURO:
                break

            def otro(medio, ancho, corre):
                cerca = [medio - largo / 2 + ancho * k / 6 for k in range(-6, 7)]
                cerca = [x for x in cerca if x > 0 and all(abs(x - d) > largo * 0.8 for d in [d for d, _ in oido] + donde)]
                if cerca:
                    donde.append(max(cerca, key=lambda x: (letras(x - corre), -abs(x - medio))))

            for t, sigue in zip(mapa, [*mapa[1:], None]):
                suyas = [a for a in anclas if t.desde <= a.sub and (sigue is None or a.sub < sigue.desde)]
                if len(suyas) == 1:
                    desde, hasta = llevar([t], t.desde), llevar([t], sigue.desde if sigue else lineas[-1]["b"] / 1000)
                    lado = max((desde, suyas[0].video), (suyas[0].video, hasta), key=lambda x: x[1] - x[0])
                    otro(sum(lado) / 2, (lado[1] - lado[0]) * 0.3, suyas[0].video - suyas[0].sub)
                despues = min((a for a in anclas if sigue and a.sub >= sigue.desde), default=None)
                if not suyas or not despues:
                    continue
                a, b = _duda(suyas[-1], despues)
                de, corre = llevar([t], a), (suyas[-1].video - suyas[-1].sub + despues.video - despues.sub) / 2
                ancho = llevar([sigue], b) - de  # lo que no se escucho, en segundos del video
                if sum(a < c["a"] / 1000 < a + ancho for c in lineas) > EN_DUDA:
                    for parte in (0.33, 0.67) if ancho > 250 else (0.5,):
                        otro(de + ancho * parte, ancho * 0.15, corre)
            if not donde:  # o ya se escucho ahi, y no se hablaba
                break
            oido += mas(donde)
            mapa, _, _ = trazar(anclar(oido, lineas), lineas)
            ref, tardo = {**ref, "mapa": mapa or ref["mapa"]}, time.time() - t1
        return ref

    def _en_otro(self, oido, leng, a):
        """Lo que se escucho, con la traduccion rapida (de "en" o "zh")."""
        frases = [(d, renglones(x)) for d, x in oido]
        textos = iter(self.srv.mt_lines([c["lines"][0] for _, x in frases for c in x], leng, a))
        return [(d, [(next(textos), c["a"] / 1000, c["b"] / 1000) for c in x]) for d, x in frases]

    def _buscar_traducido(self, r, modelo, sonidos, oido, leng, hay):
        if leng not in ("en", "zh"):  # Whisper pasa de cualquier idioma al ingles
            leng, oido, era = "en", self._oir(modelo, sonidos, leng, "translate"), leng
        else:
            era = leng
        for a in dict.fromkeys(("en", r["idioma"])):
            if a not in hay or a == era:
                continue
            dicho = oido if a == leng else self._en_otro(oido, leng, a)
            ref = self._buscar(r, dicho, a)
            if ref and len(ref["mapa"]) == 1:  # una traduccion coincide a medias: con saltos no es de fiar
                return {**ref, "oido": dicho, "como": f"escuchando ({era}) y buscando en {a}"}
        return None

    def _terminar(self, r, ref):
        """Con la referencia a tiempo, el subtitulo en el idioma del usuario. Devuelve como quedo, para el registro."""
        suyo, leng, original = r["idioma"], ref["leng"], ref["opcion"].lineas
        lineas = mover(original, ref["mapa"])
        self._chino(r, ref)
        sub = ref["opcion"].sub
        if leng != suyo:
            t = None
            for cuantos in (8, 30):
                t = t or traduccion(original, self._opciones(r, suyo, cuantos))
            if t:  # el corte del video ya se sabe donde esta, por lo que se escucho
                lineas, sub = mover(t[0].lineas, componer(t[1], ref["mapa"])), t[0].sub
            else:  # las lineas no empiezan juntas, pero quizas digan lo mismo
                ops = self._opciones(r, suyo, 30) if leng in ("en", "zh") else []
                x = referencia(self._en_otro(ref["oido"], leng, suyo), ops) if ops else None
                if x and len(x[1]) == 1:
                    lineas, sub = mover(x[0].lineas, x[1]), x[0].sub
                elif self._traducir(r, lineas, leng, listo=True):
                    return f"traducido de {leng}"
                else:
                    raise RuntimeError(f"no hay con que traducir de {leng}")
        corrido = [round(x.corrimiento, 1) for x in ref["mapa"]]
        self._poner(r, guardar=True, listo=True, paso="listo", como="a_tiempo", lineas=plano(lineas), archivo=sub.get("subtitleFileName") or "")
        return f"{len(lineas)} líneas, la referencia estaba corrida {corrido} s y coincide {ref['coincide']:.0%}"

    def _chino(self, r, ref):
        """Los cuatro modos en chino usan otro archivo: se mira cuanto hay que correrlo a el."""
        srv = self.srv
        try:
            i = srv.best_index(r["kind"], r["vid"])
            if i is None:
                return
            suyas = self._bajar(srv.zh_entries(r["kind"], r["vid"])[i]["url"], "zh")
            if ref["leng"] == "zh":
                anclas = anclar(ref["oido"], suyas)
                mapa = trazar(anclas, suyas)[0] if len(anclas) >= max(3, len(ref["oido"]) / 2) else []
            else:
                mapa, _, coincide = comparar(ref["opcion"].lineas, suyas)
                mapa = componer(mapa, ref["mapa"]) if coincide >= 0.4 else []
            if mapa and all(abs(llevar(mapa, x["a"] / 1000) - x["a"] / 1000) < 0.3 for x in suyas[::50]):
                mapa = []  # ya iba bien
            self._poner(r, guardar=True, chino={"i": i, "mapa": [list(t) for t in mapa]})
        except Exception as e:
            srv.log("Subtítulo a tiempo: no pude mirar el chino:", repr(e)[:200])

    # ---- 3. traducir, o escribirlo entero
    def _texto_nuevo(self, lineas, leng, idioma, traducidas=None):
        """Con la forma de los subtitulos chinos: `zh` es lo que hay que traducir y `py`, si tiene algo, que hace falta traducirlo."""
        out = []
        for k, c in enumerate(lineas):
            t = _para_traducir(c)
            if palabras(t):
                out.append({"a": c["a"], "b": c["b"], "zh": t, "py": "·", "pyc": "", "en": "", "en_src": "", "es": "", "es_src": ""})
                if leng == idioma:
                    out[-1].update({idioma: t, idioma + "_src": idioma})
                elif traducidas:
                    out[-1].update({idioma: traducidas[k], idioma + "_src": leng})
        return out

    def _guardar_texto(self, r, lineas, listo):
        """La traduccion rapida, y despues que la mejore la IA."""
        srv, suyo, donde = self.srv, r["idioma"], self.texto(r["clave"])
        d = {"v": srv.DATA_VERSION, "src": "arreglo:" + r["clave"], "ingles": {}, "maquina": [], suyo + "_done": True, "cues": lineas}
        with srv.klock(d["src"]):
            ya = {c["zh"]: c[suyo] for c in (srv.read_json(donde) or d)["cues"] if c.get(suyo + "_src") == "ia"}
            for c in lineas:
                if c["zh"] in ya:
                    c.update({suyo: ya[c["zh"]], suyo + "_src": "ia"})
            srv.write_json(donde, d)
        if listo and srv.ia_falta(d, suyo):
            srv.ia_pedir("arreglo", r["clave"], 0, suyo, 0)

    def _rapida(self, lineas, leng, suyo):
        """La traduccion de cada linea, en segundos; None si de ese idioma solo sabe la IA."""
        if leng in ("en", "zh") and leng != suyo:
            return self.srv.mt_lines([_para_traducir(c) for c in lineas], leng, suyo)
        return None

    def _traducir(self, r, lineas, leng, listo=False):
        rapida = self._rapida(lineas, leng, r["idioma"])
        if rapida is None and not (self.srv.ia_activa() and self.srv.ia.listo()):
            return False
        self._poner(r, paso="traduciendo")
        self._guardar_texto(r, self._texto_nuevo(lineas, leng, r["idioma"], rapida), True)
        self._poner(r, guardar=True, como="traducido", listo=listo, rapido=True, **({"paso": "listo"} if listo else {}))
        return True

    def _se_puede_escribir(self, f):
        """Hay que leer el archivo entero, y mas rapido que lo que tarda en verse."""
        return bool(f["dura"]) and f["bytes"] * 8e-6 / f["dura"] < 25

    def _escribir(self, r, url, f):
        """Por partes, y cada una queda para mirar apenas esta. Si se corto, sigue desde donde quedo."""
        srv, suyo, t0, dura, monta = self.srv, r["idioma"], time.time(), f["dura"], 8.0
        audio = next((a for a in f["audio"] if a["comun"] and not a["comentario"]), f["audio"][0])
        leng = lengua(audio["lengua"])
        ritmo = max(2.5, min(20.0, 45 / max(1, f["bytes"] * 8e-6 / dura)))  # sin sacarle internet a la tele
        todas = (srv.read_json(self.texto(r["clave"])) or {"cues": []})["cues"] if r["como"] == "escrito" else []
        hecho, corte = r["hasta"] / 1000 if todas else 0.0, todas[-1]["b"] / 1000 - 0.2 if todas else 0.0
        hasta = lambda a: dura if dura - a < 900 else a + (300 if a == 0 else 600)  # la primera es mas corta: la estan esperando

        def leer(a):
            """Se monta unos segundos con la anterior: la frase que quedo cortada en una esta entera en la otra."""
            desde, largo = max(0.0, a - monta), hasta(a) - max(0.0, a - monta)
            for vuelta in range(3):
                so, _ = fuente.pedazo(url, desde, largo, audio["pista"], None, 1800, ritmo, parar)
                if parar.is_set():
                    break
                if len(so) / 16000 > largo - 5 or (hasta(a) == dura and vuelta):  # el sonido puede terminar antes que la imagen
                    return desde, so
            raise RuntimeError("el video se corta al leerlo")

        self._poner(r, paso="escribiendo")
        h, parar = ThreadPoolExecutor(1), threading.Event()
        try:
            sigue = h.submit(leer, hecho)
            with self._oyente() as modelo:
                while hecho < dura:
                    while not wait([sigue], 1).done:
                        self._ceder(r)
                    (desde, so), fin = sigue.result(), hasta(hecho)
                    if fin < dura:
                        sigue = h.submit(leer, fin)
                    leng = leng or self._que_idioma(modelo, [(0, so[:16000 * 60]), (0, so[len(so) // 2:][:16000 * 60])])
                    directo = leng in ("en", "zh", suyo)  # del resto, Whisper lo pasa al ingles
                    dicho = self._oir(modelo, [(desde, so)], leng, "transcribe" if directo else "translate")[0][1]
                    nuevas = [c for c in renglones(dicho) if c["a"] / 1000 >= corte and (fin >= dura or c["b"] / 1000 < fin - 0.5)]
                    corte = nuevas[-1]["b"] / 1000 - 0.2 if nuevas else corte
                    hecho, de, listo = fin, leng if directo else "en", fin >= dura
                    todas += self._texto_nuevo(nuevas, de, suyo, self._rapida(nuevas, de, suyo))
                    self._guardar_texto(r, todas, listo)
                    self._poner(r, guardar=True, como="escrito", rapido=True, hasta=round(fin * 1000), listo=listo, paso="listo" if listo else "escribiendo")
                    if not listo:
                        self._ceder(r, sin_perder=True)
        finally:
            parar.set()
            h.shutdown(wait=False, cancel_futures=True)
        srv.log(f"Subtítulo a tiempo: {r['vid']}: escrito escuchando ({leng}), {len(todas)} líneas en {(time.time() - t0) / 60:.1f} min")

    # ---- lo que se ve en la tele
    def _mostrar(self, r):
        srv, suyo, dichos = self.srv, r["idioma"], AVISOS[r["idioma"]]
        lineas, aviso, cada, desde = [tuple(x) for x in r["lineas"]], "", 60, 0
        if r["como"] in ("traducido", "escrito"):
            d = srv.read_json(self.texto(r["clave"])) or {"cues": []}
            lineas = [(c["a"], c["b"], c[suyo]) for c in d["cues"] if c.get(suyo)]
            falta = len(srv.ia_falta(d, suyo)) if d["cues"] else 0
            if (r["listo"] or r["paso"] == "no") and falta:
                srv.ia_pedir("arreglo", r["clave"], 0, suyo, 0)
                if falta > 0.1 * len(d["cues"]) and srv.ia_activa() and srv.ia.listo():
                    aviso, cada = dichos["mejor"].format(n=max(2, srv.ia_minutes(falta))), 300
        if r["listo"] or aviso:
            pass
        elif r["como"] == "escrito":
            aviso, cada, desde = dichos["sigue"], 20, r["hasta"]
        elif r["paso"] == "escribiendo":
            aviso, cada = dichos["escribiendo"].format(n=3), 60 if lineas else 20
        elif r["paso"] == "traduciendo":
            aviso, cada = dichos["traduciendo"], 20
        elif lineas and r["segura"] and r["motivo"] != "no_coincide":  # se reconocio la version: va bien
            pass
        elif r["paso"] == "no":
            aviso, cada = (dichos.get(r["motivo"], dichos["no_pude"]), 600) if lineas else (dichos.get("nada_" + r["motivo"], dichos["nada"]), 20)
            if lineas:  # despues de tres videos ya lo sabe
                veces = self._uso.setdefault("avisos", {}).setdefault(r["motivo"] or "no_pude", [])
                if r["clave"] not in veces and len(veces) < 3:
                    veces.append(r["clave"])
                    srv.write_json(os.path.join(self.carpeta, "uso.json"), self._uso)
                aviso = aviso if r["clave"] in veces else ""
        else:
            aviso, cada = (dichos["escuchando"], 60) if lineas else (dichos["preparando"], 20)
        if aviso:
            lineas = con_avisos(lineas, aviso, cada, desde + 3 * 3600000 if desde or not lineas else 0, desde)
        return "\n".join(f"{k}\n{srv.fmt_time(a)} --> {srv.fmt_time(b)}\n{t}\n" for k, (a, b, t) in enumerate(lineas, 1))


def plano(lineas):
    """Para guardar: [(empieza, termina, texto)]."""
    return [[c["a"], c["b"], "\n".join(c["lines"])] for c in lineas]
