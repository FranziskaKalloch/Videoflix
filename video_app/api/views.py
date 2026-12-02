'''Authenticate video requests and serve metadata and HLS files.'''

from django.http import FileResponse, Http404
from django.conf import settings
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.generics import ListAPIView, get_object_or_404
from rest_framework.views import APIView
from rest_framework.exceptions import ValidationError
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken

from .serializers import VideoListSerializer
from ..models import Video


class CookieJWTAuthentication(JWTAuthentication): # Prüft bei einer geschützten Anfrage den Access-Token aus dem Cookie und ermittelt den Benutzer.
    '''Validate the access token from the cookie and return the authenticated user and token.'''
    cookie_name = "access_token"
    
    def authenticate(self, request):
        '''Authenticate the access token cookie or return None when it is absent.'''
        token = request.COOKIES.get(self.cookie_name)
        
        if token is None:
            return None
        
        validated_token = self.get_validated_token(token) # Die geerbte Methode prüft unter anderem Signatur, Ablaufzeit und Token-Typ.
        user = self.get_user(validated_token)
        
        return (user, validated_token) # Dieses Tupel ist die von DRF erwartete Rückgabe. Damit belegt DRF request.user und request.auth.
            

# ListAPIView, weil sie eine Liste von Datenbankobjekten als JSON zurückgibt.
class VideoListView(ListAPIView):
    ''' Return video metadata for users authenticated via a JWT cookie. '''
    permission_classes = [IsAuthenticated]
    authentication_classes = [CookieJWTAuthentication]
    queryset = Video.objects.all()
    serializer_class = VideoListSerializer
    

class VideoPlaylistView(APIView):
    ''' Serve HLS playlists to users authenticated via a JWT cookie. '''
    permission_classes = [IsAuthenticated]
    authentication_classes = [CookieJWTAuthentication] # Deine eigene Klasse liest das Cookie namens access_token, prüft den darin enthaltenen JWT und ermittelt den Benutzer.
    
    ALLOWED_RESOLUTIONS = ['480p', '720p', '1080p'] # Erlaubte Auflösung als Konstante definieren. Resolution kommt aus der URL. Bei einer Anfrage an /api/video/5/720p/index.m3u8 erhält deine View den Text "720p".
    # Django prüft mit <str:resolution> nur, ob an dieser Stelle ein passender Text steht. Ob dieser Text eine unterstützte Auflösung bezeichnet, musst du selbst prüfen.
    
    def get(self, request, movie_id, resolution):
        ''' Return the requested HLS playlist or raise 404 if the video, resolution, or file is unavailable. '''
        video = get_object_or_404(Video, pk=movie_id) # Video suchen anhand der movie_id
        
        if resolution not in self.ALLOWED_RESOLUTIONS:
            raise Http404("Ungültige Auflösung")
        
        playlist_path = settings.MEDIA_ROOT / "hls" / str(movie_id) / resolution / "index.m3u8"
        
        if not playlist_path.is_file(): # prüfen, ob dort eine Datei liegt
            raise Http404()
        
        try:
            return FileResponse(
                open(playlist_path, "rb"), # read (Datei lesen), # binary 
                content_type="application/vnd.apple.mpegurl"
            )
        except FileNotFoundError:
            raise Http404("Keine Playlist vorhanden")
        
class VideoSegmentView(APIView):
    ''' Serve HLS video segments to users authenticated via a JWT cookie. '''
    permission_classes = [IsAuthenticated]
    authentication_classes = [CookieJWTAuthentication]
    
    ALLOWED_RESOLUTIONS = ['480p', '720p', '1080p']
    
    def get(self, request, movie_id, resolution, segment):
        ''' Return the requested TS segment or raise 404 if the video, resolution, segment name, or file is invalid or unavailable. '''
        video = get_object_or_404(Video, pk=movie_id)
       
        if resolution not in self.ALLOWED_RESOLUTIONS:
           raise Http404("Ungültige Auflösung")
        
        if not segment.endswith(".ts"):
            raise Http404()
        
        if not segment[:-3].isdecimal():
            raise Http404()
        
        segment_path = settings.MEDIA_ROOT / "hls" / str(movie_id) / resolution / segment 
        
        if not segment_path.is_file():
            raise Http404("Kein Segment vorhanden")
        
        try:
            return FileResponse(
                open(segment_path, "rb"),
                content_type="video/MP2T"
                )
        except FileNotFoundError:
            raise Http404("Kein Segment vorhanden")


# Playlist suchen:
# 1. Über settings.MEDIA_ROOT greift man auf den Medienpfad aus den Django-Einstellungen zu. 
# Dazu importiert man settings aus django.conf.
# 2. Der MEDIA_ROOT ist bereit ein PATH-Objekt. Bei solchen Objekten verbindet der Operator / einzelne Pfadbestandteile.
# Die Film-ID ist eine Zahl. Als Pfadbestandteil muss sie mit str() in Text umgewandelt werden.
# resolution ist bereits Text und wurde schon geprüft.

# settings.MEDIA_ROOT	Enthält den bereits eingestellten Medienpfad
# "hls"	Fester Ordnername
# str(movie_id)	Film-ID aus der Anfrage, als Text
# resolution	Enthält die angefragte Auflösung, etwa "720p"
# "index.m3u8"	Fester Dateiname

# hls: sammelt die erzeugten Streaming-Dateien.
# Film-ID: trennt die Dateien verschiedener Filme.
# Auflösung: trennt die Varianten eines Films.
# index.m3u8: ist die Playlist der jeweiligen Variante.