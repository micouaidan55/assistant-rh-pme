"""Refait le GIF de démo et les six captures du README à partir des exemples des deux secteurs (aucun appel payant).

1. Lancer l'app : `uv run streamlit run app/main.py --server.headless true --server.port 8613`
2. Puis : `uv run --with playwright --with pillow python scripts/capturer_demo.py --port 8613`
   (la première fois : `uv run --with playwright python -m playwright install chromium`).

Écrit `docs/demo.gif` et `docs/captures/{reponse_citee,conflit_tranche,sous_le_capot,briques,boutique,refus}.jpg`.
Seuls les boutons d'exemple, le choix du secteur, les volets et les onglets sont cliqués : les réponses viennent de
`secteurs/<secteur>/exemples.json`, sans Claude ni Voyage.
"""

import argparse
import io
from pathlib import Path

from PIL import Image
from playwright.sync_api import Page, sync_playwright

RACINE = Path(__file__).resolve().parents[1]
DOCS = RACINE / "docs"
LARGEUR, HAUTEUR = 1400, 900  # assez large pour la réponse et les sources côte à côte
LARGEUR_GIF = 960
LARGEUR_CAPTURE = 1000
CACHER = ("[data-testid='stToolbar'],[data-testid='stDecoration'],[data-testid='stStatusWidget'],"
          "[data-testid='stHeader']{display:none!important}")

SIMPLE = "Une assistante présente depuis 3 ans"
CONFLIT = "se pacse"
BOUTIQUE = "Boutique en ligne"
CONFLIT_BOUTIQUE = "Les CGV prévoient un avoir"
REFUS_BOUTIQUE = "cotisations sociales"

# Le conteneur qui défile dans Streamlit (pas la fenêtre).
_DEFILANT = """() => [...document.querySelectorAll('*')].find(
    e => e.scrollHeight > e.clientHeight + 10 && ['auto', 'scroll'].includes(getComputedStyle(e).overflowY))"""


def _image(page: Page) -> Image.Image:
    return Image.open(io.BytesIO(page.screenshot())).convert("RGB")


def _defiler_vers(page: Page, y_cible: int, images: list, pas: int = 6, duree_ms: int = 90) -> None:
    """Défile en douceur jusqu'à `y_cible` (position dans le conteneur), une image par pas."""
    depart = page.evaluate(f"() => ({_DEFILANT})().scrollTop")
    for i in range(1, pas + 1):
        y = depart + (y_cible - depart) * i / pas
        page.evaluate(f"y => ({_DEFILANT})().scrollTo(0, y)", y)
        page.wait_for_timeout(60)
        images.append((_image(page), duree_ms))


def _haut_de(page: Page, locator) -> int:
    """Position de l'élément dans le conteneur qui défile."""
    return locator.evaluate(f"""e => {{
        const c = ({_DEFILANT})();
        return e.getBoundingClientRect().top - c.getBoundingClientRect().top + c.scrollTop; }}""")


def _cliquer_exemple(page: Page, texte: str, images: list) -> None:
    bouton = page.get_by_role("button", name=texte)
    _defiler_vers(page, max(0, _haut_de(page, bouton) - 380), images, pas=4)
    bouton.hover()
    page.wait_for_timeout(300)
    images.append((_image(page), 900))
    bouton.click()
    page.get_by_text("Question :").first.wait_for()
    page.wait_for_timeout(1200)
    _defiler_vers(page, _haut_de(page, page.get_by_text("Question :").first) - 20, images)


def _ouvrir_source(page: Page, texte: str):
    resume = page.locator("[data-testid='stExpander'] summary").filter(has_text=texte).first
    resume.click()
    page.wait_for_timeout(800)
    return resume


def _capture(page: Page, nom: str, repere=None, hauteur: int = 890) -> None:
    """Zone qui commence au repère (par défaut « Question : »), réduite à 1000 px de large."""
    page.set_viewport_size({"width": LARGEUR, "height": hauteur + 210})
    repere = repere or page.get_by_text("Question :").first
    page.evaluate(f"y => ({_DEFILANT})().scrollTo(0, y)", _haut_de(page, repere) - 16)
    page.wait_for_timeout(600)
    zone = {"x": 64, "y": repere.bounding_box()["y"] - 16, "width": LARGEUR - 128, "height": hauteur}
    image = Image.open(io.BytesIO(page.screenshot(clip=zone))).convert("RGB")
    image = image.resize((LARGEUR_CAPTURE, round(image.height * LARGEUR_CAPTURE / image.width)), Image.LANCZOS)
    (DOCS / "captures").mkdir(parents=True, exist_ok=True)
    image.save(DOCS / "captures" / f"{nom}.jpg", quality=85, optimize=True)
    page.set_viewport_size({"width": LARGEUR, "height": HAUTEUR})


