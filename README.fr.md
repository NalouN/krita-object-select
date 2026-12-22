# Object Select pour Krita

[English](README.md) · **Français**

![Trace une sélection grossière, lance Object Select, puis masque ou détoure l'objet](docs/images/steps.fr.png)

**[⬇ Télécharger pour Windows](https://github.com/NalouN/krita-object-select/releases/latest/download/krita-object-select.zip)** · [Installation](#installation) · [Utilisation](#utilisation) ·
[En cas de problème](#en-cas-de-problème)

**Trace une sélection grossière autour d'un objet, et obtiens une sélection propre.**

Object Select est un plugin Krita gratuit et open source, proche de l'outil Sélection d'objet de Photoshop. Le résultat
est une sélection Krita normale : tu peux en faire un masque, détourer l'objet ou peindre à l'intérieur.

- **Deux méthodes.** Un petit modèle d'IA qui reconnaît les objets, et GrabCut, qui les sépare par la couleur.
- **Tout se passe sur ton ordinateur.** Pas de compte, rien n'est envoyé en ligne, pas besoin de carte graphique.
- **Travaille sur ce que tu vois.** L'objet peut être réparti sur plusieurs calques.

## Installation

Il faut Windows 10/11 et Krita **5.3** (testé avec la 5.3.1).

1. **[Télécharge krita-object-select.zip](https://github.com/NalouN/krita-object-select/releases/latest/download/krita-object-select.zip)**
   (environ 115 Mo, modèle d'IA compris) et décompresse-le (clic droit > *Extraire tout*).
2. Ferme Krita.
3. Double-clique sur **`Install.bat`**.

Tu peux ensuite supprimer le dossier décompressé.

- **Windows affiche un avertissement bleu ?** Le fichier n'est pas signé. Clique sur *Informations complémentaires >
  Exécuter quand même*. Le script est lisible : [install.ps1](install.ps1).
- **Mise à jour :** télécharge la dernière version et relance `Install.bat`.
- **Désinstallation :** double-clique sur `Uninstall.bat`.

## Utilisation

1. Trace une sélection autour de l'objet, au rectangle ou au lasso. Elle doit contenir l'objet en entier.
2. Lance **Outils > Scripts > Object Select (IA)**.
3. La sélection épouse maintenant l'objet.

**Pour faire un masque :** clic droit sur le calque, puis ajoute un masque de transparence. Krita le crée à partir de la
sélection.

**Pour aller plus vite :** donne-lui un raccourci dans *Configuration > Configurer Krita > Raccourcis clavier* (cherche
« Object Select »).

### Quelle version choisir ?

| | Idéal pour | Ce qu'elle fait de ta sélection |
|---|---|---|
| **IA** | La plupart des cas, les fonds chargés | Seul le rectangle qui l'entoure compte : une forme rapide suffit |
| **GrabCut** | Les objets dont les couleurs tranchent avec le fond | Ne sélectionne rien en dehors : un lasso proche de l'objet aide |

Si l'une donne un mauvais résultat, annule et essaie l'autre.

## Limites actuelles

- Un seul objet à la fois.
- Les détails fins comme les cheveux ou la fourrure ne sont pas détourés mèche par mèche.
- Windows uniquement.

## En cas de problème

| Message | Que faire |
|---|---|
| *Trace d'abord une sélection...* | Trace une sélection sur l'image avant de lancer le plugin. |
| *Aucun objet trouvé...* | Trace la sélection plus près de l'objet, ou essaie l'autre version. |
| *GrabCut a besoin de voir du fond...* | La sélection couvre toute l'image. Réduis-la, ou utilise la version IA. |
| *Une librairie manque...* ou *Le modèle IA est absent...* | Ferme Krita et relance `Install.bat`. |
| *Cette version de Krita n'est pas prise en charge...* (installeur) | Installe Krita 5.3. |
| Les entrées du menu sont absentes | Coche *Object Select* dans le gestionnaire de modules Python (*Configuration > Configurer Krita*), puis redémarre Krita. |

Pour le reste, ouvre une [issue](https://github.com/NalouN/krita-object-select/issues), en français ou en anglais.

Les informations pour les développeurs sont dans [CONTRIBUTING.md](CONTRIBUTING.md) (en anglais).

## Projet lié

- [Krita Bridge](https://github.com/NalouN/painter-krita-bridge) : peindre dans Krita par-dessus les textures de Substance 3D
  Painter, par le même auteur.

## Auteur

Créé par **Jeremy Roman**, artiste 3D chez **Nosense Studio** : [naloun.com](https://www.naloun.com/) ·
[Gumroad](https://naloun.gumroad.com/)

## Licence

[MIT](LICENSE) © Jeremy Roman. Gratuit, y compris pour un usage commercial. Le modèle d'IA et les librairies ont leurs
propres licences : voir [THIRD_PARTY.md](THIRD_PARTY.md).

Projet indépendant et non officiel, sans lien avec la Krita Foundation. Krita est une marque de la Stichting Krita
Foundation.
