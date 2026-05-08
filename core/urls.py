from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.feed_view, name='feed'),
    path('profile/<str:username>/', views.profile_view, name='profile'),
    path('post/<int:post_id>/', views.post_detail, name='post_detail'),
    path('create_post/', views.create_post, name='create_post'),
    path('post/<int:post_id>/delete/', views.delete_post, name='delete_post'),
    path('discover/', views.discover_view, name='discover'),
    
    # API endpoints
    path('api/like/<int:post_id>/', views.toggle_like, name='toggle_like'),
    path('api/follow/<int:user_id>/', views.toggle_follow, name='toggle_follow'),
    path('api/comment/<int:post_id>/', views.add_comment, name='add_comment'),
    path('api/update_profile_picture/', views.update_profile_picture, name='update_profile_picture'),
    
    # Auth
    path('register/', views.register_view, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
]
