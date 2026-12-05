# -*- coding: utf-8 -*-
"""Générateur du site statique Ambien.

Relance : python _site\\generer.py   (ffmpeg/ffprobe dans le PATH, Pillow installé)
Scanne les dossiers, mesure les durées (cache durees.json), crée les miniatures manquantes,
trie (plus long → plus court, puis images par ordre alphabétique), écrit toutes les pages,
donnees.js, musique.html et videos.html (seulement s'il y a des vidéos), vérifie le contraste des 23 thèmes.
"""
import html
import json
import os
import re
import subprocess
import sys
from urllib.parse import quote

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

SITE = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(SITE)
MINI = os.path.join(SITE, "miniatures")
CACHE = os.path.join(SITE, "durees.json")
PAR_PAGE = 50

EXT = {
    "image": {"jpg", "jpeg", "png", "gif", "webp", "avif", "svg", "bmp"},
    "audio": {"mp3", "ogg", "wav", "flac", "m4a"},
    "video": {"mp4", "webm", "mov"},
    "3d": {"glb", "gltf", "obj", "fbx", "stl"},
}
IGNORER_DOSSIERS = {"_site", "node_modules"}
# Captures d'exemple jointes à la demande : pas des médias du site
IGNORER_FICHIERS = {"musique/curseur voulu.jpg", "musique/pellicule defilante automatiquement.jpg", "musique/theme.jpg"}

# Titre lisible par dossier (clé = chemin relatif à la racine)
TITRES = {
    "Ambien/Ambien_64_WEBP": "Ambien 64 px",
    "Ambien/Ambien_128_WEBP": "Ambien 128 px",
    "Ambien/Ambien_2048_WEBP": "Ambien 2048 px",
    "musique": "Musique",
}
SOUS_TITRES = {
    "Ambien/Ambien_64_WEBP": "Petites vignettes de matériaux, 64 × 64 px",
    "Ambien/Ambien_128_WEBP": "Sphères de matériaux, 128 × 128 px",
    "Ambien/Ambien_2048_WEBP": "Rendus haute définition, 2048 × 2048 px",
    "musique": "Les morceaux, du plus long au plus court",
}
ICONES = {"musique": "♫"}

POLICES = [
    ["Calligraphie", "'Segoe Script','Brush Script MT',cursive"],
    ["Georgia", "Georgia,'Times New Roman',serif"],
    ["Segoe UI", "'Segoe UI',system-ui,sans-serif"],
    ["Cambria", "Cambria,Georgia,serif"],
    ["Palatino Linotype", "'Palatino Linotype',Palatino,serif"],
    ["Trebuchet MS", "'Trebuchet MS',sans-serif"],
    ["Garamond", "Garamond,'Times New Roman',serif"],
    ["Verdana", "Verdana,Geneva,sans-serif"],
    ["Consolas", "Consolas,'Courier New',monospace"],
]

AVEC_VIDEOS = False  # posé par main() : bouton « Vidéos à la suite » seulement s'il existe des vidéos

DISPOSITIONS = ["grille", "masonry", "pellicule", "mosaique", "decalee", "serree"]


# ---------------------------------------------------------------- utilitaires
def e(s):
    return html.escape(str(s), quote=True)


def url(chemin):
    """Chemin relatif → URL encodée (espaces, accents, parenthèses)."""
    return "/".join(quote(p) for p in chemin.split("/"))


def poids(o):
    for u, d in (("Go", 1 << 30), ("Mo", 1 << 20), ("Ko", 1 << 10)):
        if o >= d:
            return f"{o / d:.1f} {u}".replace(".", ",")
    return f"{o} o"


def mmss(s):
    s = int(round(s or 0))
    return f"{s // 60}:{s % 60:02d}"


def ancre(nom):
    return "m-" + re.sub(r"[^a-z0-9]+", "-", os.path.splitext(nom)[0].lower()).strip("-")


def type_de(nom):
    x = nom.rsplit(".", 1)[-1].lower() if "." in nom else ""
    for t, s in EXT.items():
        if x in s:
            return t
    return None


