from django import forms
from .models import Job, Application

class JobForm(forms.ModelForm):
    """Form for creating and editing jobs"""
    class Meta:
        model = Job
        fields = ['title', 'company', 'location', 'description', 'requirements', 
                 'salary_min', 'salary_max', 'job_type', 'experience_level']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'company': forms.TextInput(attrs={'class': 'form-control'}),
            'location': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'requirements': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'salary_min': forms.NumberInput(attrs={'class': 'form-control'}),
            'salary_max': forms.NumberInput(attrs={'class': 'form-control'}),
            'job_type': forms.Select(attrs={'class': 'form-control'}),
            'experience_level': forms.Select(attrs={'class': 'form-control'}),
        }

class ApplicationForm(forms.Form):
    """Form for job applications"""
    resume = forms.FileField(
        required=True,
        widget=forms.ClearableFileInput(attrs={'class': 'form-control'})
    )
    cover_letter = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 5, 
                                    'placeholder': 'Write your cover letter here...'})
    )
    
    def clean_resume(self):
        resume = self.cleaned_data.get('resume')
        if resume:
            file_ext = resume.name.split('.')[-1]
            allowed_ext = ['pdf', 'doc', 'docx']
            if file_ext.lower() not in allowed_ext:
                raise forms.ValidationError('Only PDF and Word documents are allowed')
            if resume.size > 5 * 1024 * 1024:
                raise forms.ValidationError('File size cannot exceed 5MB')
        return resume