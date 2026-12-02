'''Route admin, account, video, and background queue requests.'''


from django.contrib import admin
from django.urls import path, include



urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('accounts.api.urls')),
    path('api/', include('video_app.api.urls')),
    path('django-rq/', include("django_rq.urls"))
]
