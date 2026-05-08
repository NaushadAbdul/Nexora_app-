document.addEventListener('DOMContentLoaded', () => {
    // Handle Like Button
    const likeBtns = document.querySelectorAll('.like-btn');
    likeBtns.forEach(btn => {
        btn.addEventListener('click', async (e) => {
            const postId = btn.dataset.post;
            const csrfToken = getCookie('csrftoken');
            
            try {
                const response = await fetch(`/api/like/${postId}/`, {
                    method: 'POST',
                    headers: {
                        'X-CSRFToken': csrfToken,
                        'Content-Type': 'application/json'
                    }
                });
                
                const data = await response.json();
                if (response.ok) {
                    const countSpan = btn.querySelector('.like-count');
                    countSpan.textContent = data.like_count;
                    if (data.liked) {
                        btn.classList.add('liked');
                    } else {
                        btn.classList.remove('liked');
                    }
                }
            } catch (error) {
                console.error('Error toggling like:', error);
            }
        });
    });

    // Handle Follow Buttons
    const followBtns = document.querySelectorAll('.follow-btn');
    followBtns.forEach(btn => {
        btn.addEventListener('click', async () => {
            const userId = btn.dataset.user;
            const csrfToken = getCookie('csrftoken');
            
            try {
                const response = await fetch(`/api/follow/${userId}/`, {
                    method: 'POST',
                    headers: {
                        'X-CSRFToken': csrfToken,
                        'Content-Type': 'application/json'
                    }
                });
                
                const data = await response.json();
                if (response.ok) {
                    // Update followers count if we are on a profile page
                    const followersSpan = document.getElementById('followers-count');
                    if (followersSpan && btn.closest('.profile-header')) {
                        followersSpan.textContent = data.followers_count;
                    }
                    
                    // Update all buttons for this user on the page (if there are multiple)
                    const sameUserBtns = document.querySelectorAll(`.follow-btn[data-user="${userId}"]`);
                    sameUserBtns.forEach(uBtn => {
                        if (data.is_following) {
                            uBtn.textContent = 'Unfollow';
                            uBtn.classList.remove('btn-secondary');
                        } else {
                            uBtn.textContent = 'Follow';
                            uBtn.classList.add('btn-secondary');
                        }
                    });
                }
            } catch (error) {
                console.error('Error toggling follow:', error);
            }
        });
    });

    // Handle Comment Submission
    const commentForm = document.getElementById('comment-form');
    if (commentForm) {
        commentForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const postId = commentForm.dataset.post;
            const content = document.getElementById('comment-content').value;
            const csrfToken = getCookie('csrftoken');
            
            const formData = new FormData();
            formData.append('content', content);
            
            try {
                const response = await fetch(`/api/comment/${postId}/`, {
                    method: 'POST',
                    headers: {
                        'X-CSRFToken': csrfToken
                    },
                    body: formData
                });
                
                const data = await response.json();
                if (response.ok && data.success) {
                    const commentsList = document.querySelector('.comments-list');
                    const newComment = document.createElement('div');
                    newComment.className = 'comment';
                    newComment.innerHTML = `
                        <div class="comment-author">${data.author}</div>
                        <div class="comment-text">${data.content}</div>
                        <div class="post-date">${data.created_at}</div>
                    `;
                    commentsList.appendChild(newComment);
                    document.getElementById('comment-content').value = '';
                }
            } catch (error) {
                console.error('Error adding comment:', error);
            }
        });
    }
});

// Helper function to get CSRF token
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}
