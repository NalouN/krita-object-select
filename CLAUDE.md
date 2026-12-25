# Object Select (krita-object-select)

Plugin Krita 5.3 (Windows) : l'utilisateur trace une sélection grossière, le plugin la resserre sur l'objet, avec une IA
locale (MobileSAM) ou par les couleurs (GrabCut). Licence MIT, public sur GitHub. README.md (anglais) et README.fr.md =
pages de présentation, à garder synchronisées et lisibles par un artiste qui ne code pas.

## Structure
- `krita_plugin/object_select/extension.py` : côté Krita (PyQt5, `krita`) : actions du menu, lecture de l'image et de la
  sélection, écriture du résultat, messages à l'utilisateur (`UserError`).
- `krita_plugin/object_select/docker.py` : panneau (sélection, masque, choix de la méthode et des calques, ligne de message). Appelle
  `ObjectSelectExtension.run` ; les raccourcis passent par `ACTIONS` et utilisent toujours l'IA, sauf l'action GrabCut.
- `krita_plugin/object_select/segmentation.py` : les deux méthodes et le calcul des ajustements, `adjust` (numpy, OpenCV, ONNX Runtime). N'importe ni Qt ni `krita`.
- `krita_plugin/object_select/adjust.py` : fenêtre « Ajuster la sélection ». La sélection ne change qu'à la fin : chaque
  `setSelection` ajoute une étape à l'historique.
- `krita_plugin/object_select/updates.py` : `VERSION` du plugin et recherche d'une version plus récente (API GitHub, une fois par
  jour au plus, quand le panneau s'affiche, silencieuse en cas d'échec). Le (!) est dans `docker.py`.
- `krita_plugin/object_select/texts.py` : traductions françaises (module pur).
- `krita_plugin/object_select.action` : raccourcis par défaut (Ctrl+Maj+O et Ctrl+Maj+M, libres dans Krita 5.3).
- `libs/` et `models/` dans ce dossier : remplis par `setup_dev.py` ou `install.ps1`, ignorés par Git.
- `vendor.json` : dépendances exactes (adresse + SHA-256), lues par `install.ps1` et par les outils. `python` = version de
  Python de Krita (`cp313` pour Krita 5.3).
- Zip de release : importable tel quel par Krita (*Import Python Plugin from File*, installation recommandée) ou installable
  avec `Install.bat`. `wheel_files` (`tools/_common.py`) en retire ce que le plugin ne charge jamais.
- `Install.bat` / `Uninstall.bat` : lancent `install.ps1` (à garder en ASCII ; messages anglais/français via `T`). En clone
  git, il lie le dossier du plugin (jonction) ; depuis le zip, il le copie avec le marqueur `.installed_by_object_select`.

## Déroulé
`_run` → `_work_area` (sélection + 15 % de marge, dans le document) → `_read_image` (projection en sRGB 8 bits, posée sur du
gris ; si l'utilisateur a choisi le calque actif, `_projection` masque les autres dans une copie du document) → `segmentation.grabcut` ou `MobileSam.segment` → `doc.setSelection`, ou
masque de transparence sur le calque actif. L'IA ne reçoit que le rectangle qui entoure la
sélection ; GrabCut utilise sa forme exacte et ne sélectionne rien en dehors.

## Outils de dev (n'importe quel Python 3.8+, sans paquet à installer)
- `python tools/setup_dev.py` : à lancer une fois après un clone (librairies et modèles).
- `python tools/run_tests.py [fichier]` : tests dans le Python de Krita, sans ouvrir sa fenêtre (environ 10 s). Marche
  aussi quand Krita est ouvert, et utilise le code du dépôt, pas la version installée.
- `python tools/segment_image.py image.png --box G H D B [--out x.png]` : aperçu des deux méthodes sur une image, pour
  étudier un mauvais résultat.
- `python tools/render_panel.py` : redessine l'image du panneau des README (`docs/images/panel*.png`). À relancer après un
  changement du panneau.
- `python tools/doctor.py [--logs 30]` : Krita, plugin installé, dépendances, activation, log.
- `python tools/make_release.py <version>` : zip dans `dist/`. Ensuite, `run_tests.py --zip dist/krita-object-select.zip`
  l'importe avec l'importeur de Krita et teste cette copie. `--zip https://...` la fait télécharger par Krita.
- `python tools/make_install_branch.py` : met le zip dans la branche locale `master` (un seul commit, remplacé à chaque fois).
  Elle sert à l'import depuis Internet : sous Windows, Krita refuse les liens de release (type autre que `application/zip`) et,
  pour une adresse GitHub, télécharge la branche `master`. Le code reste dans `main`.
- `tools/krita_side/krita_entry.py` est la partie exécutée dans Krita par `run_in_krita` (`tools/_common.py`).

## Agents
- `krita-api-researcher` : vérifier une API Krita ou une librairie dans la doc officielle avant de l'utiliser.
- `object-select-reviewer` : relire une modification et lancer les tests.

## Règles
- Ne pas renommer les actions `object_select_ai`, `object_select_mask` et `object_select_grabcut` : les raccourcis des utilisateurs en dépendent.
- Les librairies s'importent à la première utilisation, jamais au démarrage de Krita.
- En cas d'échec, la sélection de l'utilisateur reste intacte.
- Interface : `tr("English")` + français dans `texts.py` (un test le vérifie). Erreurs prévisibles = `UserError`, avec un
  message compréhensible par un artiste, à ajouter au tableau de dépannage des deux README.
- GitHub en anglais (code, README.md, CONTRIBUTING.md, CHANGELOG.md, releases) ; CLAUDE.md, agents et docs/TESTING.md en
  français.
- Nouvelle dépendance ou nouvelle version : `vendor.json` et THIRD_PARTY.md, puis `setup_dev.py` et `run_tests.py`.
- Tout changement visible par l'utilisateur ajoute une ligne à CHANGELOG.md (section « Unreleased »).
- Release : renommer « Unreleased » en numéro de version dans CHANGELOG.md, même numéro dans `VERSION` (`updates.py`), `render_panel.py` (l'image du panneau montre la version), `run_tests.py`, checklist de docs/TESTING.md,
  `make_release.py <version>`, `run_tests.py --zip dist/krita-object-select.zip`, `make_install_branch.py`. Ensuite, dans cet
  ordre : `git push --force origin master`, `run_tests.py --zip https://github.com/NalouN/krita-object-select` (l'import
  depuis Internet), push de `main` (les README demandent la branche en ligne), puis
  `gh release create v<version> dist/krita-object-select.zip --target main`. Garder ce nom de zip : les README pointent vers
  `releases/latest/download/krita-object-select.zip`.
- Ne rien publier (git push, release) sans le feu vert explicite de l'utilisateur.
- Ne pas lancer `Install.bat` ni fermer Krita sans demander : l'utilisateur travaille dedans.
