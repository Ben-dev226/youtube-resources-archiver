import argparse
import json
import logging
import re
from pathlib import Path

from utils import sanitize_filename

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s: %(message)s',
    datefmt='%H:%M:%S',
)
logger = logging.getLogger(__name__)

# "Nom du document ▶ https://docs.google.com/..." ou "...drive.google.com/..."
LINK_PATTERN = re.compile(
    r'(.+?)\s*▶\s*(https://(?:docs\.google\.com|drive\.google\.com)/[^\s]+)'
)
TITLE_PATTERN = re.compile(r'Titre:\s*(.+)')


def extract_google_links(content: str) -> list[dict]:
    """Extrait tous les liens Google Docs/Drive avec leur nom depuis un texte."""
    return [
        {"name": m[0].strip(), "url": m[1].strip()}
        for m in LINK_PATTERN.findall(content)
    ]


def process_all_files(directory: str = ".") -> dict[str, str]:
    """Traite tous les .txt d'un répertoire et renvoie un dict {nom: url}."""
    results: dict[str, str] = {}
    directory_path = Path(directory)

    if not directory_path.is_dir():
        logger.error(f"Répertoire introuvable: {directory_path}")
        return results

    for txt_file in sorted(directory_path.glob("*.txt")):
        try:
            content = txt_file.read_text(encoding='utf-8')
        except OSError as e:
            logger.warning(f"Impossible de lire {txt_file.name}: {e}")
            continue

        title_match = TITLE_PATTERN.search(content)
        video_title = title_match.group(1).strip() if title_match else txt_file.stem

        for link_info in extract_google_links(content):
            raw_key = f"{video_title} - {link_info['name']}"
            key = sanitize_filename(raw_key)
            if not key:
                logger.warning(f"Clé ignorée (vide après nettoyage): {raw_key[:60]}")
                continue
            if key in results and results[key] != link_info['url']:
                logger.warning(f"Doublon ignoré: {key[:80]}")
                continue
            results[key] = link_info['url']

    return results


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Extrait les liens Google Docs/Drive depuis des fichiers .txt."
    )
    parser.add_argument(
        '-d', '--directory', default='.',
        help="Répertoire contenant les fichiers .txt (défaut: répertoire courant)",
    )
    parser.add_argument(
        '-o', '--output', default='google_links.json',
        help="Fichier JSON de sortie (défaut: google_links.json)",
    )
    args = parser.parse_args()

    results = process_all_files(args.directory)
    logger.info(f"Nombre total de liens trouvés: {len(results)}")

    output_path = Path(args.output)
    with output_path.open('w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    logger.info(f"Fichier JSON créé: {output_path}")


if __name__ == "__main__":
    main()