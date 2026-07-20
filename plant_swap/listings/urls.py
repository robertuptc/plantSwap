from django.contrib import admin
from django.urls import path, include
from . import views

urlpatterns = [
    # GET/POST
    path("", views.ListingListCreateView.as_view(), name='listing-list-create'),
    # GET
    path("mine/", views.MyListingsView.as_view(), name='my-listings'),
    path("<uuid:pk>/", views.ListingDetailUpdateView.as_view(), name='listing-detail-update'),
]