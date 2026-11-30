import subprocess
from django.conf import settings

from ..models import Video



# FFmpeg-Verarbeitungsfunktion in video_app/api/utils.py. 
# Sie erzeugt die Dateien, die deine beiden Views später ausliefern.

def convert_video_to_hls(movie_id):
    ''' Convert a stored video into a 720p HLS playlist and TS segments. '''
    # Video-Datensatz und Pfad zur Originaldatei ermitteln.
    video = Video.objects.get(pk=movie_id) 
    source_path = video.video.path

    # Ausgabeordner passend zu den beiden Views bestimmen.
    output_dir = settings.MEDIA_ROOT / "hls" / str(movie_id) / "720p"

    # Fehlende Ordner anlegen. Vorhandene Ordner sind kein Fehler.
    output_dir.mkdir(parents=True, exist_ok=True)

    # Die endgültige Playlist erst nach erfolgreicher Verarbeitung bereitstellen.
    temporary_playlist = output_dir / "processing.m3u8"
    playlist_path = output_dir / "index.m3u8"

    # FFmpeg-Befehl als Liste einzelner Argumente vorbereiten.
    command = [
        "ffmpeg",
        "-nostdin",
        "-y",
        "-i", source_path,
        "-map", "0:v:0",
        "-map", "0:a:0?",
        "-vf", "scale=-2:720",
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

    # FFmpeg ausführen. Bei einem Fehler eine Python-Exception auslösen.
    subprocess.run(command, check=True)

    # Segmentverweise an den abschließenden Slash unserer API-Route anpassen.
    playlist_content = temporary_playlist.read_text(encoding="utf-8")
    playlist_lines = []

    for line in playlist_content.splitlines():
        if line.endswith(".ts"):
            line = f"{line}/"

        playlist_lines.append(line)

    # Angepasste Playlist speichern und anschließend umbenennen.
    temporary_playlist.write_text(
        "\n".join(playlist_lines) + "\n",
        encoding="utf-8",
    )
    temporary_playlist.replace(playlist_path)
    
# Aufgabe der Funktion convert_video_to_hls(video_id):
#
# Einen gespeicherten Film für die HLS-Wiedergabe vorbereiten.
# Zunächst  nur die Variante in 720p.
#
# 1. Den Video-Datensatz anhand der übergebenen video_id laden.
# 2. Den vollständigen Pfad zur hochgeladenen Originaldatei ermitteln.
# 3. Den Ausgabeordner MEDIA_ROOT / "hls" / Video-ID / "720p" bestimmen.
# 4. Den Ausgabeordner einschließlich fehlender Elternordner anlegen.
# 5. FFmpeg aufrufen, um das Originalvideo in 720p zu verarbeiten.
# 6. Eine index.m3u8 und nummerierte TS-Segmente erzeugen lassen.
# 7. Segmentverweise in der Playlist passend zu unserer API-Route erzeugen.
# 8. Fehler bei der Verarbeitung erkennen und an den Aufrufer weitergeben.
#
# Später ruft der Queue-Worker diese Funktion auf.
# Die GET-Views liefern nur die erzeugten Dateien aus.