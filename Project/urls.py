from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

admin.site.site_header = "Cyber Tech Solution"
admin.site.site_title = "Admin Portal"
admin.site.index_title = "Cyber Tech Solution"


urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('work.urls')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)