from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from jobs.models import Job, Application
from core.utils import paginate_queryset

@login_required
def dashboard_home(request):
    """
    Main dashboard view that redirects to appropriate dashboard
    based on user role
    """
    if request.user.is_employer:
        return redirect('dashboard:employer')
    elif request.user.is_seeker:
        return redirect('dashboard:seeker')
    else:
        messages.warning(request, 'You do not have access to a dashboard.')
        return redirect('core:home')

@login_required
def employer_dashboard(request):
    """
    Employer dashboard showing summary of posted jobs and applications
    """
    if not request.user.is_employer:
        messages.error(request, 'You do not have access to the employer dashboard.')
        return redirect('core:home')
    
    jobs = Job.objects.filter(employer=request.user)
    active_jobs = jobs.filter(is_active=True).count()
    total_jobs = jobs.count()
    
    applications = Application.objects.filter(job__employer=request.user)
    total_applications = applications.count()
    pending_applications = applications.filter(status='pending').count()
    
    recent_jobs = jobs.order_by('-created_at')[:5]
    
    recent_applications = applications.order_by('-created_at')[:5]
    
    context = {
        'active_jobs': active_jobs,
        'total_jobs': total_jobs,
        'total_applications': total_applications,
        'pending_applications': pending_applications,
        'recent_jobs': recent_jobs,
        'recent_applications': recent_applications,
    }
    
    return render(request, 'dashboard/employer/home.html', context)

@login_required
def employer_jobs(request):
    """
    View for employers to see all their posted jobs
    """
    if not request.user.is_employer:
        messages.error(request, 'You do not have access to the employer dashboard.')
        return redirect('core:home')
    
    jobs = Job.objects.filter(employer=request.user).order_by('-created_at')
    jobs = paginate_queryset(request, jobs)
    
    return render(request, 'dashboard/employer/jobs.html', {'jobs': jobs})

@login_required
def employer_applications(request):
    """
    View for employers to see applications for their jobs
    """
    if not request.user.is_employer:
        messages.error(request, 'You do not have access to the employer dashboard.')
        return redirect('core:home')
    
    applications = Application.objects.filter(job__employer=request.user).order_by('-created_at')
    applications = paginate_queryset(request, applications)
    
    return render(request, 'dashboard/employer/applications.html', {'applications': applications})

@login_required
def seeker_dashboard(request):
    """
    Job seeker dashboard with application stats and recommended jobs
    """
    if not request.user.is_seeker:
        messages.error(request, 'You do not have access to the job seeker dashboard.')
        return redirect('core:home')
    
    applications = Application.objects.filter(applicant=request.user)
    total_applications = applications.count()
    pending_applications = applications.filter(status='pending').count()
    reviewed_applications = applications.filter(status='reviewed').count()
    shortlisted_applications = applications.filter(status='shortlisted').count()
    
    recent_applications = applications.order_by('-created_at')[:5]
    
    recommended_jobs = []
    if request.user.skills:
        user_skills = [skill.strip().lower() for skill in request.user.skills.split(',')]
        applied_job_ids = applications.values_list('job_id', flat=True)
        potential_jobs = Job.active.exclude(id__in=applied_job_ids)
        
        for job in potential_jobs:
            job_text = f"{job.title} {job.description} {job.requirements}".lower()
            if any(skill in job_text for skill in user_skills):
                recommended_jobs.append(job)
                if len(recommended_jobs) >= 5:
                    break
    
    context = {
        'total_applications': total_applications,
        'pending_applications': pending_applications,
        'reviewed_applications': reviewed_applications,
        'shortlisted_applications': shortlisted_applications,
        'recent_applications': recent_applications,
        'recommended_jobs': recommended_jobs,
    }
    
    return render(request, 'dashboard/seeker/home.html', context)

