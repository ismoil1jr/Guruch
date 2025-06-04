from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import FileExtensionValidator
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from parler.models import TranslatableModel, TranslatedFields
import os

def validate_video_duration(value):
    """Validate video duration (max 20 seconds for shorts)"""
    # This is a placeholder - in production you'd use a library like moviepy
    # to check actual video duration
    pass

class User(AbstractUser):
    """Custom User model with additional fields"""
    USER_TYPES = (
        ('buyer', _('Buyer')),
        ('seller', _('Seller')),
        ('admin', _('Admin')),
    )
    user_type = models.CharField(
        max_length=10, 
        choices=USER_TYPES, 
        default='buyer',
        verbose_name=_('User Type')
    )
    phone = models.CharField(
        max_length=15, 
        blank=True,
        verbose_name=_('Phone Number')
    )
    address = models.TextField(
        blank=True,
        verbose_name=_('Address')
    )
    profile_image = models.ImageField(
        upload_to='profiles/', 
        blank=True, 
        null=True,
        verbose_name=_('Profile Image')
    )
    
    class Meta:
        verbose_name = _('User')
        verbose_name_plural = _('Users')
    
    def __str__(self):
        return self.username
    
    def get_unread_messages_count(self):
        """Get count of unread messages for this user"""
        return self.received_messages.filter(is_read=False).count()

class SellerRequest(TranslatableModel):
    """Seller application requests"""
    STATUS_CHOICES = (
        ('pending', _('Pending')),
        ('approved', _('Approved')),
        ('rejected', _('Rejected')),
    )
    
    translations = TranslatedFields(
        business_name = models.CharField(
            max_length=200,
            verbose_name=_('Business Name')
        ),
        business_address = models.TextField(
            verbose_name=_('Business Address')
        ),
        description = models.TextField(
            verbose_name=_('Description')
        ),
    )
    
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE,
        verbose_name=_('User')
    )
    phone = models.CharField(
        max_length=15,
        verbose_name=_('Phone Number')
    )
    status = models.CharField(
        max_length=10, 
        choices=STATUS_CHOICES, 
        default='pending',
        verbose_name=_('Status')
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Created At')
    )
    processed_at = models.DateTimeField(
        blank=True, 
        null=True,
        verbose_name=_('Processed At')
    )
    
    class Meta:
        verbose_name = _('Seller Request')
        verbose_name_plural = _('Seller Requests')
    
    def __str__(self):
        return f"{self.safe_translation_getter('business_name', any_language=True)} - {self.get_status_display()}"

class RiceProduct(TranslatableModel):
    """Rice products for sale"""
    RICE_TYPES = (
        ('basmati', _('Basmati')),
        ('jasmine', _('Jasmine')),
        ('brown', _('Brown Rice')),
        ('white', _('White Rice')),
        ('wild', _('Wild Rice')),
        ('arborio', _('Arborio')),
        ('sushi', _('Sushi Rice')),
        ('long_grain', _('Long Grain')),
        ('short_grain', _('Short Grain')),
    )
    
    translations = TranslatedFields(
        name = models.CharField(
            max_length=200,
            verbose_name=_('Product Name')
        ),
        description = models.TextField(
            verbose_name=_('Description')
        ),
        delivery_regions = models.TextField(
            help_text=_("Comma-separated list of delivery regions"),
            verbose_name=_('Delivery Regions')
        ),
    )
    
    seller = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        limit_choices_to={'user_type': 'seller'},
        verbose_name=_('Seller')
    )
    rice_type = models.CharField(
        max_length=20, 
        choices=RICE_TYPES,
        verbose_name=_('Rice Type')
    )
    price_per_kg = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        verbose_name=_('Price per KG')
    )
    location = models.CharField(
        max_length=200,
        verbose_name=_('Location')
    )
    
    # Media files
    video = models.FileField(
        upload_to='products/videos/', 
        validators=[FileExtensionValidator(allowed_extensions=['mp4', 'avi', 'mov'])],
        blank=True, 
        null=True,
        verbose_name=_('Product Video')
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Created At')
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_('Updated At')
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name=_('Is Active')
    )
    
    class Meta:
        verbose_name = _('Rice Product')
        verbose_name_plural = _('Rice Products')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.safe_translation_getter('name', any_language=True)} by {self.seller.username}"

