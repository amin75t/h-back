from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.translation import gettext_lazy as _

class User(AbstractUser):
    """
    Custom User model with additional fields for employer and job seeker roles.
    """
    email = models.EmailField(_('email address'), unique=True)
    is_employer = models.BooleanField(default=False)
    is_seeker = models.BooleanField(default=False)
    email_verified = models.BooleanField(default=False)
    
    bio = models.TextField(blank=True)
    profile_picture = models.ImageField(upload_to='profile_pictures/', blank=True, null=True)
    phone_number = models.CharField(max_length=15, blank=True)
    
    company_name = models.CharField(max_length=100, blank=True)
    company_website = models.URLField(blank=True)
    company_description = models.TextField(blank=True)
    
    skills = models.TextField(blank=True, help_text="Enter skills separated by commas")
    experience = models.PositiveIntegerField(default=0, help_text="Experience in years")
    resume = models.FileField(upload_to='resumes/', blank=True, null=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']
    
    def __str__(self):
        return self.email
    
    def get_full_name(self):
        """Return the full name of the user."""
        return f"{self.first_name} {self.last_name}"
