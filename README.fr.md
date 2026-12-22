# Object Select pour Krita

[English](README.md) · **Français**

![Trace une sélection grossière, lance Object Select, puis masque ou détoure l'objet](docs/images/steps.fr.png)

**[⬇ Télécharger pour Windows](https://github.com/NalouN/krita-object-select/releases/latest/download/krita-object-select.zip)** · [Installation](#installation) · [Utilisation](#utilisation) ·
[En cas de problème](#en-cas-de-problème)

**Trace une sélection grossière autour d'un objet, et obtiens une sélection propre.**

Object Select est un plugin Krita gratuit et open source, proche de l'outil Sélection d'objet de Photoshop. Tu obtiens une
sélection Krita normale, ou directement un masque sur le calque.

- **Un clic ou un raccourci.** Un petit panneau, ou Ctrl+Maj+O pour une sélection propre et Ctrl+Maj+M pour un masque.
- **Deux méthodes.** Un petit modèle d'IA qui reconnaît les objets, et GrabCut, qui les sépare par la couleur.
- **Tout se passe sur ton ordinateur.** Pas de compte, rien n'est envoyé en ligne, pas besoin de carte graphique.
- **Travaille sur les calques que tu choisis.** Toute l'image, le calque actif, ou le calque actif et ceux du dessous.

## Installation

Il faut Windows 10/11 et Krita **5.3** (testé avec la 5.3.1).

1. **[Télécharge krita-object-select.zip](https://github.com/NalouN/krita-object-select/releases/latest/download/krita-object-select.zip)**
   (environ 91 Mo, modèle d'IA compris). Ne le décompresse pas.
2. Dans Krita : **Outils > Scripts > Importer un module externe Python à partir du fichier...**, puis choisis le zip.
3. Réponds **Oui** pour activer le plugin, puis redémarre Krita.

- **Mise à jour :** redémarre Krita, puis importe le nouveau zip avant d'utiliser le plugin.
- **Désinstallation :** décompresse le zip, ferme Krita et double-clique sur `Uninstall.bat`. Pour seulement le désactiver,
  décoche *Object Select* dans *Paramètres > Configuration de Krita > Gestionnaire de modules Python*.
- **L'import ne marche pas ?** Décompresse le zip, ferme Krita et double-clique sur `Install.bat`. Si Windows affiche un
  avertissement bleu, c'est que le fichier n'est pas signé : clique sur *Informations complémentaires > Exécuter quand
  même*. Le script est lisible : [install.ps1](install.ps1).

## Utilisation

1. Trace une sélection autour de l'objet, au rectangle ou au lasso. Elle doit contenir l'objet en entier.
2. Clique sur un bouton du panneau **Object Select**, ou utilise son raccourci :

<img src="docs/images/panel.fr.png" width="348" alt="Le panneau Object Select dans Krita : boutons Sélection, Masque et GrabCut, et la liste des calques à utiliser">

| Bouton | Raccourci | Résultat |
|---|---|---|
| **Sélection** | Ctrl+Maj+O | La sélection épouse l'objet |
| **Masque** | Ctrl+Maj+M | Le calque actif reçoit un masque qui ne montre que l'objet |
| **GrabCut** | aucun | La sélection épouse l'objet, par la couleur |

Le masque n'efface rien : peins dessus pour le corriger, ou supprime-le pour retrouver tout le calque. Si l'objet est réparti
sur plusieurs calques, mets-les dans un groupe et clique d'abord sur le groupe.

La liste sous les boutons choisit **les calques utilisés pour trouver l'objet** :

- **Tous les calques :** l'image telle que tu la vois.
- **Calque actif :** seulement ce calque (ou ce groupe), même si d'autres le cachent.
- **Calque actif et dessous :** ignore tout ce qui est au-dessus, comme un line art ou des effets.

Le panneau est caché ? Coche-le dans *Paramètres > Panneaux > Object Select*. Les mêmes actions sont dans *Outils >
Scripts*, et tu peux les ajouter à une barre d'outils avec *Paramètres > Configurer les barres d'outils*.

Pour changer les raccourcis : *Paramètres > Configuration de Krita > Raccourcis clavier*, puis cherche « Object Select ».

### IA ou GrabCut ?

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
| *Clique d'abord sur un calque...* | Clique sur le calque à utiliser dans le panneau Calques, puis recommence. |
| *Une librairie manque...* ou *Le modèle IA est absent...* | Redémarre Krita et importe de nouveau le zip. |
| *Cette version de Krita n'est pas prise en charge...* (`Install.bat`) | Installe Krita 5.3. |
| Les entrées du menu sont absentes | Coche *Object Select* dans *Paramètres > Configuration de Krita > Gestionnaire de modules Python*, puis redémarre Krita. |
| Un raccourci ne fait rien | Redéfinis-le dans *Paramètres > Configuration de Krita > Raccourcis clavier* : un autre plugin l'utilise peut-être. |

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
