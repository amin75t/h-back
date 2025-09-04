from django.contrib import admin
from .models import Job, Application

@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ('title', 'company', 'location', 'admin_status', 'is_active', 'created_at')
    list_filter = ('admin_status', 'is_active', 'job_type', 'experience_level', 'created_at')
    search_fields = ('title', 'company', 'description', 'requirements')
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Job Details', {
            'fields': ('title', 'company', 'location', 'description', 'requirements', 
                      'salary_min', 'salary_max', 'job_type', 'experience_level', 'employer')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Admin Review', {
            'fields': ('admin_status', 'admin_feedback')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def save_model(self, request, obj, form, change):
        if change and 'admin_status' in form.changed_data:
            if obj.admin_status == 'approved':
                subject = f"Job Posting Approved: {obj.title}"
                message = f"Your job posting for {obj.title} has been approved and is now visible to job seekers."
            elif obj.admin_status == 'rejected':
                subject = f"Job Posting Rejected: {obj.title}"
                message = f"Your job posting for {obj.title} has been rejected.\n\nAdmin Feedback:\n{obj.admin_feedback}"
            
            obj.employer.email_user(subject, message)
        
        super().save_model(request, obj, form, change)

@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('applicant', 'job', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('applicant__email', 'job__title', 'cover_letter')
    readonly_fields = ('created_at', 'updated_at')
