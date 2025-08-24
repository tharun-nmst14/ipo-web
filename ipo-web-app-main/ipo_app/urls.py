from django.urls import path
from django.contrib.auth.views import (
     LogoutView, 
    PasswordResetView, PasswordResetDoneView, PasswordResetConfirmView, PasswordResetCompleteView, 
    PasswordChangeView, PasswordChangeDoneView
)
from . import views
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView


urlpatterns = [
    # ---------------- Public Side ----------------
    path('', views.home_view, name='home'),
    path('ipo-detail/<int:pk>/', views.ipo_detail, name='ipo-detail-page'),
    path('upcoming-ipos/', views.upcoming_ipos_view, name='upcoming-ipos'),
    path('ongoing-ipos/', views.ongoing_ipos_view, name='ongoing-ipos'),
    path('listed-ipos/', views.listed_ipos_view, name='listed-ipos'),

    # ---------------- Public Account ----------------
    path('accounts/profile/', views.account_profile_view, name='account-profile'),

    # ---------------- Admin Dashboard ----------------
    path('dashboard/', views.admin_dashboard, name='admin-dashboard'),
    path('dashboard/add-ipo/', views.add_ipo_view, name='add-ipo'),
    path('dashboard/ipo-table/', views.ipo_table_view, name='ipo-table'),
    path('dashboard/ipo/edit/<int:pk>/', views.edit_ipo_view, name='edit-ipo'),
    path('dashboard/ipo/delete/<int:pk>/', views.delete_ipo_view, name='delete-ipo'),

    path('dashboard/account/profile/', views.account_profile_view, name='account-profile'),
    path('dashboard/account/settings/', views.settings_view, name='settings'),
    path('dashboard/api-manager/', views.api_manager_view, name='api-manager'),
    path('dashboard/help/', views.help_view, name='help'),

    # ---------------- Authentication ----------------
    
    path('dashboard/logout/', LogoutView.as_view(next_page='login'), name='logout'),
    path('dashboard/login/', views.custom_login_view, name='login'),
    path('dashboard/register/', views.register_view, name='register'),
    path('dashboard/forgot-password/', views.forgot_password_view, name='forgot-password'),



    # ---------------- Password Management ----------------
    path('dashboard/password-reset/', PasswordResetView.as_view(template_name='admin/password_reset.html'), name='password_reset'),
    path('dashboard/password-reset/done/', PasswordResetDoneView.as_view(template_name='admin/password_reset_done.html'), name='password_reset_done'),

    path('dashboard/reset/<uidb64>/<token>/', PasswordResetConfirmView.as_view(template_name='admin/password_reset_confirm.html'), name='password_reset_confirm'),
    path('dashboard/reset/done/', PasswordResetCompleteView.as_view(template_name='admin/password_reset_complete.html'), name='password_reset_complete'),

    path('dashboard/password-change/', PasswordChangeView.as_view(template_name='admin/password_change.html'), name='password_change'),
    path('dashboard/password-change/done/', PasswordChangeDoneView.as_view(template_name='admin/password_change_done.html'), name='password_change_done'),

    # ---------------- API Endpoints ----------------
    path('api/ipo/', views.ipo_api_view, name='ipo-list'),
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # ---------------- IPO Registration (Manual) ----------------
    path('register-ipo/', views.register_ipo_view, name='register-ipo'),
]