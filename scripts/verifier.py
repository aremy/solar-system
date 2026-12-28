#!/usr/bin/env python3
"""Vérifie le livre avant publication (Python 3.9+, sans dépendance).

    python scripts/verifier.py            contrôles locaux
    python scripts/verifier.py --liens    contrôle aussi les liens externes
"""
import re
import struct
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
SITE = "https://aremy.github.io/solar-system-book/"
VIDES = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link",
         "meta", "source", "track", "wbr"}


class Livre(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.liens, self.images, self.fichiers = [], [], [], []
        self.pile, self.erreurs = [], []

    def handle_starttag(self, balise, attributs):
        a = dict(attributs)
        ligne = self.getpos()[0]
        if balise not in VIDES:
            self.pile.append((balise, ligne))
        if "id" in a:
            self.ids.append(a["id"])
        if balise == "a" and a.get("href"):
            self.liens.append((ligne, a["href"]))
        if balise == "img":
            self.images.append((ligne, a))
            self.fichiers.append((ligne, a.get("src") or ""))
        if balise == "script" and a.get("src"):
            self.fichiers.append((ligne, a["src"]))
        if balise == "link":
            self.fichiers.append((ligne, a.get("href") or ""))
        if balise == "meta" and a.get("property") == "og:image":
            self.fichiers.append((ligne, a.get("content") or ""))

    def handle_endtag(self, balise):
        if self.pile and self.pile[-1][0] == balise:
            self.pile.pop()
        else:
            self.erreurs.append(f"ligne {self.getpos()[0]} : </{balise}> inattendu")


def taille_jpeg(chemin):
    """Largeur et hauteur lues dans l'en-tête JPEG."""
    d = chemin.read_bytes()
    i = 2
    while i + 9 < len(d) and d[i] == 0xFF:
        if d[i + 1] in (0xC0, 0xC1, 0xC2):
            h, l = struct.unpack(">HH", d[i + 5:i + 9])
            return l, h
        i += 2 + struct.unpack(">H", d[i + 2:i + 4])[0]
    raise ValueError(f"JPEG illisible : {chemin.name}")


def tester(url):
    """Renvoie (url, état) ; état vaut None si le lien répond."""
    etat = None
    for _ in range(2):
        try:
            requete = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (link check)"})
            with urllib.request.urlopen(requete, timeout=12):
                return url, None
        except urllib.error.HTTPError as e:
            etat = e.code
            if e.code < 500:
                break
        except Exception as e:
            etat = type(e).__name__
    return url, etat


def main():
    livre = Livre()
    livre.feed((RACINE / "index.html").read_text(encoding="utf-8"))
    erreurs = livre.erreurs
    erreurs += [f"ligne {l} : <{b}> jamais fermé" for b, l in livre.pile]
    erreurs += [f"identifiant en double : {i}" for i in sorted(set(livre.ids)) if livre.ids.count(i) > 1]

    for ligne, href in livre.liens:
        if href.startswith("#"):
            if href[1:] not in livre.ids:
                erreurs.append(f"ligne {ligne} : ancre inconnue {href}")
        elif not href.startswith("https://"):
            erreurs.append(f"ligne {ligne} : lien à vérifier {href}")

    utilises = set()
    for ligne, ref in livre.fichiers:
        chemin = ref[len(SITE):] if ref.startswith(SITE) else ref
        if not chemin:
            continue
        utilises.add(chemin)
        # Comparaison sur les noms réels : GitHub Pages distingue la casse, pas Windows.
        if chemin not in {f.relative_to(RACINE).as_posix() for f in (RACINE / chemin).parent.glob("*")}:
            erreurs.append(f"ligne {ligne} : fichier introuvable {ref}")

    for ligne, a in livre.images:
        src = a.get("src") or ""
        if not a.get("alt"):
            erreurs.append(f"ligne {ligne} : texte alternatif manquant pour {src}")
        fichier = RACINE / src
        if fichier.is_file() and fichier.suffix == ".jpg":
            reel = taille_jpeg(fichier)
            if (a.get("width"), a.get("height")) != tuple(map(str, reel)):
                erreurs.append(f"ligne {ligne} : {src} mesure {reel[0]}x{reel[1]}, "
                               f"le HTML indique {a.get('width')}x{a.get('height')}")

    for f in sorted((RACINE / "images").iterdir()):
        if f"images/{f.name}" not in utilises:
            erreurs.append(f"image inutilisée : images/{f.name}")

    # Chaque source citée dans une légende doit figurer dans le tableau des crédits.
    html = (RACINE / "index.html").read_text(encoding="utf-8")
    corps, _, credits = html.partition('id="credits"')
    legendes = re.findall(r'<(?:figcaption|p class="credit")>(.*?)</(?:figcaption|p)>', corps, re.S)
    if len(legendes) != len(livre.images):
        erreurs.append(f"{len(livre.images)} images mais {len(legendes)} légendes créditées")
    for legende in legendes:
        sources = [u for u in re.findall(r'href="([^"]+)"', legende) if "creativecommons.org" not in u]
        if not sources:
            erreurs.append(f"légende sans source : {legende[:60]}…")
        erreurs += [f"source absente des crédits : {u}" for u in sources if u not in credits]

    if "--liens" in sys.argv:
        urls = sorted({h for _, h in livre.liens if h.startswith("https://")})
        with ThreadPoolExecutor(8) as pool:
            for url, etat in pool.map(tester, urls):
                if etat in (404, 410):
                    erreurs.append(f"lien mort ({etat}) : {url}")
                elif etat is not None:
                    print(f"à contrôler à la main ({etat}) : {url}")
        print(f"{len(urls)} liens externes testés")

    for e in erreurs:
        print("ERREUR", e)
    print(f"{len(livre.images)} images, {len(livre.liens)} liens, {len(erreurs)} erreur(s)")
    return bool(erreurs)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
