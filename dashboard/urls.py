from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.dashboard_home, name='home'),
    
    path('employer/', views.employer_dashboard, name='employer'),
    path('employer/jobs/', views.employer_jobs, name='employer_jobs'),
    path('employer/applications/', views.employer_applications, name='employer_applications'),
    path('employer/profile/', views.employer_profile, name='employer_profile'),
    path('employer/applications/<int:pk>/update-status/', views.update_application_status, name='update_application_status'),
    path('employer/jobs/<int:pk>/update-status/', views.update_job_status, name='update_job_status'),
    
    path('seeker/', views.seeker_dashboard, name='seeker'),
    path('seeker/applications/', views.seeker_applications, name='seeker_applications'),
    path('seeker/profile/', views.seeker_profile, name='seeker_profile'),
] 