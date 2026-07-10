# LokNet — Mini Social Media Platform

A full-stack Django social media app built for an internship submission.
Includes authentication, profiles, follow system, posts, nested comments,
likes, and AJAX interactivity — all with a responsive, animated UI.

## Tech Stack
- **Backend:** Django 5 (Python)
- **Database:** SQLite (zero config, file-based — swap to Postgres/MySQL in `settings.py` if needed)
- **Frontend:** Django Templates + vanilla CSS/JS (no build step required)
- **AJAX:** native `fetch()` for like/unlike and follow/unfollow

## Folder Structure
```
lokneit/
├── manage.py
├── requirements.txt
├── lokneit/                 # Project config
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py / asgi.py
├── accounts/                 # Auth, profiles, follow system
│   ├── models.py             # Profile, Follow
│   ├── views.py               # register/login/logout, profile, follow AJAX
│   ├── forms.py
│   ├── urls.py
│   ├── signals.py            # auto-create Profile on user signup
│   └── admin.py
├── posts/                    # Posts, comments, likes
│   ├── models.py             # Category, Post, Comment (nested), Like
│   ├── views.py               # feed, CRUD, comments, like AJAX
│   ├── forms.py
│   ├── urls.py
│   ├── admin.py
│   ├── templatetags/post_extras.py
│   └── management/commands/seed_data.py   # sample data generator
├── templates/
│   ├── base.html              # shared layout + animated background
│   ├── navbar.html            # nav with categories, auth links
│   ├── accounts/ (login, register, profile, edit_profile, user_list)
│   └── posts/ (post_list, post_detail, post_form, _post_card, _comment)
├── static/
│   ├── css/style.css          # responsive + animations
│   └── js/main.js             # AJAX like/follow/reply interactivity
└── media/                     # uploaded avatars & post images
```

## Features Implemented
- ✅ Register / Login / Logout (Django session auth)
- ✅ Profiles: bio, avatar upload, follower/following counts
- ✅ Follow / Unfollow via AJAX (no page reload)
- ✅ Posts: full CRUD (create, read, update, delete) with category + image
- ✅ Nested comments (comment replies, unlimited depth via self-FK)
- ✅ Like / Unlike via AJAX (no page reload)
- ✅ Navbar with dynamic categories pulled from the DB
- ✅ Responsive layout (mobile nav collapses, grid reflows)
- ✅ Animated gradient background + card fade-in + like-heart pulse animation
- ✅ Seed command generating 20 users, 26 posts, comments, likes, follows

## Setup Instructions

1. **Clone / unzip the project, then create a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate      # Windows: venv\Scripts\activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run migrations** (creates `db.sqlite3` and all tables):
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

4. **Seed sample data** (20+ users, 25+ posts, comments, likes, follows):
   ```bash
   python manage.py seed_data
   ```
   > All seeded users share the password: `password123` (e.g. username `aarav`).

5. **(Optional) Create a superuser** to access the Django admin:
   ```bash
   python manage.py createsuperuser
   ```

6. **Run the development server:**
   ```bash
   python manage.py runserver
   ```

7. Open your browser at **http://127.0.0.1:8000/**
   - Feed: `/`
   - Login: `/accounts/login/`
   - Register: `/accounts/register/`
   - Profile: `/accounts/<username>/`
   - Admin: `/admin/`

## Notes for the Reviewer
- Passwords are hashed by Django's default PBKDF2 hasher — nothing is stored in plain text.
- All state-changing AJAX endpoints (`/post/<id>/like/`, `/accounts/<username>/follow/`) are POST-only and CSRF-protected.
- `SECRET_KEY` and `DEBUG=True` in `settings.py` are for local development only — rotate the key and set `DEBUG=False` with a real `ALLOWED_HOSTS` list before deploying anywhere public.
- Media uploads (avatars/post images) are served from `/media/` in development via Django itself; use a proper storage backend (S3, etc.) in production.
