from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from dashboard import urls as dashboard_urls

urlpatterns = [
    path('admin/', admin.site.urls),
   # path('', include('dashboard.urls', namespace='dashboard')), # your dashboard app

    path('', include((dashboard_urls.urlpatterns, 'dashboard'), namespace='dashboard')),

    path('login/', auth_views.LoginView.as_view(template_name='dashboard/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    
]
