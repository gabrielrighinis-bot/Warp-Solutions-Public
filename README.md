# Warp-Solutions

Projet en développement visant à automatiser un maximum de tâches, avec un focus actuel sur l’immobilier. WARP combine une interface desktop locale, un backend Python/Flask et des workflows IA pour accélérer la création de contenus (dont brochures PDF) et préparer une distribution avec auto-update.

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

## Structure

```text
project_ IAS/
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
