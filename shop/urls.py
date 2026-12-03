from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("catalog/", views.CatalogView.as_view(), name="catalog"),
    path("catalog/<int:pk>/", views.CarDetailView.as_view(), name="car_detail"),
    path("services/", views.ServiceListView.as_view(), name="services"),
    path("news/", views.NewsListView.as_view(), name="news_list"),
    path("news/<int:pk>/", views.NewsDetailView.as_view(), name="news_detail"),
    path("contacts/", views.contacts, name="contacts"),
    path("requests/new/", views.request_new, name="request_new"),
    path("requests/", views.my_requests, name="my_requests"),
]
