from django import template

register = template.Library()


@register.filter
def liked_by(post, user):
    """
    Usage in template: {{ post|liked_by:user }}
    Django template filters can only take ONE argument, which is why this
    is a filter (post|liked_by:user) rather than a method call with an
    argument (which templates don't support directly).
    """
    return post.is_liked_by(user)
