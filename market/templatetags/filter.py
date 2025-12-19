from django import template

register = template.Library()


@register.filter
def pp(value):
    try:
        value = int(value)
        return f"{value:,}".replace(",", " ")
    except:
        return value


@register.filter
def get_item(dictionary, key):
    return dictionary.get(key)
