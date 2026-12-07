import argparse
import json
import logging
import time
from pathlib import Path
from typing import List, Dict

from yt_dlp import YoutubeDL

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s: %(message)s',
    datefmt='%H:%M:%S',
)
logger = logging.getLogger(__name__)

DELAY_BETWEEN_VIDEOS = 0.5

def get_channel_videos(channel_url: str) -> List[Dict]:
    """
    Récupère la liste de toutes les vidéos d'une chaîne YouTube.
    """
    logger.info(f" Récupération de la liste des vidéos...")
    
    ydl_opts = {
        'quiet': True,
        'no_warnings': True,
        'extract_flat': 'in_playlist',  # Extraction rapide sans métadonnées complètes
        'skip_download': True,
        'ignoreerrors': True,
    }
    
    try:
        with YoutubeDL(ydl_opts) as ydl:
            # Extraction des vidéos de l'onglet "Videos" de la chaîne
            info = ydl.extract_info(f"{channel_url}/videos", download=False)
            
            if not info or 'entries' not in info:
                logger.error("Impossible de récupérer les vidéos de la chaîne")
                return []
            
            videos = [
                {'id': entry.get('id'), 'title': entry.get('title', 'Sans titre')}
                for entry in info['entries']
                if entry and entry.get('id')
            ]
            
            logger.info(f" {len(videos)} vidéos trouvées")
            return videos
            
    except Exception as e:
        logger.error(f" Erreur lors de la récupération des vidéos: {e}")
        return []

def download_video_description(video_id: str, video_title: str, output_dir: Path) -> bool:
    """
    Télécharge la description d'une vidéo YouTube et la sauvegarde dans un fichier texte.
    """
    ydl_opts = {
        'quiet': True,
        'no_warnings': True,
        'skip_download': True,
        'writesubtitles': False,
        'writeautomaticsub': False,
    }
    
    try:
        with YoutubeDL(ydl_opts) as ydl:
            video_url = f"https://www.youtube.com/watch?v={video_id}"
            info = ydl.extract_info(video_url, download=False)
            
            if not info:
                logger.warning(f"    Impossible de récupérer les infos pour: {video_title}")
                return False
            
            # Extraction des métadonnées importantes
            description = info.get('description', '')
            upload_date = info.get('upload_date', 'Unknown')
            duration = info.get('duration', 0)
            view_count = info.get('view_count', 0)
            
            # Formatage de la durée
            duration_str = f"{duration // 60}:{duration % 60:02d}" if duration else "N/A"
            
            # Création du nom de fichier sécurisé
            safe_title = "".join(c for c in video_title if c.isalnum() or c in (' ', '-', '_')).strip()
            safe_title = safe_title[:100]  # Limitation à 100 caractères
            filename = f"{video_id}_{safe_title}.txt"
            filepath = output_dir / filename
            
            # Vérification si déjà téléchargé
            if filepath.exists():
                logger.info(f"    Déjà sauvegardé: {video_title[:50]}...")
                return True
            
            # Sauvegarde dans un fichier texte
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(f"Titre: {info.get('title', 'N/A')}\n")
                f.write(f"ID: {video_id}\n")
                f.write(f"URL: {video_url}\n")
                f.write(f"Date de publication: {upload_date}\n")
                f.write(f"Durée: {duration_str}\n")
                f.write(f"Vues: {view_count:,}\n")
                f.write(f"Chaîne: {info.get('uploader', 'N/A')}\n")
                f.write(f"\n{'='*80}\n")
                f.write(f"DESCRIPTION:\n")
                f.write(f"{'='*80}\n\n")
                f.write(description if description else "[Aucune description]")
            
            return True
            
    except Exception as e:
        logger.warning(f"   Erreur: {e}")
        return False

def save_video_list(videos: List[Dict], output_dir: Path):
    """
    Sauvegarde la liste complète des vidéos dans un fichier JSON.
    """
    json_path = output_dir / "_liste_videos.json"
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(videos, f, ensure_ascii=False, indent=2)
    logger.info(f" Liste des vidéos sauvegardée: {json_path}")

def create_index_file(videos: List[Dict], output_dir: Path, success_count: int):
    """
    Crée un fichier index.txt avec la liste de toutes les vidéos.
    """
    index_path = output_dir / "_index.txt"
    with open(index_path, 'w', encoding='utf-8') as f:
        f.write(f"INDEX DES DESCRIPTIONS - Cours de japonais !\n")
        f.write(f"{'='*80}\n\n")
        f.write(f"Total de vidéos: {len(videos)}\n")
        f.write(f"Descriptions téléchargées: {success_count}\n")
        f.write(f"\n{'='*80}\n\n")
        
        for i, video in enumerate(videos, 1):
            f.write(f"{i}. {video['title']}\n")
            f.write(f"   ID: {video['id']}\n")
            f.write(f"   URL: https://www.youtube.com/watch?v={video['id']}\n\n")
    
    logger.info(f" Fichier index créé: {index_path}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Télécharge les descriptions d'une chaîne YouTube."
    )
    parser.add_argument(
        'channel_url',
        help="URL de la chaîne YouTube (ex: https://www.youtube.com/@cours-de-japonais)",
    )
    parser.add_argument(
        '-o', '--output-dir', default='descriptions',
        help="Dossier de sortie (défaut: descriptions)",
    )
    parser.add_argument(
        '-d', '--delay', type=float, default=DELAY_BETWEEN_VIDEOS,
        help=f"Délai entre deux vidéos en secondes (défaut: {DELAY_BETWEEN_VIDEOS})",
    )
    args = parser.parse_args()

    output_dir = Path(args.output_dir)
    output_dir.mkdir(exist_ok=True)

    logger.info(f" Téléchargement des descriptions de: {args.channel_url}")
    logger.info(f" Dossier de sortie: {output_dir.resolve()}\n")

    videos = get_channel_videos(args.channel_url)
    if not videos:
        logger.error("Aucune vidéo trouvée. Vérifiez l'URL de la chaîne.")
        return

    save_video_list(videos, output_dir)

    logger.info(f"\n  Téléchargement des descriptions...\n")

    success_count = 0
    failed_count = 0

    for i, video in enumerate(videos, 1):
        video_id = video['id']
        video_title = video['title']

        logger.info(f"[{i}/{len(videos)}] {video_title[:60]}...")

        if download_video_description(video_id, video_title, output_dir):
            success_count += 1
        else:
            failed_count += 1

        if i < len(videos):
            time.sleep(args.delay)

    create_index_file(videos, output_dir, success_count)

    logger.info(f"\n{'='*80}")
    logger.info(f"TERMINÉ!")
    logger.info(f"{'='*80}")
    logger.info(f"  Statistiques:")
    logger.info(f"   • Total de vidéos: {len(videos)}")
    logger.info(f"   • Réussies: {success_count}")
    logger.info(f"   • Échouées: {failed_count}")
    logger.info(f"\n Fichiers sauvegardés dans: {output_dir.resolve()}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.info("\n\n  Interruption par l'utilisateur (Ctrl+C)")
    except Exception as e:
        logger.error(f"\n  Erreur fatale: {e}")