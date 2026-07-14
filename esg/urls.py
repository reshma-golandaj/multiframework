from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_page, name='login'),
    path('dashboard/', views.dashboard_page, name='dashboard'),
    path('reports/create/', views.create_report_page, name='create-report'),
    path('reports/<int:report_id>/questionnaire/', views.questionnaire_page, name='questionnaire'),
    path('reports/<int:report_id>/summary/', views.report_summary_page, name='report-summary'),
    path('api/auth/login/', views.login_view),
    path('api/auth/logout/', views.logout_view),
    path('api/me/', views.me),
    path('api/frameworks/', views.frameworks),
    path('api/reports/', views.reports),
    path('api/reports/<int:report_id>/', views.report_detail),
    path('api/reports/<int:report_id>/answers/', views.save_answers),
    path('api/reports/<int:report_id>/submit/', views.submit_report),
]
