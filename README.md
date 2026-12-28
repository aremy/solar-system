# Le Système solaire — Un voyage de la lumière aux confins

Un livre illustré, en français, pour comprendre le Soleil, les planètes, leurs lunes et les confins du Système solaire.

**Lire le livre : <https://aremy.github.io/solar-system-book/>**

Le bouton « Imprimer / PDF » produit une version A5. Pour conserver la couverture et les fonds colorés, activez « Graphiques d'arrière-plan » dans la fenêtre d'impression.

## Organisation

| Chemin | Rôle |
| --- | --- |
| `index.html` | Le texte du livre, une `<section>` par chapitre |
| `css/style.css` | La mise en page, à l'écran et à l'impression (`@media print`) |
| `js/audience.js` | La mesure d'audience et le choix sur les cookies |
| `images/` | Les images, redimensionnées pour la lecture |
| `scripts/verifier.py` | Les contrôles exécutés avant chaque publication |
| `.github/workflows/` | La publication et le contrôle mensuel des liens |

Le site est statique, sans dépendance ni étape de compilation.

## Modifier le livre

1. Modifiez `index.html`, puis ouvrez-le dans un navigateur.
2. Lancez les contrôles (Python 3.9 ou plus récent) :

   ```sh
   python scripts/verifier.py
   ```

3. Poussez sur `main`. GitHub Actions relance les contrôles, puis publie le site s'ils réussissent.

### Ajouter un chapitre

Ajoutez une `<section class="book-section" id="…">`, son entrée dans le sommaire (`<nav class="contents">`), et renumérotez les `chapter-number` suivants.

### Ajouter une image

1. Vérifiez que sa licence autorise la réutilisation.
2. Enregistrez-la en JPEG dans `images/`, 2000 px de large au maximum, avec un nom en minuscules sans accent.
3. Renseignez `alt`, `width`, `height` et `loading="lazy"`.
4. Indiquez le crédit et la source dans la légende **et** dans le tableau « Crédits des images ».

`images/partage.jpg` est l'aperçu affiché quand le lien est partagé. Il est recadré à partir de `saturne-cassini.jpg`.

## Entretien

- **Chaque mois**, le workflow « Vérifier les liens externes » échoue si un lien est mort. À lancer à la main : `python scripts/verifier.py --liens`.
- **Une fois par an**, relisez ce qui vieillit :
  - le nombre de lunes de Jupiter et de Saturne ;
  - l'état des missions : BepiColombo (Mercure), JUICE et Europa Clipper (Jupiter), Lucy (Troyens), Perseverance et le retour d'échantillons (Mars) ;
  - la frise « Quelques jalons ».

## Mesure d'audience

Google Analytics 4, seulement après accord du visiteur (`js/audience.js`, sur le modèle de `aremy/deputies`). L'identifiant est dans `ID`, en tête du fichier ; vide, il supprime la mesure et le bandeau. Hors du site publié, rien n'est envoyé : les événements se lisent dans `window.dataLayer`.

| Événement | Paramètre | Déclenché quand |
| --- | --- | --- |
| `page_view` | aucun | le livre s'ouvre |
| `chapter_viewed` | `chapter` | un chapitre reste 5 secondes au milieu de l'écran |
| `contents_used` | `chapter` | un lien du sommaire est cliqué |
| `reading_completed` | aucun | 80 % des chapitres ont été vus |
| `print_opened` | aucun | la fenêtre d'impression s'ouvre |
| `external_link_opened` | `external_site` | un lien externe est ouvert |

Dans GA4, sous *Administration* :

- **Dimensions personnalisées**, portée événement : `chapter` et `external_site`.
- **Événements clés** : `reading_completed` et `print_opened`.
- **Mesures améliorées** désactivées et **Google Signals** désactivé.
- **Conservation des données** : 14 mois.

Toute nouvelle donnée envoyée doit être ajoutée à la section « Confidentialité et cookies » du livre.

## GitHub Pages

Le site est servi depuis la branche `gh-pages`, que le workflow réécrit à chaque publication : ne la modifiez pas à la main. Le réglage correspondant est **Settings → Pages → Deploy from a branch → `gh-pages` / (root)**.

## Crédits et licences

Les images proviennent principalement de la NASA. Certaines sont sous licence CC BY ou CC BY-SA et exigent une attribution. Le détail, image par image, figure dans les [crédits du livre](https://aremy.github.io/solar-system-book/#credits).
