from django.urls import path
from .views import signup, logout_view
from django.contrib.auth.views import LoginView
urlpatterns = [
    path('login/', LoginView.as_view(template_name='login.html'), name='login'),
    path('signup/', signup, name='signup'),
    path('logout/', logout_view, name='logout'),
    
]
