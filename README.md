# WARP - Structure RÃ©organisÃ©e

Application locale de gÃ©nÃ©ration d'annonces et brochures PDF.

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
â”œâ”€â”€ src/
â”‚   â”œâ”€â”€ backend/           # API Flask
â”‚   â”œâ”€â”€ frontend/          # UI CustomTkinter
â”‚   â””â”€â”€ core/              # modules analytics / updater
â”œâ”€â”€ config/                # configuration applicative
â”œâ”€â”€ templates/             # templates HTML pour PDF
â”œâ”€â”€ scripts/
â”‚   â”œâ”€â”€ run/               # scripts de lancement
â”‚   â””â”€â”€ dev/               # scripts utilitaires dev
â”œâ”€â”€ build_scripts/         # packaging Windows/macOS
â”œâ”€â”€ docs/                  # guides, rapports, implÃ©mentation
â”œâ”€â”€ assets/                # icÃ´nes et ressources statiques
â”œâ”€â”€ output/                # PDFs et artefacts runtime
â”œâ”€â”€ legacy/                # anciens fichiers conservÃ©s
â””â”€â”€ requirements.txt
```

