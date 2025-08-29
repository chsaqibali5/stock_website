# templatetags/custom_filters.py
from django import template
import json

register = template.Library()



@register.filter
def divide(value, arg):
    try:
        return float(value) / float(arg)
    except (ValueError, ZeroDivisionError):
        return None

@register.filter
def multiply(value, arg):
    return float(value) * float(arg)

@register.filter
def to_json(value):
    return json.dumps(value)


@register.filter
def subtract(value, arg):
    return float(value) - float(arg)

@register.filter
def remove_usd(value):
    return value.replace('-USD', '')

@register.filter
def intword(value):
    try:
        value = int(value)
    except (TypeError, ValueError):
        return value
        
    if value < 1000:
        return str(value)
    elif value < 1000000:
        return f"{value/1000:.1f}k"
    elif value < 1000000000:
        return f"{value/1000000:.1f}M"
    elif value < 1000000000000:
        return f"{value/1000000000:.1f}B"
    else:
        return f"{value/1000000000000:.1f}T"
    
@register.filter
def intcomma(value):
    """Custom intcomma filter if humanize isn't available"""
    try:
        return "{:,}".format(int(value))
    except (ValueError, TypeError):
        return value
    
@register.filter
def get_item(dictionary, key):
    return dictionary.get(key, None)