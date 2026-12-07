<div align="center">

# YouTube Resources Archiver

**Archiver automatiquement les descriptions et les ressources (Google Docs/Drive) d'une chaîne YouTube**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Actif-success?style=for-the-badge)]()

*Inspiré par la chaîne [@coursdejaponais](https://www.youtube.com/@coursdejaponais)*

Développé par [**@Ben-dev226**](https://github.com/Ben-dev226)

</div>

---

## Pourquoi ce projet ?

La chaîne [**Cours de japonais !**](https://www.youtube.com/@coursdejaponais) partage, dans les descriptions de ses vidéos, de nombreuses ressources pédagogiques hébergées sur **Google Docs** et **Google Drive** (fiches de vocabulaire, tableaux de kana, exercices...).

Ce projet est né d'un besoin simple : **archiver tout ça localement**, de manière fiable et reproductible, sans avoir à cliquer manuellement sur des centaines de liens.

Il est réutilisable pour **n'importe quelle chaîne YouTube** qui partage des documents publics via Google Docs/Drive.

---

## Comment ça marche

<div align="center">

```mermaid
flowchart LR
    A[Chaîne YouTube] -->|1. telechargedescription.py| B[Descriptions .txt]
    B -->|2. liensnommes.py| C[google_links.json]
    C -->|3. telechargementauto.py| D[Documents PDF/DOCX]
```

</div>

Le pipeline se découpe en **3 étapes indépendantes**, chacune relançable sans casser les précédentes.

<br>

<details>
<summary><b>1. <code>telechargedescription.py</code> — Récupérer les descriptions</b></summary>

<br>

Parcourt la chaîne YouTube et télécharge **les métadonnées + la description brute** de chaque vidéo dans un fichier `.txt`.

```bash
python telechargedescription.py "https://www.youtube.com/@coursdejaponais"
```

| Option | Défaut | Description |
|---|---|---|
| `-o`, `--output-dir` | `descriptions` | Dossier de sortie |
| `-d`, `--delay` | `0.5` | Délai (s) entre deux vidéos (anti rate-limiting) |

Exemple de fichier produit (`VIDEO_ID_titre.txt`) :

```
Titre: Cours de japonais #1 - Les hiragana
ID: xxxxx
URL: https://www.youtube.com/watch?v=xxxxx
Date de publication: 20210115
Durée: 12:34
Vues: 45,678
Chaîne: Cours de japonais !

================================================================================
DESCRIPTION:
================================================================================
Fiche de révision ▶ https://docs.google.com/document/d/xxxx/edit
Exercices ▶ https://drive.google.com/file/d/xxxx/view
...
```

</details>

<details>
<summary><b>2. <code>liensnommes.py</code> — Extraire les liens Google</b></summary>

<br>

Parse les `.txt` générés à l'étape 1 et extrait les liens Google Docs/Drive **avec leur nom**, dans un `google_links.json`.

```bash
python liensnommes.py -d descriptions
```

| Option | Défaut | Description |
|---|---|---|
| `-d`, `--directory` | `.` | Dossier contenant les `.txt` |
| `-o`, `--output` | `google_links.json` | Fichier JSON de sortie |

Le script détecte les lignes de la forme :

```
Nom du document ▶ https://docs.google.com/document/d/XXXX/edit
Nom du fichier  ▶ https://drive.google.com/file/d/XXXX/view
```

et produit :

```json
{
  "Cours de japonais #1 - Les hiragana - Fiche de révision": "https://docs.google.com/document/d/...",
  "Cours de japonais #1 - Les hiragana - Exercices": "https://drive.google.com/file/d/..."
}
```

</details>

<details>
<summary><b>3. <code>telechargementauto.py</code> — Télécharger les documents</b></summary>

<br>

Télécharge chaque document du JSON. Les **Google Docs** sont exportés au format choisi, les **fichiers Drive** sont téléchargés directement.

```bash
python telechargementauto.py
```

| Option | Défaut | Description |
|---|---|---|
| `-i`, `--input` | `google_links.json` | JSON d'entrée |
| `-o`, `--output-dir` | `downloaded_docs` | Dossier de sortie |
| `-f`, `--format` | `pdf` | Export Docs : `pdf`, `docx`, `txt`, `html`, `odt` |

> **Attention** : pour les **fichiers Drive volumineux (>~100 Mo)**, une page de confirmation Google peut s'intercaler. Le script le détecte et émet un avertissement au lieu d'enregistrer du HTML à la place du fichier.

</details>

---

## Installation

### Prérequis

- **Python >= 3.10** (utilise `str | None` et `dict[str, str]`)
- `pip`

### Mise en place

```bash
git clone https://github.com/Ben-dev226/youtube-resources-archiver.git
cd youtube-resources-archiver

python -m venv .venv
source .venv/bin/activate      # Linux / macOS
# .venv\Scripts\activate       # Windows

pip install -r requirements.txt
```

> **Astuce** : `yt-dlp` évolue très vite (YouTube change souvent). Si un jour le script ne marche plus, commence par :
> ```bash
> pip install -U yt-dlp
> ```

---

## Exécution complète (TL;DR)

```bash
# 1. Descriptions
python telechargedescription.py "https://www.youtube.com/@coursdejaponais"

# 2. Liens Google
python liensnommes.py -d descriptions

# 3. Documents
python telechargementauto.py -f pdf
```

Résultat :

```
descriptions/          -> un .txt par vidéo
google_links.json      -> {nom: url}
downloaded_docs/       -> documents téléchargés
```

Chaque étape **reprend là où elle s'est arrêtée** (skip si le fichier existe déjà). Tu peux interrompre puis relancer sans crainte.

---

## Structure du dépôt

```
youtube-resources-archiver/
├── telechargedescription.py    # Étape 1 : descriptions YouTube
├── liensnommes.py              # Étape 2 : extraction des liens
├── telechargementauto.py       # Étape 3 : téléchargement
├── utils.py                    # Fonctions partagées
├── requirements.txt
├── README.md
├── LICENSE
└── .gitignore
```

---

## Stack technique

| Outil | Usage |
|---|---|
| [**yt-dlp**](https://github.com/yt-dlp/yt-dlp) | Extraction des métadonnées YouTube |
| [**requests**](https://requests.readthedocs.io/) | Téléchargement des documents Google |
| **argparse** | Interface CLI propre pour chaque script |
| **logging** | Traçabilité uniforme des 3 étapes |

---



## Disclaimer

Cet outil est destiné à un **usage personnel d'archivage** de contenus :

- dont **vous êtes l'auteur**, ou
- pour lesquels **vous avez les droits**, ou
- dont la licence le permet explicitement.

Il ne contourne **aucun mécanisme d'authentification** : les documents doivent être **publics** (ou accessibles en lecture par lien) pour être téléchargeables. Le script ne fonctionne **pas** avec du contenu privé, protégé ou payant.

Merci de respecter :

- les [CGU de YouTube](https://www.youtube.com/t/terms)
- les [CGU de Google Drive](https://www.google.com/drive/terms-of-service/)
- le droit d'auteur applicable dans votre juridiction

L'auteur du dépôt décline toute responsabilité quant à un usage abusif.

---

## Licence

Distribué sous licence **MIT** — voir [LICENSE](LICENSE).

---

<div align="center">

### Remerciements

Merci à [**@coursdejaponais**](https://www.youtube.com/@coursdejaponais) pour son travail pédagogique
et à l'équipe de [**yt-dlp**](https://github.com/yt-dlp/yt-dlp) pour cet outil indispensable.

<br>

*Si ce projet t'a été utile, n'hésite pas à lui donner une étoile.*

</div>