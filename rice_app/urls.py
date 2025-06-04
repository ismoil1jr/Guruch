from django.urls import path
from . import views

urlpatterns = [
    # Main pages
    path('', views.home, name='home'),
    path('shorts/', views.shorts_view, name='shorts'),
    
    # Authentication
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    
    # User profiles
    path('profile/', views.profile_view, name='profile'),
    path('seller/<int:seller_id>/', views.seller_profile_view, name='seller_profile'),
    
    # Seller functionality
    path('become-seller/', views.become_seller_view, name='become_seller'),
    path('add-product/', views.add_product_view, name='add_product'),
    path('edit-product/<int:product_id>/', views.edit_product_view, name='edit_product'),
    path('delete-product/<int:product_id>/', views.delete_product_view, name='delete_product'),
    path('delete-product-image/<int:image_id>/', views.delete_product_image_view, name='delete_product_image'),
    path('add-short/', views.add_short_view, name='add_short'),
    path('edit-short/<int:short_id>/', views.edit_short_view, name='edit_short'),
    path('delete-short/<int:short_id>/', views.delete_short_view, name='delete_short'),
    
    # Messaging
    path('messages/', views.messages_view, name='messages'),
    path('send-message/', views.send_message_view, name='send_message'),
    path('contact-seller/<int:seller_id>/', views.contact_seller_view, name='contact_seller'),
    
    # AJAX endpoints
    path('toggle-like/', views.toggle_like_view, name='toggle_like'),
    path('add-comment/', views.add_comment_view, name='add_comment'),
    path('get-comments/', views.get_comments_view, name='get_comments'),
    path('toggle-subscription/', views.toggle_subscription_view, name='toggle_subscription'),
    path('toggle-favorite/', views.toggle_favorite_view, name='toggle_favorite'),
]
