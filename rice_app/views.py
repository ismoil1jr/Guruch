from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.core.paginator import Paginator
from django.db.models import Q, Count
from django.utils.translation import get_language, activate
from parler.utils.context import switch_language
from datetime import datetime, timedelta
import json
import logging

from .models import User, SellerRequest, RiceProduct, ProductImage, Short, Like, Comment, Subscription, VideoUploadTracker, Favorite, Message
from .forms import RiceProductForm, ShortForm, SellerRequestForm

# Set up logging
logger = logging.getLogger(__name__)

def home(request):
    """Homepage showing all rice products with current language translations"""
    current_language = get_language()
    
    # Get products and set language context
    products = RiceProduct.objects.filter(is_active=True).select_related('seller').prefetch_related('images')
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        products = products.filter(
            Q(translations__name__icontains=search_query) | 
            Q(rice_type__icontains=search_query) |
            Q(location__icontains=search_query)
        )
    
    # Filter by rice type
    rice_type = request.GET.get('rice_type', '')
    if rice_type:
        products = products.filter(rice_type=rice_type)
    
    # Get distinct products
    products = products.distinct()
    
    # Add favorite status for each product if user is authenticated
    if request.user.is_authenticated:
        user_favorites = Favorite.objects.filter(user=request.user).values_list('product_id', flat=True)
        for product in products:
            product.is_favorite = product.id in user_favorites
        
        # Get unread messages count
        unread_messages_count = request.user.get_unread_messages_count()
    else:
        unread_messages_count = 0
    
    # Pagination
    paginator = Paginator(products, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    rice_types = RiceProduct.RICE_TYPES
    
    context = {
        'page_obj': page_obj,
        'rice_types': rice_types,
        'search_query': search_query,
        'selected_rice_type': rice_type,
        'current_language': current_language,
        'unread_messages_count': unread_messages_count,
    }
    return render(request, 'home.html', context)

def category_view(request, category_slug):
    """View products by category"""
    current_language = get_language()
    
    # Map slug to rice_type
    category_map = {
        'basmati': 'basmati',
        'jasmine': 'jasmine',
        'brown': 'brown',
        'white': 'white',
        'wild': 'wild',
        'arborio': 'arborio',
        'sushi': 'sushi',
        'long-grain': 'long_grain',
        'short-grain': 'short_grain',
    }
    
    rice_type = category_map.get(category_slug)
    if not rice_type:
        # Handle invalid category
        return redirect('home')
    
    # Get products by rice type
    products = RiceProduct.objects.filter(
        is_active=True, 
        rice_type=rice_type
    ).select_related('seller').prefetch_related('images')
    
    # Add favorite status for each product if user is authenticated
    if request.user.is_authenticated:
        user_favorites = Favorite.objects.filter(user=request.user).values_list('product_id', flat=True)
        for product in products:
            product.is_favorite = product.id in user_favorites
        
        # Get unread messages count
        unread_messages_count = request.user.get_unread_messages_count()
    else:
        unread_messages_count = 0
    
    # Pagination
    paginator = Paginator(products, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Get display name for category
    category_display = dict(RiceProduct.RICE_TYPES).get(rice_type, rice_type.replace('_', ' ').title())
    
    context = {
        'page_obj': page_obj,
        'category': category_display,
        'category_slug': category_slug,
        'rice_types': RiceProduct.RICE_TYPES,
        'current_language': current_language,
        'unread_messages_count': unread_messages_count,
    }
    return render(request, 'category.html', context)

def register_view(request):
    """Handle user registration - simplified and more reliable"""
    if request.method == 'POST':
        try:
            # Log the request for debugging
            logger.info(f"Registration attempt from IP: {request.META.get('REMOTE_ADDR')}")
            
            # Handle both JSON and form data
            if request.content_type and 'application/json' in request.content_type:
                try:
                    data = json.loads(request.body.decode('utf-8'))
                    logger.info("Received JSON data")
                except (json.JSONDecodeError, UnicodeDecodeError) as e:
                    logger.error(f"JSON decode error: {str(e)}")
                    return JsonResponse({
                        'success': False, 
                        'message': 'Invalid JSON data format'
                    })
            else:
                # Form data
                data = request.POST.dict()
                logger.info("Received form data")
            
            # Extract and validate fields
            username = data.get('username', '').strip()
            email = data.get('email', '').strip().lower()
            password = data.get('password', '').strip()
            phone = data.get('phone', '').strip()
            address = data.get('address', '').strip()
            
            logger.info(f"Registration data: username={username}, email={email}")
            
            # Validation
            errors = []
            
            if not username:
                errors.append('Username is required')
            elif len(username) < 3:
                errors.append('Username must be at least 3 characters long')
            elif len(username) > 30:
                errors.append('Username must be less than 30 characters')
            elif User.objects.filter(username__iexact=username).exists():
                errors.append('Username already exists')
            
            if not email:
                errors.append('Email is required')
            else:
                # Simple email validation
                import re
                email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
                if not re.match(email_pattern, email):
                    errors.append('Please enter a valid email address')
                elif User.objects.filter(email__iexact=email).exists():
                    errors.append('Email already exists')
            
            if not password:
                errors.append('Password is required')
            elif len(password) < 6:
                errors.append('Password must be at least 6 characters long')
            
            # If there are validation errors, return them
            if errors:
                logger.warning(f"Validation errors: {errors}")
                return JsonResponse({
                    'success': False,
                    'message': '; '.join(errors)
                })
            
            # Create the user
            try:
                user = User.objects.create_user(
                    username=username,
                    email=email,
                    password=password,
                    phone=phone,
                    address=address,
                    user_type='buyer'  # Default to buyer
                )
                
                logger.info(f"User created successfully: {username}")
                
                # Log the user in
                login(request, user)
                
                logger.info(f"User logged in successfully: {username}")
                
                return JsonResponse({
                    'success': True,
                    'message': f'Welcome {username}! Registration successful!',
                    'redirect_url': '/'
                })
                
            except Exception as e:
                logger.error(f"Error creating user: {str(e)}")
                return JsonResponse({
                    'success': False,
                    'message': f'Failed to create account: {str(e)}'
                })
                
        except Exception as e:
            logger.error(f"Unexpected registration error: {str(e)}")
            return JsonResponse({
                'success': False,
                'message': 'An unexpected error occurred. Please try again.'
            })
    
    # GET request
    return JsonResponse({
        'success': False,
        'message': 'Only POST method is allowed'
    })

def login_view(request):
    """Handle user login"""
    if request.method == 'POST':
        try:
            # Handle both JSON and form data
            if request.content_type and 'application/json' in request.content_type:
                try:
                    data = json.loads(request.body.decode('utf-8'))
                except (json.JSONDecodeError, UnicodeDecodeError):
                    return JsonResponse({'success': False, 'message': 'Invalid JSON data'})
            else:
                data = request.POST.dict()
            
            username = data.get('username', '').strip()
            password = data.get('password', '').strip()
            
            if not username or not password:
                return JsonResponse({
                    'success': False, 
                    'message': 'Username and password are required'
                })
            
            # Authenticate user
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                if user.is_active:
                    login(request, user)
                    logger.info(f"User logged in: {username}")
                    return JsonResponse({
                        'success': True, 
                        'message': f'Welcome back, {user.username}!',
                        'redirect_url': '/'
                    })
                else:
                    return JsonResponse({
                        'success': False, 
                        'message': 'Your account is disabled'
                    })
            else:
                return JsonResponse({
                    'success': False, 
                    'message': 'Invalid username or password'
                })
                
        except Exception as e:
            logger.error(f"Login error: {str(e)}")
            return JsonResponse({
                'success': False, 
                'message': 'An error occurred during login'
            })
    
    return JsonResponse({'success': False, 'message': 'Invalid request method'})

def logout_view(request):
    logout(request)
    return redirect('home')

@login_required
def profile_view(request):
    """User's own profile page"""
    user = request.user
    current_language = get_language()
    
    if request.method == 'POST':
        # Handle profile update
        email = request.POST.get('email')
        phone = request.POST.get('phone', '')
        address = request.POST.get('address', '')
        profile_image = request.FILES.get('profile_image')
        
        user.email = email
        user.phone = phone
        user.address = address
        
        if profile_image:
            user.profile_image = profile_image
            
        user.save()
        messages.success(request, 'Profile updated successfully!')
        return redirect('profile')
    
    # Get unread messages count
    unread_messages_count = user.get_unread_messages_count()
    
    if user.user_type == 'seller':
        products = RiceProduct.objects.filter(seller=user).prefetch_related('images')
        shorts = Short.objects.filter(seller=user, is_active=True)
        subscriber_count = Subscription.objects.filter(seller=user).count()
        
        context = {
            'user': user,
            'products': products,
            'shorts': shorts,
            'subscriber_count': subscriber_count,
            'rice_types': RiceProduct.RICE_TYPES,
            'current_language': current_language,
            'unread_messages_count': unread_messages_count,
        }
    else:
        # For buyers, show their favorites and subscriptions
        favorites = Favorite.objects.filter(user=user).select_related('product').prefetch_related('product__images')
        subscriptions = Subscription.objects.filter(subscriber=user).select_related('seller')
        
        context = {
            'user': user,
            'favorites': favorites,
            'subscriptions': subscriptions,
            'current_language': current_language,
            'unread_messages_count': unread_messages_count,
        }
    
    return render(request, 'profile.html', context)

def seller_profile_view(request, seller_id):
    """View a seller's public profile"""
    seller = get_object_or_404(User, id=seller_id, user_type='seller')
    current_language = get_language()
    
    products = RiceProduct.objects.filter(seller=seller, is_active=True).prefetch_related('images')
    shorts = Short.objects.filter(seller=seller, is_active=True)
    
    is_subscribed = False
    unread_messages_count = 0
    
    if request.user.is_authenticated:
        is_subscribed = Subscription.objects.filter(subscriber=request.user, seller=seller).exists()
        unread_messages_count = request.user.get_unread_messages_count()
        
        # Add favorite status for each product
        user_favorites = Favorite.objects.filter(user=request.user).values_list('product_id', flat=True)
        for product in products:
            product.is_favorite = product.id in user_favorites
    
    context = {
        'seller': seller,
        'products': products,
        'shorts': shorts,
        'is_subscribed': is_subscribed,
        'current_language': current_language,
        'unread_messages_count': unread_messages_count,
    }
    return render(request, 'seller_profile.html', context)

@login_required
def become_seller_view(request):
    """Handle seller registration requests"""
    if request.user.user_type == 'seller':
        messages.info(request, 'You are already a seller.')
        return redirect('profile')
    
    # Check if user already has a pending request
    existing_request = SellerRequest.objects.filter(user=request.user, status='pending').first()
    if existing_request:
        messages.info(request, 'Your seller request is already pending approval.')
        return redirect('profile')
    
    if request.method == 'POST':
        form = SellerRequestForm(request.POST)
        if form.is_valid():
            seller_request = form.save(commit=False)
            seller_request.user = request.user
            seller_request.save()
            
            # Save translations
            for language in ['uz', 'ru', 'en']:
                if form.cleaned_data.get(f'business_name_{language}'):
                    seller_request.set_current_language(language)
                    seller_request.business_name = form.cleaned_data[f'business_name_{language}']
                    seller_request.business_address = form.cleaned_data[f'business_address_{language}']
                    seller_request.description = form.cleaned_data[f'description_{language}']
                    seller_request.save()
            
            messages.success(request, 'Your request has been successfully sent. We will review it shortly.')
            return redirect('profile')
    else:
        form = SellerRequestForm()
    
    # Get unread messages count
    unread_messages_count = request.user.get_unread_messages_count()
    
    return render(request, 'become_seller.html', {
        'form': form,
        'unread_messages_count': unread_messages_count,
    })

@login_required
def add_product_view(request):
    """Add new rice product (sellers only)"""
    if request.user.user_type != 'seller':
        messages.error(request, 'Only sellers can add products.')
        return redirect('home')
    
    if request.method == 'POST':
        form = RiceProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.seller = request.user
            product.save()
            
            # Save translations
            for language in ['uz', 'ru', 'en']:
                if form.cleaned_data.get(f'name_{language}'):
                    product.set_current_language(language)
                    product.name = form.cleaned_data[f'name_{language}']
                    product.description = form.cleaned_data[f'description_{language}']
                    product.delivery_regions = form.cleaned_data[f'delivery_regions_{language}']
                    product.save()
            
            # Handle multiple images (up to 8)
            images = request.FILES.getlist('images')
            for i, image in enumerate(images[:8]):  # Limit to 8 images
                ProductImage.objects.create(product=product, image=image)
            
            messages.success(request, 'Product added successfully!')
            return redirect('profile')
    else:
        form = RiceProductForm()
    
    # Get unread messages count
    unread_messages_count = request.user.get_unread_messages_count()
    
    return render(request, 'add_product.html', {
        'form': form,
        'rice_types': RiceProduct.RICE_TYPES,
        'unread_messages_count': unread_messages_count,
    })

@login_required
def edit_product_view(request, product_id):
    """Edit existing rice product (sellers only)"""
    product = get_object_or_404(RiceProduct, id=product_id)
    
    # Check if the user is the owner of the product
    if request.user != product.seller:
        messages.error(request, 'You can only edit your own products.')
        return redirect('profile')
    
    if request.method == 'POST':
        form = RiceProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            product = form.save()
            
            # Save translations
            for language in ['uz', 'ru', 'en']:
                if form.cleaned_data.get(f'name_{language}'):
                    product.set_current_language(language)
                    product.name = form.cleaned_data[f'name_{language}']
                    product.description = form.cleaned_data[f'description_{language}']
                    product.delivery_regions = form.cleaned_data[f'delivery_regions_{language}']
                    product.save()
            
            # Handle new images (up to 8 total)
            images = request.FILES.getlist('images')
            current_images_count = product.images.count()
            remaining_slots = 8 - current_images_count
            
            for i, image in enumerate(images[:remaining_slots]):
                ProductImage.objects.create(product=product, image=image)
            
            messages.success(request, 'Product updated successfully!')
            return redirect('profile')
    else:
        form = RiceProductForm(instance=product)
        
        # Pre-populate translation fields
        for language in ['uz', 'ru', 'en']:
            product.set_current_language(language)
            form.initial[f'name_{language}'] = product.name
            form.initial[f'description_{language}'] = product.description
            form.initial[f'delivery_regions_{language}'] = product.delivery_regions
    
    # Get unread messages count
    unread_messages_count = request.user.get_unread_messages_count()
    
    return render(request, 'edit_product.html', {
        'form': form,
        'product': product,
        'rice_types': RiceProduct.RICE_TYPES,
        'unread_messages_count': unread_messages_count,
    })

@login_required
def delete_product_view(request, product_id):
    """Delete a product (sellers only)"""
    product = get_object_or_404(RiceProduct, id=product_id)
    
    # Check if the user is the owner of the product
    if request.user != product.seller:
        messages.error(request, 'You can only delete your own products.')
        return redirect('profile')
    
    if request.method == 'POST':
        product_name = product.safe_translation_getter('name', any_language=True)
        product.delete()
        messages.success(request, f'Product "{product_name}" deleted successfully!')
        return redirect('profile')
    
    # GET request - show confirmation page
    unread_messages_count = request.user.get_unread_messages_count()
    
    return render(request, 'delete_product.html', {
        'product': product,
        'unread_messages_count': unread_messages_count,
    })

@login_required
def delete_product_image_view(request, image_id):
    """Delete a product image"""
    image = get_object_or_404(ProductImage, id=image_id)
    
    # Check if the user is the owner of the product
    if request.user != image.product.seller:
        return JsonResponse({'success': False, 'message': 'You can only delete images of your own products.'})
    
    if request.method == 'POST':
        image.delete()
        return JsonResponse({'success': True})
    
    return JsonResponse({'success': False, 'message': 'Invalid request method'})

@login_required
def add_short_view(request):
    """Add new short video (sellers only)"""
    if request.user.user_type != 'seller':
        messages.error(request, 'Only sellers can add shorts.')
        return redirect('home')
    
    # Check weekly upload limit
    today = datetime.now().date()
    week_start = today - timedelta(days=today.weekday())
    
    tracker, created = VideoUploadTracker.objects.get_or_create(
        seller=request.user,
        week_start=week_start,
        defaults={'upload_count': 0}
    )
    
    if tracker.upload_count >= 2:
        messages.error(request, 'You have reached your weekly upload limit of 2 videos.')
        return redirect('profile')
    
    if request.method == 'POST':
        form = ShortForm(request.POST, request.FILES)
        if form.is_valid():
            short = form.save(commit=False)
            short.seller = request.user
            short.save()
            
            # Save translations
            for language in ['uz', 'ru', 'en']:
                if form.cleaned_data.get(f'title_{language}'):
                    short.set_current_language(language)
                    short.title = form.cleaned_data[f'title_{language}']
                    short.description = form.cleaned_data.get(f'description_{language}', '')
                    short.save()
            
            # Update upload count
            tracker.upload_count += 1
            tracker.save()
            
            messages.success(request, 'Short video uploaded successfully!')
            return redirect('profile')
    else:
        form = ShortForm()
    
    remaining_uploads = 2 - tracker.upload_count
    
    # Get unread messages count
    unread_messages_count = request.user.get_unread_messages_count()
    
    return render(request, 'add_short.html', {
        'form': form,
        'remaining_uploads': remaining_uploads,
        'unread_messages_count': unread_messages_count,
    })

@login_required
def edit_short_view(request, short_id):
    """Edit existing short video (sellers only)"""
    short = get_object_or_404(Short, id=short_id)
    
    # Check if the user is the owner of the short
    if request.user != short.seller:
        messages.error(request, 'You can only edit your own shorts.')
        return redirect('profile')
    
    if request.method == 'POST':
        form = ShortForm(request.POST, request.FILES, instance=short)
        if form.is_valid():
            short = form.save()
            
            # Save translations
            for language in ['uz', 'ru', 'en']:
                if form.cleaned_data.get(f'title_{language}'):
                    short.set_current_language(language)
                    short.title = form.cleaned_data[f'title_{language}']
                    short.description = form.cleaned_data.get(f'description_{language}', '')
                    short.save()
            
            messages.success(request, 'Short video updated successfully!')
            return redirect('profile')
    else:
        form = ShortForm(instance=short)
        
        # Pre-populate translation fields
        for language in ['uz', 'ru', 'en']:
            short.set_current_language(language)
            form.initial[f'title_{language}'] = short.title
            form.initial[f'description_{language}'] = short.description
    
    # Get unread messages count
    unread_messages_count = request.user.get_unread_messages_count()
    
    return render(request, 'edit_short.html', {
        'form': form,
        'short': short,
        'unread_messages_count': unread_messages_count,
    })

@login_required
def delete_short_view(request, short_id):
    """Delete a short video (sellers only)"""
    short = get_object_or_404(Short, id=short_id)
    
    # Check if the user is the owner of the short
    if request.user != short.seller:
        messages.error(request, 'You can only delete your own shorts.')
        return redirect('profile')
    
    if request.method == 'POST':
        short_title = short.safe_translation_getter('title', any_language=True)
        short.delete()
        messages.success(request, f'Short video "{short_title}" deleted successfully!')
        return redirect('profile')
    
    # GET request - show confirmation page
    unread_messages_count = request.user.get_unread_messages_count()
    
    return render(request, 'delete_short.html', {
        'short': short,
        'unread_messages_count': unread_messages_count,
    })

def shorts_view(request):
    """View all shorts with current language translations"""
    current_language = get_language()
    
    shorts = Short.objects.filter(is_active=True).select_related('seller').annotate(
        like_count=Count('like'),
        comment_count=Count('comment')
    ).order_by('-created_at')
    
    # Add user's like status for each short if authenticated
    unread_messages_count = 0
    if request.user.is_authenticated:
        for short in shorts:
            short.user_liked = Like.objects.filter(user=request.user, short=short).exists()
        
        # Get unread messages count
        unread_messages_count = request.user.get_unread_messages_count()
    
    paginator = Paginator(shorts, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'shorts.html', {
        'page_obj': page_obj,
        'current_language': current_language,
        'unread_messages_count': unread_messages_count,
    })

@login_required
@csrf_exempt
def toggle_like_view(request):
    """Toggle like on a short"""
    if request.method == 'POST':
        data = json.loads(request.body)
        short_id = data.get('short_id')
        
        short = get_object_or_404(Short, id=short_id)
        like, created = Like.objects.get_or_create(user=request.user, short=short)
        
        if not created:
            like.delete()
            liked = False
        else:
            liked = True
        
        like_count = Like.objects.filter(short=short).count()
        
        return JsonResponse({
            'success': True,
            'liked': liked,
            'like_count': like_count
        })
    
    return JsonResponse({'success': False})

@login_required
@csrf_exempt
def add_comment_view(request):
    """Add comment to a short"""
    if request.method == 'POST':
        data = json.loads(request.body)
        short_id = data.get('short_id')
        content = data.get('content')
        
        short = get_object_or_404(Short, id=short_id)
        comment = Comment.objects.create(
            user=request.user,
            short=short,
            content=content
        )
        
        return JsonResponse({
            'success': True,
            'comment': {
                'id': comment.id,
                'username': comment.user.username,
                'content': comment.content,
                'created_at': comment.created_at.strftime('%Y-%m-%d %H:%M')
            }
        })
    
    return JsonResponse({'success': False})

def get_comments_view(request):
    """Get comments for a short"""
    short_id = request.GET.get('short_id')
    
    if not short_id:
        return JsonResponse({'success': False, 'message': 'Short ID is required'})
    
    short = get_object_or_404(Short, id=short_id)
    comments = Comment.objects.filter(short=short).select_related('user').order_by('-created_at')
    
    comments_data = []
    for comment in comments:
        comments_data.append({
            'id': comment.id,
            'username': comment.user.username,
            'content': comment.content,
            'created_at': comment.created_at.strftime('%Y-%m-%d %H:%M')
        })
    
    return JsonResponse({
        'success': True,
        'comments': comments_data
    })

@login_required
@csrf_exempt
def toggle_subscription_view(request):
    """Toggle subscription to a seller"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            seller_id = data.get('seller_id')
            
            if not seller_id:
                return JsonResponse({'success': False, 'message': 'Seller ID is required'})
            
            seller = get_object_or_404(User, id=seller_id, user_type='seller')
            subscription, created = Subscription.objects.get_or_create(
                subscriber=request.user,
                seller=seller
            )
            
            if not created:
                subscription.delete()
                subscribed = False
            else:
                subscribed = True
            
            return JsonResponse({
                'success': True,
                'subscribed': subscribed,
                'message': 'Subscription updated successfully'
            })
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)})
    
    return JsonResponse({'success': False, 'message': 'Invalid request method'})

@login_required
@csrf_exempt
def toggle_favorite_view(request):
    """Toggle favorite status for a product"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            product_id = data.get('product_id')
            
            if not product_id:
                return JsonResponse({'success': False, 'message': 'Product ID is required'})
            
            product = get_object_or_404(RiceProduct, id=product_id)
            favorite, created = Favorite.objects.get_or_create(
                user=request.user,
                product=product
            )
            
            if not created:
                favorite.delete()
                is_favorite = False
            else:
                is_favorite = True
            
            return JsonResponse({
                'success': True,
                'is_favorite': is_favorite,
                'message': 'Favorite updated successfully'
            })
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)})
    
    return JsonResponse({'success': False, 'message': 'Invalid request method'})

