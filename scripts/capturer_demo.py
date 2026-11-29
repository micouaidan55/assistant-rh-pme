"""Refait le GIF de démo et les trois captures du README à partir des 5 exemples (aucun appel payant).

1. Lancer l'app : `uv run streamlit run app/main.py --server.headless true --server.port 8613`
2. Puis : `uv run --with playwright --with pillow python scripts/capturer_demo.py --port 8613`
   (la première fois : `uv run --with playwright python -m playwright install chromium`).

Écrit `docs/demo.gif` et `docs/captures/{reponse_citee,conflit_tranche,refus}.jpg`. Seuls les boutons
d'exemple sont cliqués : les réponses viennent de `secteurs/cabinet_dentaire/exemples.json`, sans Claude
ni Voyage.
"""

import argparse
import io
from pathlib import Path

from PIL import Image
from playwright.sync_api import Page, sync_playwright

RACINE = Path(__file__).resolve().parents[1]
DOCS = RACINE / "docs"
LARGEUR, HAUTEUR = 1400, 900  # assez large pour la réponse et les sources côte à côte
LARGEUR_GIF = 1100
LARGEUR_CAPTURE = 1000
CACHER = ("[data-testid='stToolbar'],[data-testid='stDecoration'],[data-testid='stStatusWidget'],"
          "[data-testid='stHeader']{display:none!important}")

SIMPLE = "Une assistante présente depuis 3 ans"
CONFLIT = "se pacse"
REFUS = "taux de TVA"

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


def _capture(page: Page, nom: str) -> None:
    """Zone question + réponse + sources (même cadre pour les trois), réduite à 1000 px de large."""
    page.set_viewport_size({"width": LARGEUR, "height": 1100})
    question = page.get_by_text("Question :").first
    page.evaluate(f"y => ({_DEFILANT})().scrollTo(0, y)", _haut_de(page, question) - 16)
    page.wait_for_timeout(400)
    zone = {"x": 64, "y": question.bounding_box()["y"] - 16, "width": LARGEUR - 128, "height": 890}
    image = Image.open(io.BytesIO(page.screenshot(clip=zone))).convert("RGB")
    image = image.resize((LARGEUR_CAPTURE, round(image.height * LARGEUR_CAPTURE / image.width)), Image.LANCZOS)
    (DOCS / "captures").mkdir(parents=True, exist_ok=True)
    image.save(DOCS / "captures" / f"{nom}.jpg", quality=85, optimize=True)
    page.set_viewport_size({"width": LARGEUR, "height": HAUTEUR})


def _ecrire_gif(images: list) -> None:
    hauteur = round(HAUTEUR * LARGEUR_GIF / LARGEUR)
    cadres = [im.resize((LARGEUR_GIF, hauteur), Image.LANCZOS).quantize(colors=128, method=Image.MEDIANCUT)
              for im, _ in images]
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
        images.append((_image(page), 2000))

        # 1. Réponse simple citée, source dépliée avec le passage surligné.
        _cliquer_exemple(page, SIMPLE, images)
        images.append((_image(page), 1800))
        _ouvrir_source(page, "[1]")
        images.append((_image(page), 3500))
        _capture(page, "reponse_citee")

        # 2. Conflit tranché : accord d'entreprise contre convention, L2253-3 cité.
        _cliquer_exemple(page, CONFLIT, images)
        images.append((_image(page), 2500))
        _ouvrir_source(page, "[1]")
        images.append((_image(page), 3000))
        _capture(page, "conflit_tranche")
        _ouvrir_source(page, "[1]")  # refermer l'accord pour montrer L2253-3
        resume = _ouvrir_source(page, "[3]")
        _defiler_vers(page, _haut_de(page, page.get_by_text("Question :").first) - 20, images, pas=2)
        resume.scroll_into_view_if_needed()
        page.wait_for_timeout(300)
        images.append((_image(page), 3000))

        # 3. Refus hors sujet (TVA), sans appel à Claude.
        _cliquer_exemple(page, REFUS, images)
        images.append((_image(page), 3500))
        _ouvrir_source(page, "Textes consultés")
        _capture(page, "refus")

        # 4. Onglet Évaluation.
        _defiler_vers(page, 0, images, pas=4)
        page.get_by_role("tab", name="Évaluation").click()
        page.mouse.move(5, 5)  # sinon la barre d'outils du tableau apparaît sous la souris
        page.get_by_text("Modèle retenu").first.wait_for()
        page.wait_for_timeout(1500)
        images.append((_image(page), 1500))
        _defiler_vers(page, _haut_de(page, page.get_by_text("Avant tout réglage").first) - 20, images)
        images.append((_image(page), 4500))
        navigateur.close()

    _ecrire_gif(images)
    total = sum(d for _, d in images) / 1000
    print(f"{len(images)} images, {total:.1f} s, {(DOCS / 'demo.gif').stat().st_size / 1e6:.2f} Mo")


if __name__ == "__main__":
    main()
