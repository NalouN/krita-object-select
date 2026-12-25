# Tests

## Automatiques

```powershell
python tools/setup_dev.py
python tools/run_tests.py
```

Ils tournent dans le Python de Krita, sans ouvrir sa fenêtre : les deux méthodes sur des images dessinées, le plugin sur de
vrais documents Krita (8 et 16 bits, transparence, masques, sélections hors du document, erreurs) et les traductions. Ils ne
couvrent ni le menu, ni les raccourcis, ni l'installation.

`python tools/run_tests.py --zip dist/krita-object-select.zip` lance les mêmes tests sur le zip de release, installé dans un
dossier temporaire par l'importeur de Krita.

## Checklist manuelle avant une version

### Installation
- [ ] *Outils > Scripts > Importer un module externe Python à partir d'Internet...* avec l'adresse du dépôt (une fois la
      branche `master` en ligne), puis redémarrage : le plugin est actif.
- [ ] *Outils > Scripts > Importer un module externe Python à partir du fichier...* avec le zip, puis redémarrage : les trois
      entrées sont dans *Outils > Scripts* et les deux raccourcis marchent.
- [ ] Importer de nouveau par-dessus, juste après un redémarrage : tout marche encore.
- [ ] `Install.bat` depuis le zip décompressé : même résultat, raccourcis personnalisés conservés.
- [ ] Krita ouvert : `Install.bat` demande de le fermer.
- [ ] `Uninstall.bat` : les entrées disparaissent et les autres plugins restent actifs.

### Dans Krita
- [ ] Mise à jour : mettre `VERSION = "0.0.1"` dans une copie de test de `updates.py`. Le (!) apparaît, la fenêtre explique quoi
      faire et le bouton copie l'adresse. Sans connexion, aucun message.
- [ ] Panneau *Object Select* : les deux boutons marchent avec les deux méthodes ; infobulle avec le raccourci (IA seulement) ;
      couleurs et icônes lisibles en thème clair et sombre, y compris en changeant de thème sans redémarrer.
- [ ] Sans sélection, un bouton du panneau écrit l'erreur en bas du panneau ; un raccourci ouvre une fenêtre. La méthode
      choisie est gardée après un redémarrage.
- [ ] Ctrl+Maj+M sur un calque, sur un groupe, puis avec un masque actif : le masque arrive au bon endroit, et la sélection
      disparaît. Annuler enlève le masque.
- [ ] Liste des calques : avec un line art au-dessus, « Calque actif et dessous » l'ignore ; « Calque actif » trouve un objet
      caché. Le document ne change pas, et le choix est gardé après un redémarrage.
- [ ] IA et GrabCut, avec une sélection au rectangle puis au lasso, sur une photo et sur un dessin.
- [ ] Objet réparti sur plusieurs calques.
- [ ] Annuler rend la sélection de départ.
- [ ] *Ajuster la sélection...* : l'aperçu suit les curseurs, un clic dessus montre la taille réelle, « Annuler » ne change rien.
      « Appliquer » redessine le contour, et un seul Ctrl+Z rend la sélection d'avant.
- [ ] Document CMJN ou 16 bits, et grande image (8K) : le résultat est bon et l'attente acceptable.
- [ ] Sans document, puis sans sélection : le message est clair.
