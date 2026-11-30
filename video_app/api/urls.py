from django.urls import path

from .views import VideoListView, VideoPlaylistView, VideoSegment


urlpatterns = [
    path('video/', VideoListView.as_view(), name="video-list"),
    path('video/<int:movie_id>/<str:resolution>/index.m3u8', VideoPlaylistView.as_view(), name="video-playlist"),
    path('video/<int:movie_id>/<str:resolution>/<str:resolution>/', VideoSegment.as_view(), name="video-segment"),
]