from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from parler.admin import TranslatableAdmin
from .models import (
    User, SellerRequest, RiceProduct, ProductImage, 
    Short, VideoUploadTracker, Like, Comment, Subscription, Favorite, Message
)

# Unregister the default User admin if it exists
try:
    admin.site.unregister(User)
except admin.sites.NotRegistered:
    pass

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'user_type', 'is_staff', 'date_joined')
    list_filter = ('user_type', 'is_staff', 'is_superuser', 'is_active')
    search_fields = ('username', 'email', 'phone')
    
    fieldsets = UserAdmin.fieldsets + (
        ('Additional Info', {
            'fields': ('user_type', 'phone', 'address', 'profile_image')
        }),
    )

@admin.register(SellerRequest)
class SellerRequestAdmin(TranslatableAdmin):
    list_display = ('get_business_name', 'user', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('translations__business_name', 'user__username')
    readonly_fields = ('created_at',)
    
    def get_business_name(self, obj):
        return obj.safe_translation_getter('business_name', any_language=True)
    get_business_name.short_description = 'Business Name'

class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    max_num = 8

@admin.register(RiceProduct)
class RiceProductAdmin(TranslatableAdmin):
    list_display = ('get_name', 'seller', 'rice_type', 'price_per_kg', 'location', 'is_active', 'created_at')
    list_filter = ('rice_type', 'is_active', 'created_at', 'seller')
    search_fields = ('translations__name', 'seller__username', 'location')
    readonly_fields = ('created_at', 'updated_at')
    inlines = [ProductImageInline]
    
    def get_name(self, obj):
        return obj.safe_translation_getter('name', any_language=True)
    get_name.short_description = 'Product Name'

@admin.register(Short)
class ShortAdmin(TranslatableAdmin):
    list_display = ('get_title', 'seller', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at', 'seller')
    search_fields = ('translations__title', 'seller__username')
    readonly_fields = ('created_at',)
    
    def get_title(self, obj):
        return obj.safe_translation_getter('title', any_language=True)
    get_title.short_description = 'Title'

@admin.register(VideoUploadTracker)
class VideoUploadTrackerAdmin(admin.ModelAdmin):
    list_display = ('seller', 'week_start', 'upload_count')
    list_filter = ('week_start', 'upload_count')
    search_fields = ('seller__username',)

@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ('user', 'get_short_title', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'short__translations__title')
    
    def get_short_title(self, obj):
        return obj.short.safe_translation_getter('title', any_language=True)
    get_short_title.short_description = 'Short Title'

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('user', 'get_short_title', 'content_preview', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'short__translations__title', 'content')
    
    def get_short_title(self, obj):
        return obj.short.safe_translation_getter('title', any_language=True)
    get_short_title.short_description = 'Short Title'
    
    def content_preview(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Content Preview'

@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ('subscriber', 'seller', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('subscriber__username', 'seller__username')

@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ('user', 'get_product_name', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'product__translations__name')
    
    def get_product_name(self, obj):
        return obj.product.safe_translation_getter('name', any_language=True)
    get_product_name.short_description = 'Product Name'

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('sender', 'recipient', 'subject', 'is_read', 'created_at')
    list_filter = ('is_read', 'created_at')
    search_fields = ('sender__username', 'recipient__username', 'subject', 'content')
    readonly_fields = ('created_at',)
