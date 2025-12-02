from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_page, name='home'),
    path('api/records', views.get_records),
    path('api/add', views.add_record),
    path('api/analytics', views.analytics),
    path('api/monthly', views.monthly_count),
    path('api/upcoming', views.upcoming_birthdays),
    path("api/delete", views.delete_record),
]
