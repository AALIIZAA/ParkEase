from django.urls import path
from . import views

app_name = "dashboard"
urlpatterns = [
    path('', views.index, name='index'),
    path('login/', views.custom_login, name='login'),
    path('signup/', views.signup, name='signup'),
    path('logout/', views.custom_logout, name='logout'),
    path('snapshot/', views.snapshot, name='snapshot'),

    path('contact/', views.contact, name='contact'),  # Contact page

    path('user_dashboard/', views.user_dashboard, name='user_dashboard'),
    path('admin_dashboard/', views.admin_dashboard, name='admin_dashboard'),

    path('book/', views.book_slot, name='book_slot'),

    path('booking_admin/', views.booking_admin, name='booking_admin'),
    path('database_view/', views.database_view, name='database_view'),
    path('live_view/', views.live_view, name='live_view'),
    path('live_feed/', views.live_feed, name='live_feed'),
    path('booking/', views.booking_page, name='booking'), 
    path('get_slot_status/', views.get_slot_status, name='get_slot_status'),
    
]