@login_required
def messages_view(request):
    """Display user conversations and messages"""
    selected_user_id = request.GET.get('user')
    selected_user = None
    messages_list = []
    
    # Get all users who have conversations with the current user
    conversation_users = User.objects.filter(
        Q(sent_messages__recipient=request.user) | 
        Q(received_messages__sender=request.user)
    ).distinct()
    
    # Add unread message count for each user
    for user in conversation_users:
        user.unread_count = user.sent_messages.filter(
            recipient=request.user, 
            is_read=False
        ).count()
        user.has_unread = user.unread_count > 0
    
    # If a specific user is selected, get the conversation
    if selected_user_id:
        try:
            selected_user = User.objects.get(id=selected_user_id)
            
            # Get messages between current user and selected user
            messages_list = Message.objects.filter(
                Q(sender=request.user, recipient=selected_user) |
                Q(sender=selected_user, recipient=request.user)
            ).select_related('sender', 'recipient').order_by('created_at')
            
            # Mark messages from selected user as read
            Message.objects.filter(
                sender=selected_user,
                recipient=request.user,
                is_read=False
            ).update(is_read=True)
            
        except User.DoesNotExist:
            selected_user = None
    
    # Get unread messages count for navbar
    unread_messages_count = request.user.get_unread_messages_count()
    
    context = {
        'conversation_users': conversation_users,
        'selected_user': selected_user,
        'messages_list': messages_list,
        'unread_messages_count': unread_messages_count,
    }
    return render(request, 'messages.html', context)