# ---------------------------------------------------------------- scan
def scanner():
    dossiers = {}
    for base, sous, fichiers in os.walk(RACINE):
        sous[:] = sorted(d for d in sous if d not in IGNORER_DOSSIERS and not d.startswith("."))
        rel = os.path.relpath(base, RACINE).replace("\\", "/")
        if rel == ".":
            continue  # pas de médias à la racine
        medias = []
        for f in sorted(fichiers, key=str.lower):
            if f.startswith(".") or f"{rel}/{f}" in IGNORER_FICHIERS:
                continue
            t = type_de(f)
            if t:
                p = os.path.join(base, f)
                medias.append({"dossier": rel, "nom": f, "chemin": f"{rel}/{f}", "type": t, "taille": os.path.getsize(p)})
        if medias:
            dossiers[rel] = medias
    return dossiers


def durees(dossiers):
    try:
        cache = json.load(open(CACHE, encoding="utf-8"))
    except Exception:
        cache = {}
    neuf = {}
    for medias in dossiers.values():
        for m in medias:
            if m["type"] not in ("audio", "video"):
                continue
            c = cache.get(m["chemin"])
            if c and c[0] == m["taille"]:
                d = c[1]
            else:
                r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                    os.path.join(RACINE, m["chemin"])], capture_output=True, text=True)
                try:
                    d = float(r.stdout.strip())
                except ValueError:
                    d = 0.0
            m["duree"] = d
            neuf[m["chemin"]] = [m["taille"], d]
    json.dump(neuf, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def miniatures(dossiers):
    """Vidéos : image à 3 s (ffmpeg). Grandes images (> 512 px) : réduction 384 px (Pillow) pour les grilles et pellicules."""
    from PIL import Image
    os.makedirs(MINI, exist_ok=True)
    crees = 0
    for medias in dossiers.values():
        for m in medias:
            src = os.path.join(RACINE, m["chemin"])
            nom = re.sub(r"[\s()]+", "", m["chemin"].replace("/", "__"))
            if m["type"] == "video":
                dest = os.path.join(MINI, os.path.splitext(nom)[0] + ".jpg")
                if not os.path.exists(dest):
                    subprocess.run(["ffmpeg", "-v", "error", "-ss", "3", "-i", src, "-frames:v", "1", "-vf",
                                    "scale=270:480:force_original_aspect_ratio=increase,crop=270:480", "-q:v", "5", dest])
                    crees += 1
                m["mini"] = "_site/miniatures/" + os.path.basename(dest)
            elif m["type"] == "image" and not m["nom"].lower().endswith(".svg"):
                with Image.open(src) as im:
                    m["dims"] = im.size
                    if max(im.size) > 512:
                        dest = os.path.join(MINI, os.path.splitext(nom)[0] + ".webp")
                        if not os.path.exists(dest):
                            im.thumbnail((384, 384))
                            im.save(dest, "WEBP", quality=82)
                            crees += 1
                        m["mini"] = "_site/miniatures/" + os.path.basename(dest)
    return crees


def trier(medias):
    longs = sorted([m for m in medias if m.get("duree")], key=lambda m: -m["duree"])
    autres = sorted([m for m in medias if not m.get("duree")], key=lambda m: m["nom"].lower())
    return longs + autres


# ---------------------------------------------------------------- gabarits
def tete(racine, titre, lecteur=None):
    polices = json.dumps(POLICES, ensure_ascii=False)
    attr = f' data-lecteur="{lecteur}"' if lecteur else ""
    return f"""<!DOCTYPE html>
<html lang="fr" data-racine="{racine}"{attr}>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titre)}</title>
<script>
window.POLICES={polices};
(function(){{var d=document.documentElement,t=null,p=null;try{{t=localStorage.getItem('theme');p=localStorage.getItem('police')}}catch(x){{}}
if(!t)t=(window.matchMedia&&matchMedia('(prefers-color-scheme: dark)').matches)?'sombre':'clair';d.setAttribute('data-theme',t);
for(var i=0;i<POLICES.length;i++)if(POLICES[i][0]===p)d.style.setProperty('--police',POLICES[i][1]);}})();
</script>
<link rel="canonical" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/">
<link rel="icon" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/favicondepascal.png" type="image/png">
<link rel="icon" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/favicondepascal.ico" type="image/x-icon">
<link rel="stylesheet" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/style.css">
<link rel="stylesheet" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/basedusite.css">
<script src="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/script.js" defer></script>
<script src="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/menu.js" defer></script>
<!-- Nos fichiers APRÈS les externes : ils ont le dernier mot -->
<link rel="stylesheet" href="{racine}_site/site.css">
<script src="{racine}_site/donnees.js" defer></script>
<script src="{racine}_site/site.js" defer></script>
"""


def barres(racine):
    bouton_videos = '  <button id="btn-videos" type="button">▶ Vidéos à la suite</button>\n' if AVEC_VIDEOS else ""
    return f"""<nav class="social-menu" aria-label="Réseaux sociaux">
  <ul>
    <li><a href="https://fr.pinterest.com/pascal509/mes-tableaux-tous-genre/" target="_blank" rel="noopener">Pinterest</a></li>
    <li><a href="https://www.flickr.com/photos/delfossepascal" target="_blank" rel="noopener">Flickr</a></li>
    <li><a href="https://www.tumblr.com/lestoilesdepascal" target="_blank" rel="noopener">Tumblr</a></li>
    <li><a href="https://x.com/PascalDelfossee" target="_blank" rel="noopener">X</a></li>
    <li><a href="https://www.youtube.com/c/DelfossePascal" target="_blank" rel="noopener">YouTube</a></li>
  </ul>
</nav>
<header class="toolbar">
  <button id="btn-musique" type="button">♫ Musique</button>
{bouton_videos}  <button id="btn-police" type="button">Aa Calligraphie</button>
  <a id="btn-accueil" href="{racine}index.html">⌂ Accueil</a>
  <button id="btn-themes" type="button" aria-expanded="false" aria-controls="panneau-themes">◐ Thèmes</button>
  <div id="panneau-themes" hidden></div>
</header>
"""


def entete(titre, sous_titre):
    return f"""<section class="entete">
  <h1>{e(titre)}</h1>
  <p class="sous-titre">{e(sous_titre)}</p>
  <div class="laser" aria-hidden="true"></div>
</section>
"""


def ecrire(chemin, contenu):
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, "w", encoding="utf-8", newline="\n") as f:
        f.write(contenu)


