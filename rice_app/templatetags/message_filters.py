# In your app/templatetags/message_filters.py
from django import template

register = template.Library()

@register.filter
def unread_messages_count(receiver, sender):
    """Get count of unread messages from sender to receiver"""
    return receiver.received_messages.filter(sender=sender, is_read=False).count()

@register.filter
def has_unread_messages(receiver, sender):
    """Check if receiver has unread messages from sender"""
    return receiver.received_messages.filter(sender=sender, is_read=False).exists()