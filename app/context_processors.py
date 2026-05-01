from django.contrib.auth.models import User
from .models import Book, ContactMessage, Note, Category
from django.db.models import Count

def admin_statistics(request):
    if request.path.startswith('/admin/'):
        return {
            'total_books': Book.objects.count(),
            'total_users': User.objects.count(),
            'recent_messages': ContactMessage.objects.all().order_by('-id')[:5],
            'chart_labels': list(Category.objects.annotate(bc=Count('book')).values_list('name', flat=True)),
            'chart_data': list(Category.objects.annotate(bc=Count('book')).values_list('bc', flat=True)),
            'top_authors': Book.objects.values('author').annotate(count=Count('author')).order_by('-count')[:3],
        }
    return {}