def nom_page(n):
    return "index.html" if n == 1 else f"page-{n}.html"


def pagination(n, total, position):
    if total < 2:
        return ""
    h = [f'<nav class="pagination" aria-label="Pagination ({position})">']
    h.append(f'<a href="{nom_page(n - 1)}">‹ Précédent</a>' if n > 1 else '<span aria-disabled="true">‹ Précédent</span>')
    for k in range(1, total + 1):
        h.append(f'<a href="{nom_page(k)}" aria-current="page">{k}</a>' if k == n else f'<a href="{nom_page(k)}">{k}</a>')
    h.append(f'<a href="{nom_page(n + 1)}">Suivant ›</a>' if n < total else '<span aria-disabled="true">Suivant ›</span>')
    return "\n".join(h) + "</nav>\n"


def carte(m, petit):
    nom = m["nom"]
    src = url(nom)
    taille = poids(m["taille"])
    if m["type"] == "image":
        vign = url(os.path.relpath(os.path.join(RACINE, m["mini"]), os.path.join(RACINE, m["dossier"])).replace("\\", "/")) if m.get("mini") else src
        w, h = m.get("dims", (0, 0))
        dims = f'<span class="dims" data-fixe>{w} × {h} px</span>' if m.get("mini") else '<span class="dims">…</span>'
        return f"""<article class="media image" id="{ancre(nom)}">
  <button type="button" class="vignette" data-lb="{src}" data-type="image" data-nom="{e(nom)}" aria-label="Agrandir {e(nom)}"><img src="{vign}" alt="{e(os.path.splitext(nom)[0])}" loading="lazy"{' width="128" height="128"' if petit else ''}></button>
  <div class="infos"><strong>{e(nom)}</strong><span class="meta">{taille} · {dims}</span></div>
</article>"""
    if m["type"] == "video":
        poster = url("../" * m["dossier"].count("/") + "../" + m["mini"]) if m.get("mini") else ""
        return f"""<article class="media video" id="{ancre(nom)}">
  <video controls preload="metadata" src="{src}"{f' poster="{poster}"' if poster else ''}></video>
  <button type="button" class="agrandir" data-lb="{src}" data-type="video" data-poster="{poster}" data-nom="{e(nom)}">⤢ Agrandir</button>
  <div class="infos"><strong>{e(nom)}</strong><span class="meta">{taille} · <span class="dims">…</span> · <span class="duree">{mmss(m.get('duree'))}</span></span></div>
</article>"""
    if m["type"] == "audio":
        return f"""<li class="media audio" id="{ancre(nom)}">
  <div class="vinyle" aria-hidden="true"></div>
  <div><div class="infos"><strong>{e(nom)}</strong><span class="meta">{taille} · <span class="duree">{mmss(m.get('duree'))}</span></span></div>
  <audio controls preload="metadata" src="{src}"></audio></div>
</li>"""
    return f"""<article class="media autre" id="{ancre(nom)}">
  <a href="{src}" download>⬇ {e(nom)}</a><div class="infos"><span class="meta">{taille}</span></div>
</article>"""


