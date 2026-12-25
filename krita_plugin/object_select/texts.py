"""Interface text: English by default, French if Windows is in French (pure module).

The code calls ``tr("English text")``; translations live in ``FRENCH`` and missing ones fall back to English.
Set ``OBJECT_SELECT_LANG=en`` or ``fr`` to force a language.
"""
import ctypes
import html
import os
import re

LANG_FRENCH = 0x0C  # Windows primary language id


def _is_french():
    forced = os.environ.get("OBJECT_SELECT_LANG", "").lower()
    if forced:
        return forced.startswith("fr")
    try:
        return ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF == LANG_FRENCH
    except (AttributeError, OSError):
        return False


FRENCH = {
    "Object Select (AI)":
        "Object Select (IA)",
    "Object Select: Add Mask (AI)":
        "Object Select : ajouter un masque (IA)",
    "Selection":
        "Sélection",
    "Mask":
        "Masque",
    "Fit the selection to the object.":
        "Resserre la sélection sur l'objet.",
    "Mask the current layer with the object inside the selection.":
        "Ajoute au calque actif un masque qui ne montre que l'objet sélectionné.",
    "Fit the selection to the object, by colour.":
        "Resserre la sélection sur l'objet, par la couleur.",
    "Select the object":
        "Sélectionner l'objet",
    "Create a mask":
        "Créer un masque",
    "Adjust the selection...":
        "Ajuster la sélection...",
    "Grow, shrink, smooth or feather the selection, with a preview.":
        "Dilate, contracte, lisse ou adoucit la sélection, avec un aperçu.",
    "Adjust the selection":
        "Ajuster la sélection",
    "Grow / shrink":
        "Dilater / contracter",
    "Right: adds pixels all around. Left: removes some, for example to hide a line of background.":
        "À droite : ajoute des pixels tout autour. À gauche : en enlève, par exemple pour cacher un liseré de fond.",
    "Smooth":
        "Lisser",
    "Removes bumps and rounds the corners.":
        "Enlève les irrégularités et arrondit les angles.",
    "Feather":
        "Flouter les bords",
    "Makes the edge soft.":
        "Rend le bord progressif.",
    "Contrast":
        "Contraste",
    "Makes a soft edge harder.":
        "Rend plus net un bord flou.",
    "Red: not selected. Click the image to see it at full size.":
        "En rouge : non sélectionné. Clique sur l'image pour la voir en taille réelle.",
    "Red: not selected. Click the image to see all of it.":
        "En rouge : non sélectionné. Clique sur l'image pour la voir en entier.",
    "Red: not selected.":
        "En rouge : non sélectionné.",
    "Apply":
        "Appliquer",
    "Cancel":
        "Annuler",
    "Reset":
        "Réinitialiser",
    "Selection adjusted. Undo to go back.":
        "Sélection ajustée. Annule pour revenir en arrière.",
    "Nothing is left of the selection with these settings. It has not changed.":
        "Il ne reste rien de la sélection avec ces réglages. Elle n'a pas changé.",
    "Method":
        "Méthode",
    "AI":
        "IA",
    "Colours":
        "Couleurs",
    "Recognises objects. Best in most cases.":
        "Reconnaît les objets. Le meilleur choix dans la plupart des cas.",
    "Separates the object by its colours (GrabCut). Best when they differ from the background.":
        "Sépare l'objet par ses couleurs (GrabCut). Idéal quand elles tranchent avec le fond.",
    "Layers":
        "Calques",
    "Draw a rough selection around an object, then click a button.":
        "Trace une sélection grossière autour d'un objet, puis clique sur un bouton.",
    "Looking for the object...":
        "Recherche de l'objet...",
    "Done. If the result is not right, undo and try the other method.":
        "C'est fait. Si le résultat ne va pas, annule et essaie l'autre méthode.",
    "Version {} is available. Click to see how to update.":
        "La version {} est disponible. Clique pour voir comment mettre à jour.",
    "<p><b>Object Select {version} is available.</b> <a href='{page}'>What's new</a></p>"
    "<ol><li>Copy the address with the button below.</li>"
    "<li>Save your work and restart Krita.</li>"
    "<li>Open <b>Tools &gt; Scripts &gt; Import Python Plugin from Web...</b>, paste the address and "
    "answer <b>Yes</b> to the questions.</li>"
    "<li>Restart Krita again.</li></ol>":
        "<p><b>Object Select {version} est disponible.</b> <a href='{page}'>Nouveautés</a></p>"
        "<ol><li>Copie l'adresse avec le bouton ci-dessous.</li>"
        "<li>Enregistre ton travail et redémarre Krita.</li>"
        "<li>Ouvre <b>Outils &gt; Scripts &gt; Importer un module externe Python à partir d'Internet...</b>, colle "
        "l'adresse et réponds <b>Oui</b> aux questions.</li>"
        "<li>Redémarre Krita encore une fois.</li></ol>",
    "Copy the address":
        "Copier l'adresse",
    "Later":
        "Plus tard",
    "Object Mask":
        "Masque d'objet",
    "First click a layer in the Layers panel.":
        "Clique d'abord sur un calque dans le panneau Calques.",
    "All layers":
        "Tous les calques",
    "Current layer":
        "Calque actif",
    "Current layer and below":
        "Calque actif et dessous",
    "Layers used to find the object.":
        "Calques utilisés pour trouver l'objet.",
    "Krita could not add a mask to this layer.":
        "Krita n'a pas pu ajouter de masque à ce calque.",
    "No document is open.":
        "Aucun document ouvert.",
    "First draw a selection (rectangle or lasso) around the object.":
        "Trace d'abord une sélection (rectangle ou lasso) autour de l'objet.",
    "No object found. Try a selection that fits the object more closely.":
        "Aucun objet trouvé. Essaie une sélection plus proche de l'objet.",
    "The colour method (GrabCut) needs some background around the object. Draw a smaller selection, or use the AI.":
        "La méthode par couleurs (GrabCut) a besoin de voir du fond autour de l'objet. "
        "Trace une sélection plus petite, ou utilise l'IA.",
    "A library is missing or does not match this version of Krita. Install the plugin again.\n\n{}":
        "Une librairie manque ou ne correspond pas à cette version de Krita. Réinstalle le plugin.\n\n{}",
    "The AI needs Microsoft Visual C++, which is missing or too old on this computer. "
    "Install it (free), then restart Krita:\n{}\n\nThe colour method (GrabCut) works without it.":
        "L'IA a besoin de Microsoft Visual C++, absent ou trop ancien sur cet ordinateur. "
        "Installe-le (gratuit), puis redémarre Krita :\n{}\n\nLa méthode par couleurs (GrabCut) marche sans.",
    "The AI model is missing: {}\nInstall the plugin again.":
        "Le modèle IA est absent : {}\nRéinstalle le plugin.",
    "Object Select failed: {}":
        "Object Select a échoué : {}",
}

_FRENCH_UI = _is_french()


def tr(text):
    return FRENCH.get(text, text) if _FRENCH_UI else text


def as_html(message):
    """A message for a Qt widget, with web addresses that can be clicked."""
    message = html.escape(message, quote=False).replace("\n", "<br>")
    return re.sub(r"https://[^\s<]+", r'<a href="\g<0>">\g<0></a>', message)
