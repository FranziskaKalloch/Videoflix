'''Convert uploaded videos to HLS and clean up video files.'''

import subprocess
import shutil
from django.conf import settings
from django.core.files.storage import default_storage

from ..models import Video


def convert_video_to_hls(video_id):
    '''Convert a stored video into HLS playlists and segments at three resolutions.'''
    try:
        video = Video.objects.get(pk=video_id)
    except Video.DoesNotExist: # Wenn der Datensatz bereits gelöscht wurde, endet der Auftrag ohne Konvertierung.
        return
    
    source_path = video.video.path

    resolutions = {
        "480p": 480,
        "720p": 720,
        "1080p": 1080,
    }

    for resolution, height in resolutions.items():
        # Für jede Auflösung einen eigenen Ausgabeordner verwenden.
        output_dir = (
            settings.MEDIA_ROOT / "hls" / str(video_id) / resolution
        )
        output_dir.mkdir(parents=True, exist_ok=True)

        temporary_playlist = output_dir / "processing.m3u8"
        playlist_path = output_dir / "index.m3u8"

        command = [
            "ffmpeg",
            "-nostdin",
            "-y",
            "-i", source_path,
            "-map", "0:v:0",
            "-map", "0:a:0?",
            "-vf", f"scale=-2:{height}",
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            "-preset", "fast",
            "-crf", "23",
            "-force_key_frames", "expr:gte(t,n_forced*6)",
            "-c:a", "aac",
            "-b:a", "128k",
            "-f", "hls",
            "-hls_time", "6",
            "-hls_playlist_type", "vod",
            "-hls_segment_filename", str(output_dir / "%03d.ts"),
            str(temporary_playlist),
        ]

        subprocess.run(command, check=True) # subprocess.run() startet aus Python heraus ein anderes Programm. Hier ist das FFmpeg. command: die Liste mit dem Programmnamen "ffmpeg" und seinen Argumenten. check=True: Meldet FFmpeg einen Fehler, löst Python einen CalledProcessError aus. Die Funktion bricht dann ab und der Queue-Job wird als fehlgeschlagen erfasst
        
        if not Video.objects.filter(pk=video_id).exists():
            hls_folder_path = settings.MEDIA_ROOT / "hls" / str(video_id)
            
            if hls_folder_path.is_dir():
                shutil.rmtree(hls_folder_path)
            
            return
        
        playlist_content = temporary_playlist.read_text(encoding="utf-8")
        playlist_lines = []

        for line in playlist_content.splitlines():
            if line.endswith(".ts"):
                line = f"{line}/"

            playlist_lines.append(line)

        temporary_playlist.write_text(
            "\n".join(playlist_lines) + "\n",
            encoding="utf-8",
        )
        temporary_playlist.replace(playlist_path)
        
        
def delete_video_files(video_id, video_name, video_storage):
    '''Delete a video's original file and generated HLS directory'''
    if video_name: # prüfen, ob ein Dateiname hinterlegt ist
        video_storage.delete(video_name) # damit wird die Originaldatei gelöscht
    
    hls_folder_path = settings.MEDIA_ROOT / "hls" / str(video_id) # Pfad bestimmt, welcher Ordner gelöscht werden soll
    
    if hls_folder_path.is_dir(): # is_dir() prüft bereits: Existiert der Pfad und ist er ein Ordner? | .exists() -> prüft nur, ob der Pfad existiert – unabhängig davon, ob dort eine Datei oder ein Ordner liegt
        shutil.rmtree(hls_folder_path) # wenn er vorhanden ist, dann löschen