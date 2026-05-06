# WARP - Structure Réorganisée

Application locale de génération d'annonces et brochures PDF.

## Lancement rapide

```bash
pip install -r requirements.txt
python src/backend/serveur.py
python src/frontend/interface.py
```

Ou via les scripts Windows:

```bash
scripts\run\DEMARRER_SERVEUR.bat
scripts\run\DEMARRER_INTERFACE.bat
```

## Nouvelle structure

```text
project_ WARP/
├── src/
│   ├── backend/           # API Flask
│   ├── frontend/          # UI CustomTkinter
│   └── core/              # modules analytics / updater
├── config/                # configuration applicative
├── templates/             # templates HTML pour PDF
├── scripts/
│   ├── run/               # scripts de lancement
│   └── dev/               # scripts utilitaires dev
├── build_scripts/         # packaging Windows/macOS
├── docs/                  # guides, rapports, implémentation
├── assets/                # icônes et ressources statiques
├── output/                # PDFs et artefacts runtime
├── legacy/                # anciens fichiers conservés
└── requirements.txt
```

