from django.urls import path
from . import views

urlpatterns = [
    path('', views.upload_video, name='upload'),
    path('download/<str:token>/', views.download_result, name='download'),
]
