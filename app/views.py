from django.core.paginator import Paginator
from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from .models import Book, Note
from .forms import BookForm
from django.db.models import Q
from django.shortcuts import get_object_or_404
from .models import Book, Category, ContactMessage, Comment, Rating, CommentReaction
from django.contrib import messages
from .models import Book, Category, Comment, Rating, ReadingProgress
from django.http import JsonResponse
from .models import UserNote
from .forms import UserUpdateForm, ProfileUpdateForm
from .models import Profile
from .forms import BookUploadForm
from django.contrib.auth.models import User
from django.contrib.auth import login

def home(request):
    categories = Category.objects.all()
    book_list = Book.objects.all().order_by('-id')
    category_id = request.GET.get('category')
    if category_id:
        book_list = book_list.filter(category_id=category_id)

    query = request.GET.get('q')
    if query:
        book_list = book_list.filter(title__icontains=query)

    paginator = Paginator(book_list, 8) 
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'app/home.html', {
        'page_obj': page_obj,
        'categories': categories,
        'selected_category': category_id 
    })

@login_required
def book_detail(request, pk):
    book = get_object_or_404(Book, pk=pk)
    comments = book.comments.all().order_by('-created_at')

    user_rating = 0
    rating_obj = Rating.objects.filter(book=book, user=request.user).first()
    if rating_obj:
        user_rating = rating_obj.score

    if request.method == 'POST':
        content = request.POST.get('content')
        if content:
            Comment.objects.create(book=book, user=request.user, content=content)
            return redirect('book_detail', pk=book.pk)

    progress = ReadingProgress.objects.filter(user=request.user, book=book).first()
    last_page = progress.last_page if progress else 1

    context = {
        'book': book, 
        'last_page': last_page,
        'comments': comments,
        'user_rating': user_rating 
    }
    return render(request, 'app/book_detail.html', context)

def about(request):
    return render(request, 'app/about.html')

def contact_view(request):
    if request.method == "POST":
        name = request.POST.get('name')
        email = request.POST.get('email')
        message_text = request.POST.get('message')
        
        ContactMessage.objects.create(
            name=name, 
            email=email, 
            message=message_text
        )
        
        messages.success(request, "သင့်မက်ဆေ့ခ်ျ ပို့ပြီးပါပြီ။ ကျေးဇူးတင်ပါတယ်။")
        return redirect(request.META.get('HTTP_REFERER', 'home'))
        
@login_required
def categories_list(request):
    categories = Category.objects.all()
    return render(request, 'app/categories.html', {'categories': categories})

def privacy_policy(request):
    return render(request, 'app/privacy_policy.html')

def register(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'အကောင့်ဖွင့်ခြင်း အောင်မြင်ပါသည်။ {username}!')
            login(request, user)
        return redirect('home') 
    else:
        form = UserCreationForm()
    return render(request, 'app/register.html', {'form': form})

