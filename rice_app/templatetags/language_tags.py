from django import template
from django.utils.translation import get_language
from django.conf import settings
from django.urls import translate_url

register = template.Library()

@register.simple_tag(takes_context=True)
def get_url_tag(context, lang):
    """Get URL for specific language"""
    request = context['request']
    if lang:
        # Use Django's built-in translate_url function
        return translate_url(request.get_full_path(), lang)
    return request.get_full_path()

@register.simple_tag
def get_title(language):
    """Get language title from settings"""
    for code, title in settings.LANGUAGES:
        if code == language:
            return title
    return language

@register.simple_tag
def get_current_language():
    """Get current active language"""
    return get_language()

@register.inclusion_tag('partials/language_selector.html', takes_context=True)
def language_selector(context):
    """Render language selector"""
    current_language = get_language()
    languages = []
    
    for code, title in settings.LANGUAGES:
        url = translate_url(context['request'].get_full_path(), code)
        languages.append({
            'code': code,
            'title': title,
            'url': url,
            'is_active': code == current_language
        })
    
    return {
        'languages': languages,
        'current_language': current_language
    }