class ProductImage(models.Model):
    """Images for rice products (up to 8 per product)"""
    product = models.ForeignKey(
        RiceProduct, 
        on_delete=models.CASCADE, 
        related_name='images',
        verbose_name=_('Product')
    )
    image = models.ImageField(
        upload_to='products/images/',
        verbose_name=_('Image')
    )
    uploaded_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Uploaded At')
    )
    
    class Meta:
        verbose_name = _('Product Image')
        verbose_name_plural = _('Product Images')
    
    def __str__(self):
        return f"Image for {self.product.safe_translation_getter('name', any_language=True)}"

class Short(TranslatableModel):
    """Short promotional videos (max 20 seconds)"""
    
    translations = TranslatedFields(
        title = models.CharField(
            max_length=200,
            verbose_name=_('Title')
        ),
        description = models.TextField(
            blank=True,
            verbose_name=_('Description')
        ),
    )
    
    seller = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        limit_choices_to={'user_type': 'seller'},
        verbose_name=_('Seller')
    )
    video = models.FileField(
        upload_to='shorts/', 
        validators=[
            FileExtensionValidator(allowed_extensions=['mp4', 'avi', 'mov']),
            validate_video_duration
        ],
        verbose_name=_('Video')
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Created At')
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name=_('Is Active')
    )
    
    class Meta:
        verbose_name = _('Short Video')
        verbose_name_plural = _('Short Videos')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.safe_translation_getter('title', any_language=True)} by {self.seller.username}"

class VideoUploadTracker(models.Model):
    """Track weekly video upload limits (2 per week)"""
    seller = models.ForeignKey(
        User, 
        on_delete=models.CASCADE,
        verbose_name=_('Seller')
    )
    week_start = models.DateField(
        verbose_name=_('Week Start')
    )
    upload_count = models.IntegerField(
        default=0,
        verbose_name=_('Upload Count')
    )
    
    class Meta:
        verbose_name = _('Video Upload Tracker')
        verbose_name_plural = _('Video Upload Trackers')
        unique_together = ('seller', 'week_start')
    
    def __str__(self):
        return f"{self.seller.username} - Week {self.week_start} - {self.upload_count} uploads"

class Like(models.Model):
    """Likes on short videos"""
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE,
        verbose_name=_('User')
    )
    short = models.ForeignKey(
        Short, 
        on_delete=models.CASCADE,
        verbose_name=_('Short Video')
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Created At')
    )
    
    class Meta:
        verbose_name = _('Like')
        verbose_name_plural = _('Likes')
        unique_together = ('user', 'short')
    
    def __str__(self):
        return f"{self.user.username} likes {self.short.safe_translation_getter('title', any_language=True)}"

class Comment(models.Model):
    """Comments on short videos"""
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE,
        verbose_name=_('User')
    )
    short = models.ForeignKey(
        Short, 
        on_delete=models.CASCADE,
        verbose_name=_('Short Video')
    )
    content = models.TextField(
        verbose_name=_('Content')
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Created At')
    )
    
    class Meta:
        verbose_name = _('Comment')
        verbose_name_plural = _('Comments')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Comment by {self.user.username} on {self.short.safe_translation_getter('title', any_language=True)}"

class Subscription(models.Model):
    """User subscriptions to sellers"""
    subscriber = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='subscriptions',
        verbose_name=_('Subscriber')
    )
    seller = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='subscribers',
        verbose_name=_('Seller')
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Created At')
    )
    
    class Meta:
        verbose_name = _('Subscription')
        verbose_name_plural = _('Subscriptions')
        unique_together = ('subscriber', 'seller')
    
    def __str__(self):
        return f"{self.subscriber.username} subscribes to {self.seller.username}"

class Favorite(models.Model):
    """User favorite products"""
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='favorites',
        verbose_name=_('User')
    )
    product = models.ForeignKey(
        RiceProduct,
        on_delete=models.CASCADE,
        related_name='favorited_by',
        verbose_name=_('Product')
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Created At')
    )
    
    class Meta:
        verbose_name = _('Favorite')
        verbose_name_plural = _('Favorites')
        unique_together = ('user', 'product')
    
    def __str__(self):
        return f"{self.user.username} favorited {self.product.safe_translation_getter('name', any_language=True)}"

class Message(models.Model):
    """Messages between users"""
    sender = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='sent_messages',
        verbose_name=_('Sender')
    )
    recipient = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='received_messages',
        verbose_name=_('Recipient')
    )
    subject = models.CharField(
        max_length=255,
        verbose_name=_('Subject')
    )
    content = models.TextField(
        verbose_name=_('Content')
    )
    is_read = models.BooleanField(
        default=False,
        verbose_name=_('Is Read')
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Created At')
    )
    
    class Meta:
        verbose_name = _('Message')
        verbose_name_plural = _('Messages')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Message from {self.sender.username} to {self.recipient.username}"