@login_required
def send_message_view(request):
    """Send a message to another user"""
    if request.method == 'POST':
        recipient_id = request.POST.get('recipient_id')
        subject = request.POST.get('subject', '')
        content = request.POST.get('content')
        
        if not recipient_id or not content:
            return JsonResponse({'success': False, 'message': 'Recipient and content are required'})
        
        try:
            recipient = User.objects.get(id=recipient_id)
        except User.DoesNotExist:
            return JsonResponse({'success': False, 'message': 'Recipient not found'})
        
        # Create the message
        message = Message.objects.create(
            sender=request.user,
            recipient=recipient,
            subject=subject,
            content=content
        )
        
        return JsonResponse({
            'success': True,
            'message': {
                'id': message.id,
                'sender': request.user.username,
                'subject': message.subject,
                'content': message.content,
                'created_at': message.created_at.strftime('%Y-%m-%d %H:%M')
            }
        })
    
    return JsonResponse({'success': False, 'message': 'Invalid request method'})

@login_required
def contact_seller_view(request, seller_id):
    """Contact a seller"""
    seller = get_object_or_404(User, id=seller_id, user_type='seller')
    
    if request.method == 'POST':
        subject = request.POST.get('subject')
        content = request.POST.get('content')
        
        if not content:
            messages.error(request, 'Message content is required')
            return redirect('seller_profile', seller_id=seller_id)
        
        # Create the message
        Message.objects.create(
            sender=request.user,
            recipient=seller,
            subject=subject,
            content=content
        )
        
        messages.success(request, f'Message sent to {seller.username}')
        return redirect('seller_profile', seller_id=seller_id)
    
    # Get unread messages count
    unread_messages_count = request.user.get_unread_messages_count()
    
    return render(request, 'contact_seller.html', {
        'seller': seller,
        'unread_messages_count': unread_messages_count,
    })
