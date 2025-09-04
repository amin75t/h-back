from django.db import models
from django.conf import settings
from django.urls import reverse

class ActiveJobManager(models.Manager):
    """Custom manager to filter only active and approved jobs"""
    def get_queryset(self):
        return super().get_queryset().filter(is_active=True, admin_status='approved')

class Job(models.Model):
    """Job model for job listings"""
    title = models.CharField(max_length=100)
    company = models.CharField(max_length=100)
    location = models.CharField(max_length=100)
    description = models.TextField()
    requirements = models.TextField()
    salary_min = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    salary_max = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    admin_status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending Admin Review'),
            ('approved', 'Approved'),
            ('rejected', 'Rejected'),
        ],
        default='pending'
    )
    admin_feedback = models.TextField(blank=True, help_text="Feedback from admin for rejected jobs")
    
    JOB_TYPE_CHOICES = [
        ('full_time', 'Full Time'),
        ('part_time', 'Part Time'),
        ('contract', 'Contract'),
        ('internship', 'Internship'),
    ]
    job_type = models.CharField(max_length=20, choices=JOB_TYPE_CHOICES, default='full_time')
    
    EXPERIENCE_CHOICES = [
        ('entry', 'Entry Level'),
        ('mid', 'Mid Level'),
        ('senior', 'Senior Level'),
    ]
    experience_level = models.CharField(max_length=10, choices=EXPERIENCE_CHOICES, default='entry')
    
    employer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='posted_jobs'
    )
    
    objects = models.Manager()
    active = ActiveJobManager()
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title
    
    def get_absolute_url(self):
        return reverse('jobs:job_detail', kwargs={'pk': self.pk})
    
    @property
    def is_visible(self):
        """Check if job should be visible to seekers"""
        return self.is_active and self.admin_status == 'approved'
    
    @property
    def can_edit(self):
        """Check if job can be edited by employer"""
        return self.admin_status == 'pending'

class Application(models.Model):
    """Application model for job applications"""
    job = models.ForeignKey(
        Job,
        on_delete=models.CASCADE,
        related_name='applications'
    )
    applicant = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='applications'
    )
    resume = models.FileField(upload_to='application_resumes/')
    cover_letter = models.TextField(blank=True)
    status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('reviewed', 'Reviewed'),
            ('shortlisted', 'Shortlisted'),
            ('rejected', 'Rejected'),
            ('hired', 'Hired'),
        ],
        default='pending'
    )
    admin_status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending Admin Review'),
            ('approved', 'Approved'),
            ('rejected', 'Rejected'),
        ],
        default='pending'
    )
    admin_feedback = models.TextField(blank=True, help_text="Feedback from admin for rejected applications")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ('job', 'applicant')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.applicant.email} - {self.job.title}"
