# In your app/templatetags/message_tags.py
from django import template

register = template.Library()

@register.inclusion_tag('partials/unread_badge.html')
def unread_message_badge(receiver, sender):
    unread_count = receiver.received_messages.filter(sender=sender, is_read=False).count()
    return {
        'unread_count': unread_count,
        'has_unread': unread_count > 0
    }