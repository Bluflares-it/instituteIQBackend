from django.urls import path, include
from . import views
urlpatterns = [
    path('createuser', views.create_user),
    path('adddata', views.adddata),
    path('getdata', views.getdata),
    path('editdata', views.editdata),
    path('deletedata', views.deletedata),
    path('filterdata', views.filterdata),
]