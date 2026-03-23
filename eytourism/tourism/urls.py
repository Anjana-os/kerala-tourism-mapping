from django.urls import path
from . import views
from .views import chatbot_page, chat_api
from .views import (
    home,          # add this
    categories,
    places,
    all_places, 
    place_details,
    request_place,
    place_requests,
    approve_place,
    reject_place,
    add_to_favorites,
    remove_from_favorites,
    check_favorite,
    toggle_favorite,
    business_team_dashboard,
    add_package,
    package_requests,
    approve_package,
    reject_package,
    view_packages,
)

urlpatterns = [
    path('my-favorites/', views.my_favorites, name='my_favorites'),
    path('favorite/<int:place_id>/', views.add_to_favorites, name='add_to_favorites'),
    path('remove-favorite/<int:place_id>/', views.remove_from_favorites, name='remove_favorite'),
    path('check-favorite/<int:place_id>/', views.check_favorite, name='check_favorite'),
    path('toggle-favorite/<int:place_id>/', views.toggle_favorite, name='toggle_favorite'),
    path('', home, name='home'),   # HOME PAGE
    path('categories/', categories, name='categories'),
    path('places/<int:category_id>/', places, name='places'),
    path('place/<int:place_id>/', views.place_details, name='place_detail'),

    path('chatbot/', chatbot_page, name='chatbot'),
    path('chat-api/', chat_api, name='chat_api'),
    path('all-places/', all_places, name='all_places'),
    # 👤 USER
    path('request-place/', request_place, name='request_place'),
    path('search/', views.search_places, name='search_places'),
    # 👮 ADMIN / MODERATION (NOT under /admin/)
    path('moderation/place-requests/', place_requests, name='place_requests'),
    path('moderation/place-approve/<int:request_id>/', approve_place, name='approve_place'),
    path('moderation/place-reject/<int:request_id>/', reject_place, name='reject_place'),
    
    # 🏢 BUSINESS TEAM - PACKAGES
    path('business-team/dashboard/', business_team_dashboard, name='business_dashboard'),
    path('business-team/add-package/', add_package, name='add_package'),
    
    # 👮 ADMIN - PACKAGE MODERATION
    path('moderation/package-requests/', package_requests, name='package_requests'),
    path('moderation/package-approve/<int:request_id>/', approve_package, name='approve_package'),
    path('moderation/package-reject/<int:request_id>/', reject_package, name='reject_package'),
    
    # 👤 USERS - VIEW PACKAGES
    path('packages/', view_packages, name='view_packages'),
]
