from django.core.mail import send_mail
from django.conf import settings
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger


def send_email(subject, message, recipient_list):
    """
    Utility function to send email using environment variables
    """
    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=recipient_list,
            fail_silently=False,
        )
        return True
    except Exception as e:
        print(f"Error sending email: {str(e)}")
        return False


def paginate_queryset(request, queryset, per_page=10):
    """
    Utility function to paginate a queryset
    
    Args:
        request: The request object
        queryset: The queryset to paginate
        per_page: Number of items per page
        
    Returns:
        Paginated page object
    """
    paginator = Paginator(queryset, per_page)
    page = request.GET.get('page')

    try:
        paginated_queryset = paginator.page(page)
    except PageNotAnInteger:
        paginated_queryset = paginator.page(1)
    except EmptyPage:
        paginated_queryset = paginator.page(paginator.num_pages)

    return paginated_queryset
