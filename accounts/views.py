from django.shortcuts import render, redirect
from django.urls import reverse
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.template.loader import render_to_string
from django.contrib.sites.shortcuts import get_current_site
from django.contrib.auth.tokens import default_token_generator
from core.utils import send_email
from .models import User
from .forms import LoginForm, UserRegistrationForm
from django.core.mail import send_mail
from django.conf import settings

def login_view(request):
    """Handle user login"""
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name}!')
            
            if user.is_employer:
                return redirect('dashboard:employer')
            elif user.is_seeker:
                return redirect('dashboard:seeker')
            else:
                return redirect('core:home')
    else:
        form = LoginForm()
    
    return render(request, 'accounts/login.html', {'form': form})

def logout_view(request):
    """Handle user logout"""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('core:home')

def register(request):
    """Handle user registration with email verification"""
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_active = True
            user.save()
            
            current_site = get_current_site(request)
            subject = 'Activate Your Job Portal Account'
            message = render_to_string('accounts/emails/account_activation_email.html', {
                'user': user,
                'domain': current_site.domain,
                'uid': urlsafe_base64_encode(force_bytes(user.pk)),
                'token': default_token_generator.make_token(user),
            })
            
            try:
                send_mail(
                    subject=subject,
                    message=message,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[user.email],
                    fail_silently=False,
                )
                messages.success(request, 'Registration successful! Please check your email to verify your account.')
            except Exception as e:
                messages.error(request, f'Registration successful, but there was an error sending the verification email: {str(e)}. Please contact support.')
            
            return redirect('accounts:login')
    else:
        form = UserRegistrationForm()
    
    return render(request, 'accounts/register.html', {'form': form})

def verify_email(request, uidb64, token):
    """Verify user email with token"""
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None
    
    if user is not None and default_token_generator.check_token(user, token):
        user.email_verified = True
        user.save()
        messages.success(request, 'Your email has been verified. You can now log in.')
        return redirect('accounts:login')
    else:
        messages.error(request, 'The verification link is invalid or has expired.')
        return redirect('core:home')

def password_reset_request(request):
    """Handle password reset request"""
    return render(request, 'accounts/password_reset_form.html')

def password_reset_done(request):
    """Password reset email sent confirmation"""
    return render(request, 'accounts/password_reset_done.html')

def password_reset_confirm(request, uidb64, token):
    """Confirm password reset with token"""
    return render(request, 'accounts/password_reset_confirm.html')

def password_reset_complete(request):
    """Password reset complete"""
    return render(request, 'accounts/password_reset_complete.html')
