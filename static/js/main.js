/* =========================================================
   LokNet - main.js
   Handles all AJAX interactivity so the page never has to
   fully reload: liking posts, following users, replying to
   comments, and small UI toggles.
   ========================================================= */

document.addEventListener('DOMContentLoaded', () => {
    initLikeButtons();
    initFollowButtons();
    initReplyToggles();
});

/**
 * Helper: POST JSON/form data to a URL with the CSRF token Django needs.
 * Every AJAX endpoint in this app (like, follow) is a POST-only view,
 * so this wrapper keeps the fetch() calls short and consistent.
 */
function postRequest(url) {
    return fetch(url, {
        method: 'POST',
        headers: {
            'X-CSRFToken': window.CSRF_TOKEN,
            'X-Requested-With': 'XMLHttpRequest',
        },
    }).then((res) => {
        if (!res.ok) throw new Error(`Request failed: ${res.status}`);
        return res.json();
    });
}

/* ---------------------------------------------------------
   LIKE / UNLIKE (AJAX, no page reload)
   --------------------------------------------------------- */
function initLikeButtons() {
    document.querySelectorAll('.like-btn').forEach((btn) => {
        btn.addEventListener('click', () => {
            if (btn.disabled) return; // logged-out users can't like

            const postId = btn.dataset.postId;
            postRequest(`/post/${postId}/like/`)
                .then((data) => {
                    const heart = btn.querySelector('.heart');
                    const countEl = btn.querySelector('.like-count');

                    btn.classList.toggle('liked', data.liked);
                    heart.textContent = data.liked ? '❤️' : '🤍';
                    countEl.textContent = data.like_count;

                    // tiny pulse animation for feedback
                    heart.classList.remove('pulse');
                    void heart.offsetWidth; // restart animation
                    heart.classList.add('pulse');
                })
                .catch((err) => console.error('Like request failed:', err));
        });
    });
}

/* ---------------------------------------------------------
   FOLLOW / UNFOLLOW (AJAX, no page reload)
   --------------------------------------------------------- */
function initFollowButtons() {
    document.querySelectorAll('.follow-btn').forEach((btn) => {
        btn.addEventListener('click', () => {
            const username = btn.dataset.username;
            postRequest(`/accounts/${username}/follow/`)
                .then((data) => {
                    if (data.error) {
                        alert(data.error);
                        return;
                    }
                    btn.dataset.following = data.following;
                    btn.textContent = data.following ? 'Following' : 'Follow';
                    btn.classList.toggle('btn-primary', !data.following);
                    btn.classList.toggle('btn-outline', data.following);
                    btn.classList.toggle('following', data.following);

                    const counter = document.querySelector('.follower-count');
                    if (counter) counter.textContent = data.follower_count;
                })
                .catch((err) => console.error('Follow request failed:', err));
        });
    });
}

/* ---------------------------------------------------------
   COMMENT REPLY TOGGLES (pure UI, no request needed)
   --------------------------------------------------------- */
function initReplyToggles() {
    document.querySelectorAll('.reply-toggle').forEach((toggleBtn) => {
        toggleBtn.addEventListener('click', () => {
            const id = toggleBtn.dataset.commentId;
            const form = document.querySelector(`.reply-form[data-comment-id="${id}"]`);
            if (form) form.classList.toggle('hidden');
        });
    });
}
