from django.conf import settings
from django.db import models
from django.urls import reverse


class Profile(models.Model):
    """
    Extends Django's built-in User model (composition, not inheritance)
    with the extra fields a social platform needs: bio + avatar.

    A Profile is auto-created for every new User via a post_save signal
    (see accounts/signals.py) so views never have to worry about a
    missing profile.
    """
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='profile',
    )
    bio = models.CharField(max_length=250, blank=True, default='')
    avatar = models.ImageField(
        upload_to='avatars/', blank=True, null=True,
        help_text='Profile picture'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username}'s profile"

    def get_absolute_url(self):
        return reverse('accounts:profile', kwargs={'username': self.user.username})

    @property
    def avatar_url(self):
        """Return uploaded avatar or a generated placeholder (no image = no crash)."""
        if self.avatar and hasattr(self.avatar, 'url'):
            return self.avatar.url
        return f'https://ui-avatars.com/api/?name={self.user.username}&background=6c5ce7&color=fff&size=200'

    def follower_count(self):
        return self.user.followers.count()

    def following_count(self):
        return self.user.following.count()


class Follow(models.Model):
    """
    Through-model implementing a self-referential many-to-many
    "follow" relationship between users.

    follower -> the user who clicks "Follow"
    following -> the user being followed

    unique_together prevents a user from following the same person twice.
    """
    follower = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name='following',   # user.following -> people I follow
        on_delete=models.CASCADE,
    )
    following = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name='followers',  # user.followers -> people who follow me
        on_delete=models.CASCADE,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('follower', 'following')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.follower} follows {self.following}'
