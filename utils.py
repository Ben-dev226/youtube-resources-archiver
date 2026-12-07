"""Fonctions utilitaires partagées par les scripts du projet."""
import re
from urllib.parse import urlparse, parse_qs


def extract_file_id(url: str) -> str | None:
    """Extrait l'ID du fichier Google Docs/Drive depuis l'URL.

    Supporte les formats :
      - https://docs.google.com/document/d/ID/edit
      - https://drive.google.com/file/d/ID/view
      - https://drive.google.com/open?id=ID
      - https://docs.google.com/...?id=ID
    """
    if not url:
        return None

    if '/d/' in url:
        match = re.search(r'/d/([a-zA-Z0-9-_]+)', url)
        if match:
            return match.group(1)

    parsed = urlparse(url)
    params = parse_qs(parsed.query)
    if 'id' in params:
        return params['id'][0]

    return None


def is_google_doc(url: str) -> bool:
    """True si l'URL pointe vers un Google Doc (et non un fichier Drive)."""
    return 'docs.google.com' in url


def sanitize_filename(filename: str, max_length: int = 200) -> str:
    """Nettoie une chaîne pour en faire un nom de fichier valide."""
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '_')

    # Caractères de contrôle (retours ligne, tabulations, etc.)
    filename = re.sub(r'[\x00-\x1f]', '_', filename)
    filename = filename.strip('. ')

    if len(filename) > max_length:
        filename = filename[:max_length].rstrip('. ')

    return filename