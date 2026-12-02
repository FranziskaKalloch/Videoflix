'''Schedule video conversion and file cleanup after model changes.'''

# Was sind Signals?

# Parameter
# sender = welche Instanz/Modelklasse hat es gesendet
# instance = die Instanz selber, das gerade gespeicherte Video-Objekt
# created = Boolean Variable, wenn das ganze neu erstellt wurde, dann mache dies
# kwargs = weitere INformationen, die Django mitgibt
# post_save = Das Ereignis "Ein Datensatz wurde gespeichert"

# Was ist ein Decorator: 
# ..ist eine Python-Funktion, die eine andere Funktion entgegennimmt und ihr ein zusätzliches Verhalten gibt oder sie irgendwo registriert.
# hier sorgt der Decorator für die Registrierung - der Receiver verbindet die Funktion mit dem Signal
# Ablauf:
# ...1. Beim Django-Start: ready() importiert die Signaldatei. Dabei wird der Dekorator ausgewertet und die Funktion registriert.
# ... 2. Beim späteren Speichern eines Videos: Django sendet post_save und ruft die registrierte Funktion mit den Angaben zum gespeicherten Video auf.
# ... Der Dekorator startet also noch keine Konvertierung. Er richtet die Verbindung ein.
import django_rq

from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.db import transaction

from ..models import Video
from .utils import convert_video_to_hls, delete_video_files


@receiver(post_save, sender=Video) # Registriere die darunterstehende Funktion als Empfänger von post_save, aber nur für das Modell Video. „Die Funktion registrieren“ bedeutet: Django merkt sich, welche Funktion bei welchem Ereignis aufgerufen werden soll. Wenn post_save vom Modell Video kommt, rufe video_post_save auf.
def video_post_save(sender, instance, created, **kwargs): # wenn die Funktion später automatische aufgerufen werden soll, dann müssen die 4 Parameter enthalten sein!
    '''Queue HLS conversion for a newly uploaded video after the database commit.'''
    if created and instance.video: # Wir ausgeführt: Nur bei einem neu angelegten Video mit zugewiesener Datei.
        queue = django_rq.get_queue('default', commit_mode="on_db_commit") # Hier holen wir die default queue, die wir in den settings definiert haben | "on_db_commit": Erst nach erfolgreichem Datenbank-Commit einreihen; ohne offene Transaktion sofort.
        queue.enqueue(convert_video_to_hls, video_id=instance.pk) # die Funktion wollen wir jetzt in der Queue einfügen | Wenn jetzt ein Video hinzugefügt wurde, dann wird diese Funktion aufgerufen
        
        # post_save erkennt das Speichern → on_commit wartet auf die Datenbankbestätigung → enqueue legt den Auftrag in die Queue → der Worker startet FFmpeg.
        
# lambda erstellt eine kleine Funktion ohne Namen. Es wird eine Funktion benötigt, die Django erst nach dem erfolgreichen Datenbank-Commit aufruft.

@receiver(post_delete, sender=Video)
def video_post_delete(sender, instance, **kwargs):
    ''' Schedule file cleanup after a video is deleted. '''
    video_id = instance.pk
    video_name = instance.video.name
    video_storage = instance.video.storage
    
    def cleanup(): # def cleanup(): definiert die Bereinigung, führt sie aber noch nicht aus.
        '''Delete the original upload and HLS files for the deleted video.'''
        delete_video_files(video_id, video_name, video_storage)
    
    transaction.on_commit(cleanup) # ransaction.on_commit(cleanup) übergibt diese Funktion an Django. Nach dem erfolgreichen Commit ruft Django cleanup() auf.
    
    
# Ein Datenbank-Commit bestätigt Datenbankänderungen endgültig. 
# Vorher kann eine Transaktion bei einem Fehler noch zurückgerollt werden – dann bleibt der Video-Datensatz bestehen.