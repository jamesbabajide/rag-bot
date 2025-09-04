from django.urls import path
from . import views

app_name = 'chatbot'
urlpatterns = [
    path('', views.upload_pdf, name='upload'),
    path('ask/<int:doc_id>/', views.ask_view, name='ask'),
]
