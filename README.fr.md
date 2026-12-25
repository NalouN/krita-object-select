# Object Select pour Krita

[English](README.md) · **Français**

![Trace une sélection grossière, lance Object Select, puis masque ou détoure l'objet](docs/images/demo.gif)

**[⬇ Télécharger pour Windows](https://github.com/NalouN/krita-object-select/releases/latest/download/krita-object-select.zip)** · [Installation](#installation) · [Utilisation](#utilisation) ·
[En cas de problème](#en-cas-de-problème)

**Trace une sélection grossière autour d'un objet, et obtiens une sélection propre.**

Object Select est un plugin Krita gratuit et open source, proche de l'outil Sélection d'objet de Photoshop. Tu obtiens une
sélection Krita normale, ou directement un masque sur le calque.

- **Un clic ou un raccourci.** Un petit panneau, ou Ctrl+Maj+O pour une sélection propre et Ctrl+Maj+M pour un masque.
- **Deux méthodes.** Un petit modèle d'IA qui reconnaît les objets, et une méthode qui les sépare par la couleur.
- **Des bords réglables.** Dilate, contracte, lisse ou adoucis n'importe quelle sélection, avec un aperçu.
- **Tout se passe sur ton ordinateur.** Tes images n'en sortent jamais. Pas de compte, pas besoin de carte graphique.
- **Travaille sur les calques que tu choisis.** Toute l'image, le calque actif, ou le calque actif et ceux du dessous.

> **Tu utilises aussi Substance 3D Painter ?** Essaie [Krita Bridge](https://github.com/NalouN/painter-krita-bridge), du même auteur : peins
> tes textures dans Krita, et retrouve-les dans Painter avec Ctrl+S.

## Installation

Il faut Windows 10/11 et Krita **5.3** (testé avec la 5.3.1). Krita 6 n'est pas encore pris en charge.

1. Dans Krita : **Outils > Scripts > Importer un module externe Python à partir d'Internet...**
2. Colle cette adresse, puis clique sur **OK** :

   ```
   https://github.com/NalouN/krita-object-select
   ```

   Krita ne répond plus pendant qu'il télécharge le plugin (environ 91 Mo, modèle d'IA compris). Attends sa question suivante.
3. Réponds **Oui** pour activer le plugin, puis redémarre Krita.

- **Avec un fichier :** [télécharge le zip](https://github.com/NalouN/krita-object-select/releases/latest/download/krita-object-select.zip),
  ne le décompresse pas, et choisis-le dans **Outils > Scripts > Importer un module externe Python à partir du fichier...**
- **Mise à jour :** un petit **(!)** apparaît dans le panneau quand une nouvelle version est sortie : clique dessus. Pour mettre
  à jour, redémarre Krita, puis refais l'import avant d'utiliser le plugin. Pour le savoir, le panneau demande à GitHub le
  numéro de la dernière version, au plus une fois par jour.
- **Désinstallation :** télécharge et décompresse le zip, ferme Krita et double-clique sur `Uninstall.bat`. Pour seulement le désactiver,
  décoche *Object Select* dans *Paramètres > Configuration de Krita > Gestionnaire de modules Python*.
- **L'import ne marche pas ?** Télécharge et décompresse le zip, ferme Krita et double-clique sur `Install.bat`. Si Windows affiche un
  avertissement bleu, c'est que le fichier n'est pas signé : clique sur *Informations complémentaires > Exécuter quand
  même*. Le script est lisible : [install.ps1](install.ps1).

## Utilisation

1. Trace une sélection autour de l'objet, au rectangle ou au lasso. Elle doit contenir l'objet en entier.
2. Clique sur un bouton du panneau **Object Select**, ou utilise un raccourci :

<img src="docs/images/panel.fr.png" width="348" alt="Le panneau Object Select dans Krita : boutons Sélectionner l'objet, Créer un masque et Ajuster la sélection, choix de la méthode et liste des calques à utiliser">

| Bouton | Raccourci | Résultat |
|---|---|---|
| **Sélectionner l'objet** | Ctrl+Maj+O | La sélection épouse l'objet |
| **Créer un masque** | Ctrl+Maj+M | Le calque actif reçoit un masque qui ne montre que l'objet |
| **Ajuster la sélection...** | | Une fenêtre pour [changer ses bords](#ajuster-la-sélection) |

La ligne en bas du panneau dit ce qui s'est passé, ou ce qu'il faut faire.

Le masque n'efface rien : peins dessus pour le corriger, ou supprime-le pour retrouver tout le calque. Si l'objet est réparti
sur plusieurs calques, mets-les dans un groupe et clique d'abord sur le groupe.

**Méthode** choisit comment les boutons trouvent l'objet : [IA ou couleurs](#ia-ou-couleurs-). Les raccourcis utilisent
toujours l'IA.

**Calques** choisit **les calques utilisés pour trouver l'objet** :

- **Tous les calques :** l'image telle que tu la vois.
- **Calque actif :** seulement ce calque (ou ce groupe), même si d'autres le cachent.
- **Calque actif et dessous :** ignore tout ce qui est au-dessus, comme un line art ou des effets.

Le panneau est caché ? Coche-le dans *Paramètres > Panneaux > Object Select*. Les mêmes actions sont dans *Outils >
Scripts*, et tu peux les ajouter à une barre d'outils avec *Paramètres > Configurer les barres d'outils*.

Pour changer les raccourcis : *Paramètres > Configuration de Krita > Raccourcis clavier*, puis cherche « Object Select ».

### Ajuster la sélection

Ce bouton marche sur n'importe quelle sélection, même faite sans le plugin. L'aperçu montre en rouge ce qui n'est pas
sélectionné ; clique dessus pour voir les bords en taille réelle.

- **Dilater / contracter :** ajoute des pixels tout autour, ou en enlève. Contracte de 1 ou 2 pixels pour cacher un liseré de fond.
- **Lisser :** enlève les irrégularités et arrondit les angles.
- **Flouter les bords :** rend le bord progressif.
- **Contraste :** rend plus net un bord flou.

Pour obtenir un masque avec ces bords, ajuste d'abord la sélection, puis ajoute au calque un *masque de transparence* de Krita.
**Créer un masque** chercherait de nouveau l'objet.

### IA ou couleurs ?

| | Idéal pour | Ce qu'elle fait de ta sélection |
|---|---|---|
| **IA** | La plupart des cas, les fonds chargés | Seul le rectangle qui l'entoure compte : une forme rapide suffit |
| **Couleurs** (GrabCut) | Les objets dont les couleurs tranchent avec le fond | Ne sélectionne rien en dehors : un lasso proche de l'objet aide |

Si l'une donne un mauvais résultat, annule et essaie l'autre.

## Limites actuelles

- Un seul objet à la fois.
- Les détails fins comme les cheveux ou la fourrure ne sont pas détourés mèche par mèche.
- Windows uniquement, et pas encore dans Krita 6.

## En cas de problème

| Message | Que faire |
|---|---|
| *Trace d'abord une sélection...* | Trace une sélection sur l'image avant de lancer le plugin. |
| *Aucun objet trouvé...* | Trace la sélection plus près de l'objet, ou essaie l'autre méthode. |
| *La méthode par couleurs (GrabCut) a besoin de voir du fond...* | La sélection couvre toute l'image. Réduis-la, ou utilise l'IA. |
| *Il ne reste rien de la sélection...* | La sélection est trop petite pour ces réglages. Contracte-la ou lisse-la moins. |
| *Clique d'abord sur un calque...* | Clique sur le calque à utiliser dans le panneau Calques, puis recommence. |
| *Une librairie manque...* ou *Le modèle IA est absent...* | Redémarre Krita et importe de nouveau le plugin. |
| *L'IA a besoin de Microsoft Visual C++...* | Installe [Microsoft Visual C++](https://aka.ms/vs/17/release/vc_redist.x64.exe) (gratuit), puis redémarre Krita. En attendant, choisis **Couleurs**. |
| *Cette version de Krita n'est pas prise en charge...* (`Install.bat`) | Installe Krita 5.3. Krita 6 n'est pas encore pris en charge. |
| Les entrées du menu sont absentes | Vérifie que tu as Krita 5.3, pas Krita 6. Coche *Object Select* dans *Paramètres > Configuration de Krita > Gestionnaire de modules Python*, puis redémarre Krita. |
| Un raccourci ne fait rien | Redéfinis-le dans *Paramètres > Configuration de Krita > Raccourcis clavier* : un autre plugin l'utilise peut-être. |

Pour le reste, ouvre une [issue](https://github.com/NalouN/krita-object-select/issues), en français ou en anglais.

Les informations pour les développeurs sont dans [CONTRIBUTING.md](CONTRIBUTING.md) (en anglais).

## Projet lié

- [Krita Bridge](https://github.com/NalouN/painter-krita-bridge) : peindre dans Krita par-dessus les textures de Substance 3D
  Painter, par le même auteur.

## Auteur

Créé par **Jeremy Roman**, artiste 3D chez **Nosense Studio** : [naloun.com](https://www.naloun.com/) ·
[Gumroad](https://naloun.gumroad.com/)

Le plugin t'est utile ? Une étoile sur GitHub, un don sur Gumroad ou un retour (bug, idée, image qui donne un mauvais
résultat) aident beaucoup.

## Licence

[MIT](LICENSE) © Jeremy Roman. Gratuit, y compris pour un usage commercial. Le modèle d'IA et les librairies ont leurs
propres licences : voir [THIRD_PARTY.md](THIRD_PARTY.md).

Projet indépendant et non officiel, sans lien avec la Krita Foundation. Krita est une marque de la Stichting Krita
Foundation.