def _onglet(page: Page, nom: str, attendre: str, images: list, duree_ms: int = 1500) -> None:
    _defiler_vers(page, 0, images, pas=3)
    page.get_by_role("tab", name=nom).click()
    page.mouse.move(5, 5)  # sinon la barre d'outils du tableau apparaît sous la souris
    page.get_by_text(attendre).first.wait_for()
    page.wait_for_timeout(1500)
    images.append((_image(page), duree_ms))


def _ecrire_gif(images: list) -> None:
    """Une seule palette pour toutes les images, sans tramage : d'une image à l'autre, seuls les pixels qui
    changent sont réécrits, ce qui garde le GIF sous 5 Mo."""
    hauteur = round(HAUTEUR * LARGEUR_GIF / LARGEUR)
    cadres = [im.resize((LARGEUR_GIF, hauteur), Image.LANCZOS) for im, _ in images]
    echantillon = cadres[::6]
    mosaique = Image.new("RGB", (LARGEUR_GIF, hauteur * len(echantillon)))
    for k, cadre in enumerate(echantillon):
        mosaique.paste(cadre, (0, hauteur * k))
    palette = mosaique.quantize(colors=128, method=Image.MEDIANCUT)
    cadres = [c.quantize(palette=palette, dither=Image.Dither.NONE) for c in cadres]
    cadres[0].save(DOCS / "demo.gif", save_all=True, append_images=cadres[1:], loop=0, optimize=True,
                   duration=[d for _, d in images])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--port", type=int, default=8613)
    args = parser.parse_args()
    images: list[tuple[Image.Image, int]] = []

    with sync_playwright() as p:
        navigateur = p.chromium.launch()
        page = navigateur.new_page(viewport={"width": LARGEUR, "height": HAUTEUR})
        page.goto(f"http://localhost:{args.port}")
        page.get_by_role("button", name=SIMPLE).wait_for()
        page.add_style_tag(content=CACHER)
        page.wait_for_timeout(1500)

        # 0. Hors GIF : réponse simple citée, source dépliée avec le passage surligné.
        _cliquer_exemple(page, SIMPLE, [])
        _ouvrir_source(page, "[1]")
        _capture(page, "reponse_citee")
        page.reload()
        page.get_by_role("button", name=SIMPLE).wait_for()
        page.add_style_tag(content=CACHER)
        page.wait_for_timeout(1500)
        images.append((_image(page), 2500))

        # 1. Cabinet dentaire, conflit tranché : accord d'entreprise contre convention, L2253-3 cité.
        _cliquer_exemple(page, CONFLIT, images)
        images.append((_image(page), 2500))
        _ouvrir_source(page, "[1]")
        images.append((_image(page), 2500))
        _capture(page, "conflit_tranche")
        _ouvrir_source(page, "[1]")  # refermer la source

        # 2. Sous le capot : les 7 étapes du calcul de cette réponse.
        capot = _ouvrir_source(page, "Sous le capot")
        _defiler_vers(page, _haut_de(page, capot) - 120, images)
        images.append((_image(page), 3000))
        _defiler_vers(page, _haut_de(page, page.get_by_text("5. Ce que Claude a reçu").first) - 120, images)
        images.append((_image(page), 2500))
        _capture(page, "sous_le_capot", capot, 1000)

        # 3. Ce que chaque brique apporte (cabinet dentaire).
        _onglet(page, "Ce que chaque brique apporte", "plusieurs briques", images, 2500)
        intro = page.get_by_text("plusieurs briques").first
        _capture(page, "briques", intro, 1000)
        _defiler_vers(page, _haut_de(page, intro) + 450, images)
        images.append((_image(page), 3500))

        # 4. Boutique en ligne : même moteur, autres documents ; conflit CGV / loi.
        _onglet(page, "Poser une question", "Exemples", images, 600)
        page.locator("[data-testid='stRadio'] label").filter(has_text=BOUTIQUE).click()
        page.get_by_role("button", name=CONFLIT_BOUTIQUE).wait_for()
        page.wait_for_timeout(1200)
        images.append((_image(page), 2500))
        _cliquer_exemple(page, CONFLIT_BOUTIQUE, images)
        images.append((_image(page), 3000))
        _ouvrir_source(page, "[2]")  # la loi (L221-24) qui écarte la clause des CGV
        images.append((_image(page), 2500))
        _capture(page, "boutique")

        # 5. Refus hors sujet, sans appel à Claude.
        _cliquer_exemple(page, REFUS_BOUTIQUE, images)
        images.append((_image(page), 3000))
        _ouvrir_source(page, "Textes consultés")
        _capture(page, "refus")

        # 6. Onglet Évaluation de la boutique : objectifs tenus et manqués.
        _onglet(page, "Évaluation", "Avant tout réglage", images)
        _defiler_vers(page, _haut_de(page, page.get_by_text("Avant tout réglage").first) - 20, images)
        images.append((_image(page), 4500))
        navigateur.close()

    _ecrire_gif(images)
    total = sum(d for _, d in images) / 1000
    print(f"{len(images)} images, {total:.1f} s, {(DOCS / 'demo.gif').stat().st_size / 1e6:.2f} Mo")


if __name__ == "__main__":
    main()
