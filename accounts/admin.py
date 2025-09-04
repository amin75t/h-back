from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = (
        'email', 'username', 'first_name', 'last_name', 'is_employer', 'is_seeker', 'email_verified', 'is_staff')
    list_filter = ('is_employer', 'is_seeker', 'email_verified', 'is_staff', 'is_superuser')
    search_fields = ('email', 'username', 'first_name', 'last_name')
    fieldsets = UserAdmin.fieldsets + (
        ('User Role', {'fields': ('is_employer', 'is_seeker', 'email_verified')}),
        ('Profile', {'fields': ('bio', 'profile_picture', 'phone_number')}),
        ('Employer Details', {'fields': ('company_name', 'company_website', 'company_description')}),
        ('Job Seeker Details', {'fields': ('skills', 'experience', 'resume')}),
    )