AIDE = """<section class="bloc aide" aria-label="Aide">
  <p><strong>Comment faire ?</strong> Cliquez une image pour l’agrandir dans la visionneuse.
  Naviguez avec les boutons ← → ou les flèches du clavier, fermez avec × , un clic à côté ou <kbd>Échap</kbd>.</p>
  <p>Les morceaux se lisent avec leur lecteur ; le bouton <strong>♫ Musique</strong> ouvre un lecteur qui continue pendant la navigation.</p>
</section>
"""


def pages_dossier(rel, medias):
    racine = "../" * (rel.count("/") + 1)
    titre = TITRES.get(rel, rel.split("/")[-1].replace("_", " "))
    total = max(1, -(-len(medias) // PAR_PAGE))
    petit = all(m["type"] == "image" and max(m.get("dims", (999, 999))) <= 64 for m in medias)
    liens = {}
    for n in range(1, total + 1):
        lot = medias[(n - 1) * PAR_PAGE:n * PAR_PAGE]
        for m in lot:
            liens[m["chemin"]] = f"{rel}/{nom_page(n)}#{ancre(m['nom'])}"
        disp = DISPOSITIONS[(n - 1) % len(DISPOSITIONS)]
        if all(m["type"] == "audio" for m in lot):
            corps = '<ol class="liste-audio">\n' + "\n".join(carte(m, petit) for m in lot) + "\n</ol>"
        else:
            corps = f'<div class="galerie disposition-{disp}{" petit" if petit else ""}">\n' + "\n".join(carte(m, petit) for m in lot) + "\n</div>"
        sous = SOUS_TITRES.get(rel, "") + (f" — page {n} / {total}" if total > 1 else "")
        page = (tete(racine, f"{titre} — page {n}" if total > 1 else titre) + "</head>\n<body>\n" + barres(racine)
                + '<main id="contenu">\n' + entete(titre, sous) + AIDE + pagination(n, total, "haut")
                + corps + "\n" + pagination(n, total, "bas") + "</main>\n</body>\n</html>\n")
        ecrire(os.path.join(RACINE, rel, nom_page(n)), page)
    return total, liens


def echantillon(liste, n, decalage=0):
    if len(liste) <= n:
        return list(liste)
    pas = len(liste) / n
    return [liste[int(i * pas + decalage * pas) % len(liste)] for i in range(n)]


def vignette_racine(m):
    return m.get("mini") or m["chemin"]


def accueil(dossiers, liens, copeaux):
    nb = {t: sum(1 for ms in dossiers.values() for m in ms if m["type"] == t) for t in EXT}
    total = sum(m["taille"] for ms in dossiers.values() for m in ms)
    cases = []
    for rel, medias in dossiers.items():
        titre = TITRES.get(rel, rel)
        vids = [m for m in medias if m["type"] == "video"][:6]
        imgs = [m for m in medias if m["type"] == "image"]
        if vids:
            fond = '<div class="mosaique" aria-hidden="true">' + "".join(f'<img src="{url(m["mini"])}" alt="" loading="lazy">' for m in vids) + "</div>"
        elif imgs:
            ech = echantillon(imgs, 6, 0.5)
            fond = '<div class="mosaique" aria-hidden="true">' + "".join(f'<img src="{url(vignette_racine(m))}" alt="" loading="lazy">' for m in ech) + "</div>"
        else:
            fond = f'<div class="case-degrade" aria-hidden="true">{ICONES.get(rel, "✦")}</div>'
        types = {m["type"] for m in medias}
        mot = "morceaux" if types == {"audio"} else "vidéos" if types == {"video"} else "images" if types == {"image"} else "médias"
        large = " large" if len(medias) > 100 else ""
        cases.append(f"""<a class="case{large}" href="{url(rel)}/index.html">{fond}
  <span class="legende"><strong>{e(titre)}</strong>{len(medias)} {mot} · {poids(sum(m['taille'] for m in medias))}</span></a>""")
    cartes = "\n".join(f"""<a class="carte-pellicule" href="{url(liens[m['chemin']].split('#')[0])}#{liens[m['chemin']].split('#')[1]}"><div class="cadre"><img src="{url(vignette_racine(m))}" alt="{e(os.path.splitext(m['nom'])[0])}" loading="lazy"></div><span>{e(m['nom'])}</span></a>""" for m in copeaux)
    pres = (f"<p>Ce site rassemble <strong>{len(dossiers)} dossiers</strong> : <strong>{nb['image']} images</strong> de matériaux "
            f"(sphères de rendu en 64, 128 et 2048 px) et <strong>{nb['audio']} morceaux</strong> de musique, "
            f"soit <strong>{poids(total)}</strong> au total.</p>"
            "<p>Les images s’agrandissent d’un clic dans une visionneuse (flèches ← → et Échap). "
            "<strong>♫ Musique</strong> ouvre un lecteur dans sa propre fenêtre : la musique continue pendant que vous naviguez. "
            + ("<strong>▶ Vidéos à la suite</strong> ouvre le lecteur vidéo, " if AVEC_VIDEOS else "")
            + "<strong>Aa</strong> change la police, "
            "<strong>◐ Thèmes</strong> propose 23 ambiances. Tout fonctionne hors-ligne.</p>")
    page = (tete("./", "Ambien — matériaux et musique") + "</head>\n<body>\n" + barres("./") + '<main id="contenu">\n'
            + entete("Ambien — matériaux gravés au laser", "Bois, métal, pierre, tissu : des centaines de matières à explorer")
            + f'<section class="bloc presentation" aria-label="Présentation">{pres}</section>\n'
            + '<h2 class="titre-section">Les dossiers</h2>\n<section class="dossiers" aria-label="Les dossiers">\n' + "\n".join(cases) + "\n</section>\n"
            + '<h2 class="titre-section">Copeaux de pellicule</h2>\n<div class="pellicule" tabindex="0" aria-label="Copeaux de pellicule : faites défiler avec la molette ou les flèches">\n'
            + cartes + "\n</div>\n</main>\n</body>\n</html>\n")
    ecrire(os.path.join(RACINE, "index.html"), page)


def lecteur(nom, titre, element, medias, vide):
    pl = [{"t": os.path.splitext(m["nom"])[0], "s": url("../" + m["chemin"]), "o": round(m.get("duree", 0), 2), "z": mmss(m.get("duree"))}
          for m in sorted(medias, key=lambda m: -(m.get("duree") or 0))]
    balise = ('<audio id="audio" preload="metadata"></audio>' if element == "audio"
              else '<video id="video" playsinline preload="metadata"></video>')
    page = (tete("../", titre, lecteur=element)
            + f"<script>window.PLAYLIST={json.dumps(pl, ensure_ascii=False)};</script>\n"
            + '<script src="lecteur.js" defer></script>\n</head>\n<body>\n<main class="lecteur">\n'
            + f"<h1>{e(titre)}</h1>\n{balise}\n"
            + """<p id="titre-piste" aria-live="polite">—</p>
<div class="progression"><span id="temps-ecoule">0:00</span><input id="progression" type="range" min="0" max="1000" value="0" aria-label="Progression"><span id="temps-total">0:00</span></div>
<div class="commandes">
  <button type="button" id="btn-prec" aria-label="Précédent">⏮</button>
  <button type="button" id="btn-lecture" aria-label="Lecture">▶</button>
  <button type="button" id="btn-suiv" aria-label="Suivant">⏭</button>
  <button type="button" id="btn-alea" aria-pressed="false" aria-label="Aléatoire">🔀</button>
  <button type="button" id="btn-repet" aria-pressed="false" aria-label="Répéter la liste">🔁</button>
</div>
<label class="volume">🔊 Volume <input id="volume" type="range" min="0" max="1" step="0.01" value="1"> <span id="volume-val">100 %</span></label>
"""
            + f'<p id="vide" class="vide" hidden>{e(vide)}</p>\n<ol id="liste" class="playlist" aria-label="Liste de lecture"></ol>\n</main>\n</body>\n</html>\n')
    ecrire(os.path.join(SITE, nom), page)


# ---------------------------------------------------------------- contraste
def lum(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def ratio(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def verifier_contraste():
    css = open(os.path.join(SITE, "site.css"), encoding="utf-8").read()
    themes = re.findall(r'html\[data-theme="(\w+)"\],\.apercu-\w+\{--fond:(#\w+);--fond-carte:(#\w+);--texte:(#\w+);--accent1:(#\w+);--accent2:(#\w+);--bordure:(#\w+)\}', css)
    paires = [("texte/fond", 3, 1, 4.5), ("texte/carte", 3, 2, 4.5), ("acc1/fond", 4, 1, 4.5), ("acc1/carte", 4, 2, 4.5),
              ("fond/acc1", 1, 4, 4.5), ("acc2/fond", 5, 1, 3), ("curseur/fond", None, 1, 3)]
    echecs = []
    print("\nContraste (ratio WCAG) — seuil entre crochets")
    print("thème      " + " ".join(f"{p[0]:>13}" for p in paires))
    for t in themes:
        cells = []
        for nomp, a, b, seuil in paires:
            ca = "#ff2a55" if a is None else t[a]
            r = ratio(ca, t[b])
            ok = r >= seuil
            if not ok:
                echecs.append((t[0], nomp, round(r, 2)))
            cells.append(f"{r:>8.2f}[{seuil}]" + ("" if ok else "✗"))
        print(f"{t[0]:<10} " + " ".join(f"{c:>13}" for c in cells))
    fixes = [("Musique #2a1410/#f6c3cf", "#2a1410", "#f6c3cf", 4.5), ("Musique #2a1410/#f0cd72", "#2a1410", "#f0cd72", 4.5)]
    fixes += [(f"Vidéos #1f1020/{c}", "#1f1020", c, 4.5) for c in ("#ffb3c7", "#ffd98a", "#b9f0c2", "#a8dcff", "#d6c2ff")]
    fixes += [("Légende #fff7ea/#0c0806", "#fff7ea", "#0c0806", 4.5), ("Légende titre #ffd88a/#0c0806", "#ffd88a", "#0c0806", 4.5),
              ("Lightbox #fff7ea/#080604", "#fff7ea", "#080604", 4.5), ("Lightbox bouton #fff7ea/#2a1410", "#fff7ea", "#2a1410", 4.5),
              ("Message #fff7ea/#2a1410", "#fff7ea", "#2a1410", 4.5), ("Case dégradé #fff7ea/#a8442a", "#fff7ea", "#a8442a", 3)]
    for nomp, a, b, s in fixes:
        r = ratio(a, b)
        print(f"  {nomp:<34} {r:6.2f} [{s}] {'OK' if r >= s else '✗'}")
        if r < s:
            echecs.append(("fixe", nomp, round(r, 2)))
    print(f"→ {len(themes)} thèmes, {len(echecs)} échec(s)" + (f" : {echecs}" if echecs else ""))
    return echecs


# ---------------------------------------------------------------- principal
def main():
    global AVEC_VIDEOS
    dossiers = scanner()
    AVEC_VIDEOS = any(m["type"] == "video" for ms in dossiers.values() for m in ms)
    durees(dossiers)
    n = miniatures(dossiers)
    for rel in dossiers:
        dossiers[rel] = trier(dossiers[rel])
    dossiers = dict(sorted(dossiers.items(), key=lambda kv: list(TITRES).index(kv[0]) if kv[0] in TITRES else 99))
    print(f"Miniatures créées : {n}")

    liens, bilan = {}, []
    for rel, medias in dossiers.items():
        total, l = pages_dossier(rel, medias)
        liens.update(l)
        for k in range(1, total + 1):
            bilan.append((f"{rel}/{nom_page(k)}", len(medias[(k - 1) * PAR_PAGE:k * PAR_PAGE])))

    tous = [m for ms in dossiers.values() for m in ms]
    longs = sorted([m for m in tous if m.get("duree") and m.get("mini")], key=lambda m: -m["duree"])
    # Pas de vidéo : les pellicules montrent les rendus 2048 px (miniatures), échantillonnés sur tout l'alphabet
    images = [m for m in dossiers.get("Ambien/Ambien_2048_WEBP", []) if m.get("mini")] or [m for m in tous if m["type"] == "image"]
    pied = (longs + echantillon(images, 44))[:44]
    copeaux = (longs + echantillon(images, 24, 0.5))[:24]

    donnees = [{"n": os.path.splitext(m["nom"])[0], "i": url(vignette_racine(m)), "l": url(liens[m["chemin"]].split("#")[0]) + "#" + liens[m["chemin"]].split("#")[1]} for m in pied]
    ecrire(os.path.join(SITE, "donnees.js"), "/* Généré par generer.py — données de la pellicule défilante */\nwindow.DONNEES_PELLICULE = "
           + json.dumps(donnees, ensure_ascii=False, indent=0) + ";\n")
    accueil(dossiers, liens, copeaux)
    lecteur("musique.html", "♫ Musique", "audio", [m for m in tous if m["type"] == "audio"], "Aucune musique dans ce dossier")
    videos = [m for m in tous if m["type"] == "video"]
    if videos:
        lecteur("videos.html", "▶ Vidéos à la suite", "video", videos, "Aucune vidéo dans ce dossier")
    elif os.path.exists(os.path.join(SITE, "videos.html")):
        os.remove(os.path.join(SITE, "videos.html"))  # ancien lecteur devenu inutile

    print("\nPages produites :")
    print(f"  index.html  (accueil, {len(dossiers)} dossiers, {len(copeaux)} copeaux)")
    for p, k in bilan:
        print(f"  {p}  → {k} médias")
    print(f"  _site/musique.html → {sum(1 for m in tous if m['type'] == 'audio')} morceaux")
    print(f"  _site/videos.html → {len(videos)} vidéos" if videos else "  (aucune vidéo : pas de bouton ni de lecteur vidéo)")
    if verifier_contraste():
        sys.exit(1)


if __name__ == "__main__":
    main()
