from django.urls import path
from . import views

app_name = 'jobs'

urlpatterns = [
    path('', views.JobListView.as_view(), name='job_list'),
    path('<int:pk>/', views.JobDetailView.as_view(), name='job_detail'),
    path('create/', views.JobCreateView.as_view(), name='job_create'),
    path('edit/<int:pk>/', views.JobUpdateView.as_view(), name='job_edit'),
    path('delete/<int:pk>/', views.JobDeleteView.as_view(), name='job_delete'),
    path('apply/<int:job_id>/', views.apply_for_job, name='job_apply'),
] 