@login_required
def like_book(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    if book.likes.filter(id=request.user.id).exists():
        book.likes.remove(request.user)
    else:
        book.likes.add(request.user)
    
    return redirect(request.META.get('HTTP_REFERER', 'home')) 

@login_required
def my_favorites(request):
    favorite_books = request.user.favorite_books.all()
    return render(request, 'app/favorites.html', {'books': favorite_books})

@login_required
def profile_view(request):
    Profile.objects.get_or_create(user=request.user)
    favorite_books = request.user.favorite_books.all()
    user_comments = Comment.objects.filter(user=request.user).order_by('-created_at')
    reading_list = ReadingProgress.objects.filter(user=request.user).order_by('-updated_at')
    user_notes = UserNote.objects.filter(user=request.user)
    
    context = {
        'favorite_books': favorite_books,
        'user_comments': user_comments,
        'reading_list': reading_list,
        'user_notes': user_notes,
    }
    return render(request, 'app/profile.html', context)

@login_required
def rate_book(request, book_id):
    if request.method == 'POST':
        score_val = request.POST.get('score')
        book_obj = get_object_or_404(Book, id=book_id)
        
        if score_val:
            Rating.objects.update_or_create(
                book=book_obj, 
                user=request.user,
                defaults={'score': int(score_val)}
            )
    return redirect('book_detail', pk=book_id)

@login_required
def update_progress(request, book_id):
    if request.method == 'POST':
        page_num = request.POST.get('page_number')
        book = get_object_or_404(Book, id=book_id)
        
        ReadingProgress.objects.update_or_create(
            user=request.user, book=book,
            defaults={'last_page': page_num}
        )
    return redirect('book_detail', pk=book_id)

@login_required
def add_comment(request, book_id):
    if request.method == 'POST':
        book = get_object_or_404(Book, id=book_id)
        content = request.POST.get('content')
        parent_id = request.POST.get('parent_id')
        
        new_comment = Comment(book=book, user=request.user, content=content)
    if parent_id:
        parent_comment = Comment.objects.get(id=parent_id)
        new_comment.parent = parent_comment
        new_comment.save()
    return redirect('book_detail', pk=book_id)

@login_required
def edit_comment(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id, user=request.user)
    if request.method == 'POST':
        comment.content = request.POST.get('content')
        comment.save()
        return redirect('book_detail', pk=comment.book.id)
    return render(request, 'app/edit_comment.html', {'comment': comment})

@login_required
def delete_comment(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id, user=request.user)
    book_id = comment.book.id
    comment.delete()
    return redirect('book_detail', pk=book_id)

@login_required
def react_to_comment(request, comment_id):
    if request.method == 'POST':
        reaction_type = request.POST.get('reaction_type')
        comment = get_object_or_404(Comment, id=comment_id)
        existing_reaction = CommentReaction.objects.filter(user=request.user, comment=comment).first()
        
        if existing_reaction:
            if existing_reaction.reaction_type == reaction_type:
                existing_reaction.delete()
            else:
                existing_reaction.reaction_type = reaction_type
                existing_reaction.save()
        else:
            CommentReaction.objects.create(
                user=request.user,
                comment=comment,
                reaction_type=reaction_type
            )
            
        return redirect('book_detail', pk=comment.book.id)

@login_required
def add_note(request):
    if request.method == "POST":
        title = request.POST.get('title')
        content = request.POST.get('content')
        if title and content:
            UserNote.objects.create(
                user=request.user, 
                title=title, 
                content=content
            )
    return redirect('profile')

@login_required
def delete_note(request, note_id):
    note = get_object_or_404(UserNote, id=note_id, user=request.user)
    
    if request.method == "POST":
        note.delete()
        messages.success(request, "မှတ်စုကို ဖျက်ပြီးပါပြီ။")
    
    return redirect('profile')

@login_required
def edit_note(request, note_id):
    note = get_object_or_404(UserNote, id=note_id, user=request.user)
    if request.method == "POST":
        note.title = request.POST.get('title')
        note.content = request.POST.get('content')
        note.save()
        messages.success(request, "မှတ်စုကို ပြင်ဆင်ပြီးပါပြီ။")
        return redirect('profile')
    
    return render(request, 'app/edit_note.html', {'note': note})

@login_required
def profile_edit(request):
    if request.method == 'POST':
        u_form = UserUpdateForm(request.POST, instance=request.user)
        p_form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user.profile)

        if u_form.is_valid() and p_form.is_valid():
            u_form.save()
            p_form.save()
            messages.success(request, f'သင့်ရဲ့ Profile ကို ပြင်ဆင်ပြီးပါပြီ။')
            return redirect('profile')
    else:
        u_form = UserUpdateForm(instance=request.user)
        p_form = ProfileUpdateForm(instance=request.user.profile)

    context = {
        'u_form': u_form,
        'p_form': p_form
    }
    return render(request, 'app/profile_edit.html', context)

@login_required
def upload_book(request):
    if request.method == 'POST':
        form = BookUploadForm(request.POST, request.FILES)
        if form.is_valid():
            book = form.save(commit=False)
            book.uploaded_by = request.user
            book.save()
            messages.success(request, 'စာအုပ်တင်ခြင်း အောင်မြင်ပါသည်။')
            return redirect('profile')
    else:
        form = BookUploadForm()
    return render(request, 'app/upload_book.html', {'form': form})

def edit_book(request, book_id):
    book = get_object_or_404(Book, id=book_id, uploaded_by=request.user)
    if request.method == "POST":
        form = BookForm(request.POST, request.FILES, instance=book)
        if form.is_valid():
            form.save()
            return redirect('profile')
    else:
        form = BookForm(instance=book)
    return render(request, 'app/edit_book.html', {'form': form, 'book': book})

def delete_book(request, book_id):
    book = get_object_or_404(Book, id=book_id, uploaded_by=request.user)
    if request.method == "POST":
        book.delete()
        return redirect('profile')
    return render(request, 'app/delete_confirm.html', {'book': book})