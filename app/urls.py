from django.urls import path, include
from . import views
from django.contrib.auth import views as auth_views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('', views.home, name='home'),
    path('book/<int:pk>/', views.book_detail, name='book_detail'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact_view, name='contact_submit'),
    path('categories/', views.categories_list, name='categories_page'),
    path('privacy-policy/', views.privacy_policy, name='privacy_policy'),
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='app/login.html', redirect_authenticated_user=True), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('like/<int:book_id>/', views.like_book, name='like_book'),
    path('rate/<int:book_id>/', views.rate_book, name='rate_book'),
    path('update-progress/<int:book_id>/', views.update_progress, name='update_progress'),
    path('comment/edit/<int:comment_id>/', views.edit_comment, name='edit_comment'),
    path('comment/delete/<int:comment_id>/', views.delete_comment, name='delete_comment'),
    path('comment/<int:comment_id>/react/', views.react_to_comment, name='react_comment'),
    
    # Profile & Notes 
    path('profile/', views.profile_view, name='profile'),
    path('profile/edit/', views.profile_edit, name='profile_edit'),
    path('add-note/', views.add_note, name='add_note'),
    path('note/delete/<int:note_id>/', views.delete_note, name='delete_note'),
    path('edit-note/<int:note_id>/', views.edit_note, name='edit_note'),
    
    # Books
    path('upload-book/', views.upload_book, name='upload_book'),
    path('book/edit/<int:book_id>/', views.edit_book, name='edit_book'),
    path('book/delete/<int:book_id>/', views.delete_book, name='delete_book'),

] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)