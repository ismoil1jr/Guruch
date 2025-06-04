from django import forms
from django.utils.translation import gettext_lazy as _
from parler.forms import TranslatableModelForm
from .models import RiceProduct, Short, SellerRequest

class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True

class MultipleFileField(forms.FileField):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", MultipleFileInput())
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        single_file_clean = super().clean
        if isinstance(data, (list, tuple)):
            result = [single_file_clean(d, initial) for d in data]
        else:
            result = single_file_clean(data, initial)
        return result

class RiceProductForm(TranslatableModelForm):
    """Form for adding/editing rice products with translations"""
    
    class Meta:
        model = RiceProduct
        fields = ['rice_type', 'price_per_kg', 'location', 'video']
        widgets = {
            'rice_type': forms.Select(attrs={'class': 'form-select'}),
            'price_per_kg': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'location': forms.TextInput(attrs={'class': 'form-control'}),
            'video': forms.FileInput(attrs={'class': 'form-control', 'accept': 'video/*'}),
        }
    
    # Translatable fields
    name_uz = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        label=_('Product Name (Uzbek)')
    )
    name_ru = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        label=_('Product Name (Russian)')
    )
    name_en = forms.CharField(
        max_length=200,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        label=_('Product Name (English)')
    )
    
    description_uz = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        label=_('Description (Uzbek)')
    )
    description_ru = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        label=_('Description (Russian)')
    )
    description_en = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        label=_('Description (English)')
    )
    
    delivery_regions_uz = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        label=_('Delivery Regions (Uzbek)'),
        help_text=_('Comma-separated list')
    )
    delivery_regions_ru = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        label=_('Delivery Regions (Russian)'),
        help_text=_('Comma-separated list')
    )
    delivery_regions_en = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        label=_('Delivery Regions (English)'),
        help_text=_('Comma-separated list')
    )
    
    images = MultipleFileField(
        widget=MultipleFileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
        required=False,
        label=_('Product Images (Max 8)')
    )

class ShortForm(TranslatableModelForm):
    """Form for adding/editing short videos with translations"""
    
    class Meta:
        model = Short
        fields = ['video']
        widgets = {
            'video': forms.FileInput(attrs={'class': 'form-control', 'accept': 'video/*'}),
        }
    
    # Translatable fields
    title_uz = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        label=_('Title (Uzbek)')
    )
    title_ru = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        label=_('Title (Russian)')
    )
    title_en = forms.CharField(
        max_length=200,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        label=_('Title (English)')
    )
    
    description_uz = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        label=_('Description (Uzbek)')
    )
    description_ru = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        label=_('Description (Russian)')
    )
    description_en = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        label=_('Description (English)')
    )

class SellerRequestForm(TranslatableModelForm):
    """Form for seller requests with translations"""
    
    class Meta:
        model = SellerRequest
        fields = ['phone']
        widgets = {
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
        }
    
    # Translatable fields
    business_name_uz = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        label=_('Business Name (Uzbek)')
    )
    business_name_ru = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        label=_('Business Name (Russian)')
    )
    business_name_en = forms.CharField(
        max_length=200,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        label=_('Business Name (English)')
    )
    
    business_address_uz = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        label=_('Business Address (Uzbek)')
    )
    business_address_ru = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        label=_('Business Address (Russian)')
    )
    business_address_en = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        label=_('Business Address (English)')
    )
    
    description_uz = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        label=_('Description (Uzbek)')
    )
    description_ru = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        label=_('Description (Russian)')
    )
    description_en = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        label=_('Description (English)')
    )
