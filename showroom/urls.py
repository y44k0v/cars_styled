from django.urls import path
from django.contrib.auth.views import LoginView, LogoutView
from . import views

urlpatterns = [

    # ── Public ────────────────────────────────────────────────────────────
    path('', views.LandingView.as_view(), name='landing'),

    # ── Auth ──────────────────────────────────────────────────────────────
    path('login/',
         LoginView.as_view(template_name='showroom/auth/login.html'),
         name='login'),
    path('logout/',  LogoutView.as_view(), name='logout'),
    path('register/', views.RegisterView.as_view(), name='register'),

    # ── Branches ──────────────────────────────────────────────────────────
    path('branches/',            views.BranchListView.as_view(),   name='branch-list'),
    path('branches/<int:pk>/',   views.BranchDetailView.as_view(), name='branch-detail'),

    # ── Cars ──────────────────────────────────────────────────────────────
    path('cars/',                        views.CarListView.as_view(),          name='car-list'),
    path('cars/add/',                    views.CarCreateView.as_view(),        name='car-create'),
    path('cars/search/',                 views.CarSearchView.as_view(),        name='car-search'),
    path('cars/<int:pk>/edit/',          views.CarUpdateView.as_view(),        name='car-update'),
    path('cars/<int:pk>/delete/',        views.CarDeleteView.as_view(),        name='car-delete'),
    path('cars/<int:pk>/inline-delete/', views.CarInlineDeleteView.as_view(),  name='car-inline-delete'),

    # ── Sellers ───────────────────────────────────────────────────────────
    path('sellers/',                     views.SellerListView.as_view(),   name='seller-list'),
    path('sellers/add/',                 views.SellerCreateView.as_view(), name='seller-create'),
    path('sellers/search/',              views.SellerSearchView.as_view(), name='seller-search'),
    path('sellers/<int:pk>/',            views.SellerDetailView.as_view(), name='seller-detail'),
    path('sellers/<int:pk>/edit/',       views.SellerUpdateView.as_view(), name='seller-update'),
    path('sellers/<int:pk>/delete/',     views.SellerDeleteView.as_view(), name='seller-delete'),
]