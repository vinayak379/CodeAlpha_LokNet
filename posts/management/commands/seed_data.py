"""
Management command: populates the database with sample data so the app
looks alive immediately after setup.

Run with:  python manage.py seed_data

Creates:
- 20 demo users (password: password123 for all of them)
- 6 categories
- 25+ posts spread across users/categories
- Random comments (including nested replies)
- Random likes
- Random follow relationships
"""
import random

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils.text import slugify

from accounts.models import Follow
from posts.models import Category, Post, Comment, Like

FIRST_NAMES = [
    'Aarav', 'Vivaan', 'Aditya', 'Ishaan', 'Kabir', 'Ananya', 'Diya', 'Meera',
    'Rohan', 'Sanya', 'Kavya', 'Arjun', 'Neha', 'Rahul', 'Priya', 'Karan',
    'Riya', 'Aman', 'Tara', 'Yash',
]

CATEGORY_NAMES = ['Technology', 'Travel', 'Food', 'Fitness', 'Music', 'Gaming']

SAMPLE_POSTS = [
    "Just shipped a new feature at work, feeling great about it! 🚀",
    "Exploring the mountains this weekend, any hiking tips?",
    "Homemade pasta night! Nothing beats fresh ingredients.",
    "Finished a 5k run this morning, personal best time!",
    "Been listening to this new indie album on repeat all week.",
    "Finally beat that boss fight after 15 tries 😅",
    "Learning Django has been so much fun, loving the ORM.",
    "Sunset at the beach today was unreal, no filter needed.",
    "Trying out a new recipe for weekend brunch with friends.",
    "Gym session done, leg day is always the toughest.",
    "Working on a side project called LokNet, a mini social app!",
    "Coffee + code = perfect Monday morning combo.",
    "Anyone else binge-watching sci-fi shows this month?",
    "Road trip playlist is finally ready, hitting the highway tomorrow.",
    "Refactored my whole codebase today, feels so much cleaner now.",
    "Tried street food from a new vendor downtown, absolutely delicious.",
    "Weekend hike turned into an accidental 12 mile trek!",
    "New keyboard arrived and my typing speed has improved a lot.",
    "Debugging a tricky race condition took all day but worth it.",
    "Painted my room this weekend, feeling very productive.",
    "Just adopted a puppy, meet the newest member of the family!",
    "Started reading a new book on distributed systems.",
    "Cooked biryani for the first time, turned out amazing.",
    "Long overdue catch-up call with old college friends today.",
    "Deployed my first Django app to production, huge milestone!",
    "Rainy days are perfect for board games and hot chocolate.",
    "Finally organized my desk setup, productivity boost incoming.",
]

COMMENTS = [
    "This is awesome!", "Congrats!", "Totally agree with this.",
    "Love this energy 🔥", "Can you share more details?",
    "Same here, happened to me too!", "Nice one!", "Inspiring, thanks for sharing.",
    "Haha this made my day", "Well deserved!",
]

REPLIES = [
    "Thanks a lot!", "Appreciate it!", "Haha yes exactly!", "Totally!",
    "Glad you liked it.",
]


class Command(BaseCommand):
    help = 'Seeds the database with demo users, posts, comments, likes, and follows.'

    def handle(self, *args, **options):
        random.seed(42)

        self.stdout.write('Seeding categories...')
        categories = []
        for name in CATEGORY_NAMES:
            cat, _ = Category.objects.get_or_create(name=name, slug=slugify(name))
            categories.append(cat)

        self.stdout.write('Seeding users...')
        users = []
        for name in FIRST_NAMES:
            username = name.lower()
            user, created = User.objects.get_or_create(
                username=username,
                defaults={'email': f'{username}@lokneit.test'}
            )
            if created:
                user.set_password('password123')
                user.save()
            users.append(user)

        # Give every seeded user a short bio so profile pages don't look empty.
        for user in users:
            profile = user.profile
            if not profile.bio:
                profile.bio = f"Hey, I'm {user.username}! Sharing my journey on LokNet."
                profile.save()

        self.stdout.write('Seeding posts...')
        posts = []
        for text in SAMPLE_POSTS:
            author = random.choice(users)
            category = random.choice(categories)
            post = Post.objects.create(author=author, category=category, content=text)
            posts.append(post)

        self.stdout.write('Seeding comments (with nested replies)...')
        for post in posts:
            for _ in range(random.randint(1, 4)):
                commenter = random.choice(users)
                comment = Comment.objects.create(
                    post=post, author=commenter, content=random.choice(COMMENTS)
                )
                # 50% chance someone replies to this comment (nested thread)
                if random.random() < 0.5:
                    replier = random.choice(users)
                    Comment.objects.create(
                        post=post, author=replier, parent=comment,
                        content=random.choice(REPLIES)
                    )

        self.stdout.write('Seeding likes...')
        for post in posts:
            likers = random.sample(users, k=random.randint(2, 12))
            for user in likers:
                Like.objects.get_or_create(post=post, user=user)

        self.stdout.write('Seeding follow relationships...')
        for user in users:
            possible = [u for u in users if u != user]
            to_follow = random.sample(possible, k=random.randint(2, 6))
            for target in to_follow:
                Follow.objects.get_or_create(follower=user, following=target)

        self.stdout.write(self.style.SUCCESS(
            f'Done! Created/updated {len(users)} users, {len(posts)} posts, '
            f'{Comment.objects.count()} comments, {Like.objects.count()} likes, '
            f'{Follow.objects.count()} follows.'
        ))
        self.stdout.write(self.style.WARNING(
            'All seeded users have password: password123'
        ))
