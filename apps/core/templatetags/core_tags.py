from django import template

register = template.Library()


@register.filter
def french_number(value):
    try:
        return f"{int(value):,}".replace(",", " ")
    except (TypeError, ValueError):
        return value


@register.simple_tag
def icon(name, size=18, css=""):
    """Icône Lucide en SVG inline : {% icon "arrow-right" %} ou {% icon "lock" 16 "icon-muted" %}."""
    from django.utils.html import format_html, mark_safe

    from apps.core.icons import ICONS

    paths = ICONS.get(name)
    if paths is None:
        return ""
    return format_html(
        '<svg class="icon icon-{} {}" width="{}" height="{}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{}</svg>',
        name, css, size, size, mark_safe(paths),
    )
