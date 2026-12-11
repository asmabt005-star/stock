# Stock Manager

Application web de gestion des stocks et du patrimoine pour une faculté (ou tout autre établissement).
Python · FastAPI · Jinja2 · SQLite · ReportLab. Aucune dépendance CDN : fonctionne hors ligne.

## Fonctions
- Authentification (PBKDF2-SHA256, sessions signées, CSRF) et 3 rôles : administrateur, magasinier, consultation.
- Magasins, articles, stocks par magasin avec seuils d'alerte.
- Entrées, sorties, décharges (affectation d'équipements inventoriés) et réintégrations, avec bons PDF.
- Alertes (rupture, stock faible, retard de restitution, matériel indisponible), tableau de bord, patrimoine, journal immuable, audit.
- Pages Demandes, Validations, Transferts, Fournisseurs : interfaces préparées, backend non implémenté.

## Installation

Windows (PowerShell) :
```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe init_db.py --user admin --role admin
.\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Linux / macOS :
```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python init_db.py --user admin --role admin
.venv/bin/python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Ouvrir http://127.0.0.1:8000. Connectez-vous en admin, créez un compte magasinier (menu Utilisateurs), puis reconnectez-vous avec lui pour enregistrer les mouvements.

## Personnaliser le nom de l'établissement
Variables d'environnement (facultatives) :

| Variable | Défaut |
|---|---|
| `ORG_UNIVERSITE` | Université |
| `ORG_FACULTE` | Faculté |
| `ORG_PAYS` | République algérienne démocratique et populaire |
| `APP_NAME` | Stock Manager |

Exemple Windows : `$env:ORG_FACULTE="Faculté des Sciences"; $env:ORG_UNIVERSITE="Université de Chlef"` avant de lancer uvicorn.
Ces valeurs apparaissent dans l'interface et dans l'en-tête des PDF.

## Autres variables
`FSEI_DB` (chemin de la base, défaut `data/stock.sqlite3`), `FSEI_SECRET` (clé de session fixe), `FSEI_HTTPS=1` (cookies sécurisés derrière HTTPS).

## Structure
`main.py` (routes, PDF) · `db.py` (modèle et transactions) · `init_db.py` · `index.html` · `style.css` · `app.js` · `requirements.txt`
