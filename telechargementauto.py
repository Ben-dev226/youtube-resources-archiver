import argparse
import json
import logging
import sys
from pathlib import Path

import requests

from utils import extract_file_id, is_google_doc, sanitize_filename

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s: %(message)s',
    datefmt='%H:%M:%S',
)
logger = logging.getLogger(__name__)

EXPORT_FORMATS = {
    'pdf':  'application/pdf',
    'docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    'txt':  'text/plain',
    'html': 'text/html',
    'odt':  'application/vnd.oasis.opendocument.text',
}


def download_google_doc(url: str, filename: str, output_dir: Path,
                        fmt: str = 'pdf') -> bool:
    """Télécharge un Google Doc ou un fichier Drive depuis son URL."""
    file_id = extract_file_id(url)
    if not file_id:
        logger.error(f"✗ Impossible d'extraire l'ID de: {filename}")
        return False

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    clean_filename = sanitize_filename(filename)
    if not clean_filename:
        logger.error(f"✗ Nom de fichier invalide pour: {url}")
        return False

    output_path = output_dir / f"{clean_filename}.{fmt}"

    # Reprise après interruption
    if output_path.exists():
        logger.info(f"  Déjà téléchargé: {output_path.name}")
        return True

    #  détection Doc/Drive basée sur l'URL, pas sur le filename
    if is_google_doc(url):
        export_url = (
            f"https://docs.google.com/document/d/{file_id}/export?format={fmt}"
        )
    else:
        export_url = f"https://drive.google.com/uc?export=download&id={file_id}"

    try:
        response = requests.get(export_url, allow_redirects=True, timeout=60)
        response.raise_for_status()
    except requests.RequestException as e:
        logger.error(f"✗ Erreur réseau pour {clean_filename}: {e}")
        return False

    # Détection des pages de confirmation Google Drive (gros fichiers)
    content_type = response.headers.get('Content-Type', '').lower()
    if not is_google_doc(url) and 'text/html' in content_type:
        logger.warning(
            f"  Fichier Drive nécessitant une confirmation manuelle: "
            f"{clean_filename}"
        )
        return False

    try:
        output_path.write_bytes(response.content)
    except OSError as e:
        logger.error(f"✗ Impossible d'écrire {output_path.name}: {e}")
        return False

    size_kb = len(response.content) / 1024
    logger.info(f"✓ Téléchargé: {output_path.name} ({size_kb:.1f} Ko)")
    return True


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Télécharge les documents Google Docs/Drive listés dans un JSON."
    )
    parser.add_argument(
        '-i', '--input', default='google_links.json',
        help="Fichier JSON d'entrée (défaut: google_links.json)",
    )
    parser.add_argument(
        '-o', '--output-dir', default='downloaded_docs',
        help="Dossier de sortie (défaut: downloaded_docs)",
    )
    parser.add_argument(
        '-f', '--format', default='pdf', choices=list(EXPORT_FORMATS.keys()),
        help="Format d'export pour les Google Docs (défaut: pdf)",
    )
    args = parser.parse_args()

    input_path = Path(args.input)
    if not input_path.exists():
        logger.error(f"Fichier introuvable: {input_path}")
        sys.exit(1)

    try:
        with input_path.open('r', encoding='utf-8') as f:
            links = json.load(f)
    except (json.JSONDecodeError, OSError) as e:
        logger.error(f"Impossible de lire {input_path}: {e}")
        sys.exit(1)

    if not isinstance(links, dict) or not links:
        logger.error(f"Aucun lien valide dans {input_path}.")
        sys.exit(1)

    logger.info(f"Nombre total de documents à télécharger: {len(links)}\n")

    success_count = 0
    failed_count = 0

    for name, url in links.items():
        if download_google_doc(url, name, args.output_dir, fmt=args.format):
            success_count += 1
        else:
            failed_count += 1

    logger.info("=" * 60)
    logger.info(f"Téléchargements réussis: {success_count}")
    logger.info(f"Téléchargements échoués: {failed_count}")
    logger.info(f"Total: {len(links)}")
    logger.info("=" * 60)

    if failed_count:
        sys.exit(1)


if __name__ == "__main__":
    main()