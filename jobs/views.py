from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy, reverse
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from .models import Job, Application
from .forms import JobForm, ApplicationForm


class JobListView(ListView):
    model = Job
    template_name = 'jobs/job_list.html'
    context_object_name = 'jobs'
    paginate_by = 10

    def get_queryset(self):
        return Job.active.all()


class JobDetailView(DetailView):
    model = Job
    template_name = 'jobs/job_detail.html'
    context_object_name = 'job'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        if self.request.user.is_authenticated and self.request.user.is_seeker:
            has_applied = Application.objects.filter(
                job=self.object,
                applicant=self.request.user
            ).exists()

            context['has_applied'] = has_applied
            if not has_applied:
                context['application_form'] = ApplicationForm()

        return context


class EmployerRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):

    def test_func(self):
        return self.request.user.is_employer


class JobCreateView(EmployerRequiredMixin, CreateView):
    model = Job
    form_class = JobForm
    template_name = 'jobs/job_form.html'
    success_url = reverse_lazy('dashboard:employer_jobs')

    def form_valid(self, form):
        """Set the employer before saving"""
        form.instance.employer = self.request.user
        form.instance.company = self.request.user.company_name or form.instance.company
        messages.success(self.request, 'Job posted successfully!')
        return super().form_valid(form)


class JobUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Job
    form_class = JobForm
    template_name = 'jobs/job_form.html'

    def test_func(self):
        job = self.get_object()
        return job.employer == self.request.user and job.can_edit

    def handle_no_permission(self):
        messages.error(self.request, "You cannot edit this job posting.")
        return redirect('dashboard:employer_jobs')

    def get_success_url(self):
        messages.success(self.request, "Job posting updated successfully.")
        return reverse('dashboard:employer_jobs')


class JobDeleteView(EmployerRequiredMixin, DeleteView):
    model = Job
    template_name = 'jobs/job_confirm_delete.html'
    success_url = reverse_lazy('dashboard:employer_jobs')

    def test_func(self):
        job = self.get_object()
        return self.request.user.is_employer and job.employer == self.request.user

    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Job deleted successfully!')
        return super().delete(request, *args, **kwargs)


@login_required
def apply_for_job(request, job_id):
    job = get_object_or_404(Job, pk=job_id)

    if not request.user.is_seeker:
        messages.error(request, 'Only job seekers can apply for jobs.')
        return redirect('jobs:job_detail', pk=job_id)

    if Application.objects.filter(job=job, applicant=request.user).exists():
        messages.info(request, 'You have already applied for this job.')
        return redirect('jobs:job_detail', pk=job_id)

    if request.method == 'POST':
        form = ApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            application = Application(
                job=job,
                applicant=request.user,
                resume=form.cleaned_data['resume'],
                cover_letter=form.cleaned_data.get('cover_letter', '')
            )
            application.save()

            subject = f'New Application for {job.title}'
            message = f"""
            Hi {job.employer.first_name},
            
            You have received a new application for the job "{job.title}" from {request.user.get_full_name()}.
            
            Log in to your dashboard to view the application details.
            
            Best regards,
            Job Portal Team
            """
            from_email = settings.EMAIL_HOST_USER
            recipient_list = [job.employer.email]
            send_mail(subject, message, from_email, recipient_list)

            messages.success(request, 'Your application has been submitted successfully!')
            return redirect('dashboard:seeker_applications')
    else:
        form = ApplicationForm()

    return render(request, 'jobs/job_apply.html', {'form': form, 'job': job})
