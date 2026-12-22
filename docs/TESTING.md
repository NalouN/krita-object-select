# Tests

## Automatiques

```powershell
python tools/setup_dev.py
python tools/run_tests.py
```

Ils tournent dans le Python de Krita, sans ouvrir sa fenêtre : les deux méthodes sur des images dessinées, le plugin sur de
vrais documents Krita (8 et 16 bits, transparence, sélections hors du document, erreurs) et les traductions. Ils ne
couvrent ni le menu, ni les raccourcis, ni l'installation.

## Checklist manuelle avant une version

### Installation
- [ ] `Install.bat` depuis le zip décompressé : les deux entrées sont dans *Outils > Scripts*, sans rien cocher.
- [ ] Relancer `Install.bat` par-dessus : tout marche encore et les raccourcis sont conservés.
- [ ] Krita ouvert : l'installeur demande de le fermer.
- [ ] `Uninstall.bat` : les entrées disparaissent et les autres plugins restent actifs.

### Dans Krita
- [ ] IA et GrabCut, avec une sélection au rectangle puis au lasso, sur une photo et sur un dessin.
- [ ] Objet réparti sur plusieurs calques.
- [ ] Un raccourci clavier attribué à chaque action fonctionne.
- [ ] Annuler rend la sélection de départ.
- [ ] Ajouter un masque de transparence après la sélection : le masque suit l'objet.
- [ ] Document CMJN ou 16 bits, et grande image (8K) : le résultat est bon et l'attente acceptable.
- [ ] Sans document, puis sans sélection : le message est clair.
