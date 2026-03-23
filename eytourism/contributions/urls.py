from django.urls import path
from . import views

urlpatterns = [
    path('add-hotel/<int:place_id>/', views.add_hotel, name='add_hotel'),
    path('add-review/<int:place_id>/', views.add_review, name='add_review'),
]
