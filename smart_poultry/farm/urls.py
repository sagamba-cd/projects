from django.urls import path, include
from . import views

urlpatterns = [
    # Public routes
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('oauth/', include('social_django.urls', namespace='social')),

    # Role-based dashboards
    path('dashboard/farmer/', views.farmer_dashboard, name='farmer_dashboard'),
    path('dashboard/advisor/', views.advisor_dashboard, name='advisor_dashboard'),
    path('dashboard/admin/', views.admin_dashboard, name='admin_dashboard'),

    # Farmer dashboard sub-pages
    path('dashboard/environment/', views.environment_monitoring, name='environment_monitoring'),
    path('dashboard/flock/', views.flock_metrics, name='flock_metrics'),
    path('dashboard/treatment/', views.treatment_tracker, name='treatment_tracker'),
    path('dashboard/reports/', views.reports_dashboard, name='reports_dashboard'),

    # Advisor dashboard sub-pages
    path('dashboard/advisor/reports/', views.advisor_reports, name='advisor_reports'),
    path('dashboard/advisor/farmers/', views.advisor_farmers, name='advisor_farmers'),
    path('dashboard/advisor/reply/<int:message_id>/', views.reply_message, name='reply_message'),

    # API endpoints
    path('api/farmers/', views.farmer_list, name='api_farmers'),
    path('api/user-count/', views.user_count, name='api_user_count'),
    path('api/reports/', views.report_list, name='api_reports'),
    path('api/messages/', views.message_list, name='api_messages'),

    # Utility
    path('role-redirect/', views.role_redirect, name='role_redirect'),
    path('dashboard/reports/full/pdf/', views.full_report_pdf, name='full_report_pdf'),
    path('user/<int:user_id>/', views.user_detail, name='user_detail'),
    path('user/<int:user_id>/edit/', views.user_edit, name='user_edit'),
    path('user/<int:user_id>/delete/', views.user_delete, name='user_delete'),
    path('user/<int:user_id>/reset-password/', views.user_reset_password, name='user_reset_password'),
    path('user/add/', views.user_add, name='user_add'),
]
