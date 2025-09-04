from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.core.exceptions import ValidationError
from .models import User

class LoginForm(AuthenticationForm):
    """Custom login form with styled fields"""
    username = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email'})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Password'})
    )

class UserRegistrationForm(UserCreationForm):
    """
    Custom registration form with role selection and conditional fields
    """
    ROLE_CHOICES = [
        ('', 'Select Role'),
        ('employer', 'Employer'),
        ('seeker', 'Job Seeker')
    ]
    
    role = forms.ChoiceField(
        choices=ROLE_CHOICES,
        required=True,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email'})
    )
    
    first_name = forms.CharField(
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First Name'})
    )
    
    last_name = forms.CharField(
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last Name'})
    )
    
    company_name = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control employer-field',
            'placeholder': 'Company Name'
        })
    )
    
    company_website = forms.URLField(
        required=False,
        widget=forms.URLInput(attrs={
            'class': 'form-control employer-field',
            'placeholder': 'Company Website'
        })
    )
    
    skills = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control seeker-field',
            'placeholder': 'Skills (comma separated)',
            'rows': 3
        })
    )
    
    resume = forms.FileField(
        required=False,
        widget=forms.ClearableFileInput(attrs={
            'class': 'form-control seeker-field'
        })
    )
    
    class Meta:
        model = User
        fields = ('email', 'username', 'first_name', 'last_name', 'password1', 'password2',
                  'company_name', 'company_website', 'skills', 'resume')
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Username'})
        self.fields['password1'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Password'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Confirm Password'})
        
    def clean(self):
        cleaned_data = super().clean()
        role = cleaned_data.get('role')
        
        if role == 'employer':
            company_name = cleaned_data.get('company_name')
            if not company_name:
                self.add_error('company_name', 'Company name is required for employers')
        
        elif role == 'seeker':
            skills = cleaned_data.get('skills')
            if not skills:
                self.add_error('skills', 'Skills are required for job seekers')
        
        return cleaned_data
    
    def save(self, commit=True):
        user = super().save(commit=False)
        role = self.cleaned_data.get('role')
        
        if role == 'employer':
            user.is_employer = True
            user.company_name = self.cleaned_data.get('company_name')
            user.company_website = self.cleaned_data.get('company_website')
        
        elif role == 'seeker':
            user.is_seeker = True
            user.skills = self.cleaned_data.get('skills')
            
        if commit:
            user.save()
            if role == 'seeker' and self.cleaned_data.get('resume'):
                user.resume = self.cleaned_data.get('resume')
                user.save()
                
        return user