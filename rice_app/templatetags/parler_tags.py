from django import template
from django.utils.translation import get_language
from parler.utils.context import switch_language

register = template.Library()

@register.simple_tag
def get_translated_field(obj, field_name, language=None):
    """Get translated field value for specific language"""
    if not language:
        language = get_language()
    
    try:
        # Try to get the translation for the specified language
        with switch_language(obj, language):
            return getattr(obj, field_name, '')
    except:
        # Fallback to safe_translation_getter
        try:
            return obj.safe_translation_getter(field_name, any_language=True) or ''
        except:
            return ''

@register.filter
def get_translation(obj, language):
    """Filter to get translation for specific language"""
    try:
        with switch_language(obj, language):
            return obj
    except:
        return obj
