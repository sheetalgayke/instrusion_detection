
from django.contrib import admin
from django.urls import path
from app import views
from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    path('', views.index, name='index'),
    path('register', views.register, name='register'),
    path('log_in', views.log_in, name='log_in'),  # This is the login URL
    path('userdashboard', views.userdashboard, name='userdashboard'),
     path('reports', views.reports, name='reports'),  # Ensure this line is present
    path('users', views.users, name='users'),
    path('settings', views.settings, name='settings'),
    path('logout', views.logout_view, name='logout'),
    path('uploaded_files', views.uploaded_files, name='uploaded_files'),
    path('upload', views.upload_file, name='upload_file'),
    path("download/<int:file_id>/", views.download_file, name="download_file"),
    path('submit-prediction/', views.prediction_submit, name='prediction_submit'),

    


] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)