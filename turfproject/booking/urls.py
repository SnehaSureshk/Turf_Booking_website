# booking/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    path('book/', views.book_view, name='book'),
    path('get-slots/', views.get_slots_ajax, name='get_slots'),
    path('cancel-booking/<int:id>/', views.cancel_booking, name='cancel_booking'),
    path("logout/", views.logout_view, name="logout"),
    path("admin-dashboard/", views.admin_dashboard, name="admin_dashboard"),
    path('profile/', views.profile_view, name='profile'),
    path('my-bookings/', views.my_bookings, name='my_bookings'), 
]