@login_required
def seeker_applications(request):
    """
    View for job seekers to see all their applications
    """
    if not request.user.is_seeker:
        messages.error(request, 'You do not have access to the job seeker dashboard.')
        return redirect('core:home')
    
    applications = Application.objects.filter(applicant=request.user).order_by('-created_at')
    applications = paginate_queryset(request, applications)
    
    return render(request, 'dashboard/seeker/applications.html', {'applications': applications})

@login_required
def seeker_profile(request):
    """
    View for job seekers to update their profile information
    """
    if not request.user.is_seeker:
        messages.error(request, 'You do not have access to the job seeker profile.')
        return redirect('core:home')
    
    if request.method == 'POST':
        user = request.user
        user.first_name = request.POST.get('first_name')
        user.last_name = request.POST.get('last_name')
        user.email = request.POST.get('email')
        user.phone = request.POST.get('phone')
        user.location = request.POST.get('location')
        user.skills = request.POST.get('skills')
        user.bio = request.POST.get('bio')
        
        if 'resume' in request.FILES:
            user.resume = request.FILES['resume']
        if 'profile_picture' in request.FILES:
            user.profile_picture = request.FILES['profile_picture']
        
        user.save()
        messages.success(request, 'Profile updated successfully!')
        return redirect('dashboard:seeker_profile')
    
    return render(request, 'dashboard/seeker/profile.html')

@login_required
def employer_profile(request):
    """
    View for employers to update their company profile information
    """
    if not request.user.is_employer:
        messages.error(request, 'You do not have access to the employer profile.')
        return redirect('core:home')
    
    if request.method == 'POST':
        user = request.user
        user.first_name = request.POST.get('first_name')
        user.last_name = request.POST.get('last_name')
        user.email = request.POST.get('email')
        user.phone = request.POST.get('phone')
        user.company_name = request.POST.get('company_name')
        user.company_website = request.POST.get('company_website')
        user.company_location = request.POST.get('company_location')
        user.company_size = request.POST.get('company_size')
        user.company_description = request.POST.get('company_description')
        
        if 'company_logo' in request.FILES:
            user.company_logo = request.FILES['company_logo']
        
        user.save()
        messages.success(request, 'Company profile updated successfully!')
        return redirect('dashboard:employer_profile')
    
    return render(request, 'dashboard/employer/profile.html')

@login_required
def update_application_status(request, pk):
    """Update the status of a job application"""
    if not request.user.is_employer:
        messages.error(request, "You don't have permission to update application status.")
        return redirect('dashboard:home')
    
    application = get_object_or_404(Application, pk=pk)
    
    if application.job.employer != request.user:
        messages.error(request, "You don't have permission to update this application.")
        return redirect('dashboard:employer_applications')
    
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(Application._meta.get_field('status').choices):
            application.status = new_status
            application.save()
            messages.success(request, f"Application status updated to {application.get_status_display()}")
        else:
            messages.error(request, "Invalid status selected.")
    
    return redirect('dashboard:employer_applications')

@login_required
def update_job_status(request, pk):
    """Update the status of a job posting"""
    if not request.user.is_employer:
        messages.error(request, "You don't have permission to update job status.")
        return redirect('dashboard:home')
    
    job = get_object_or_404(Job, pk=pk)
    
    if job.employer != request.user:
        messages.error(request, "You don't have permission to update this job.")
        return redirect('dashboard:employer_jobs')
    
    if request.method == 'POST':
        new_status = request.POST.get('status')
        
        if new_status == 'active':
            job.is_active = True
            messages.success(request, "Job is now active and visible to job seekers.")
        elif new_status == 'filled':
            job.is_active = False
            messages.success(request, "Job marked as filled. It will no longer be visible to job seekers.")
        elif new_status == 'closed':
            job.is_active = False
            messages.success(request, "Job has been closed. It will no longer be visible to job seekers.")
        elif new_status == 'draft':
            job.is_active = False
            messages.success(request, "Job saved as draft. It will not be visible to job seekers.")
        else:
            messages.error(request, "Invalid status selected.")
            return redirect('dashboard:employer_jobs')
        
        job.save()
    
    return redirect('dashboard:employer_jobs')
