"""Interface text: English by default, French if Windows is in French (pure module).

The code calls ``tr("English text")``; translations live in ``FRENCH`` and missing ones fall back to English.
Set ``OBJECT_SELECT_LANG=en`` or ``fr`` to force a language.
"""
import ctypes
import os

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
    "GrabCut needs some background around the object. Draw a smaller selection, or use the AI version.":
        "GrabCut a besoin de voir du fond autour de l'objet. Trace une sélection plus petite, ou utilise la version IA.",
    "A library is missing or does not match this version of Krita. Install the plugin again.\n\n{}":
        "Une librairie manque ou ne correspond pas à cette version de Krita. Réinstalle le plugin.\n\n{}",
    "The AI model is missing: {}\nInstall the plugin again.":
        "Le modèle IA est absent : {}\nRéinstalle le plugin.",
    "Object Select failed: {}":
        "Object Select a échoué : {}",
}

_FRENCH_UI = _is_french()


def tr(text):
    return FRENCH.get(text, text) if _FRENCH_UI else text
