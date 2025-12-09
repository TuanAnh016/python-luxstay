from django import template
import locale

register = template.Library()

@register.filter
def format_price(value):
    """Format number with dot as thousand separator (Vietnamese style)
    Example: 1500000 -> 1.500.000
    """
    try:
        # Convert to integer first to remove decimals
        num = int(float(value))
        # Format with dots as thousand separators
        formatted = f"{num:,}".replace(",", ".")
        return formatted
    except (ValueError, TypeError):
        return value
