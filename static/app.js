const socket = io();

// ============ POST FORM HANDLING ============

document.addEventListener('DOMContentLoaded', function() {
  initializePostForm();
  loadPosts();
  setupFilterChips();
  setupFAB();
  updateActiveNavLink();
});

function initializePostForm() {
  const submitBtn = document.getElementById('submitPost');
  const imageInput = document.getElementById('imageUpload');
  const imageNameSpan = document.getElementById('uploadedImageName');

  if (!submitBtn) return;

  // Show filename when image is selected
  if (imageInput) {
    imageInput.addEventListener('change', function(e) {
      if (e.target.files.length > 0) {
        imageNameSpan.textContent = `✅ ${e.target.files[0].name}`;
      } else {
        imageNameSpan.textContent = '';
      }
    });
  }

  // Handle form submission
  submitBtn.addEventListener('click', async function(e) {
    e.preventDefault();
    await submitPost();
  });

  // Also allow Enter key in form
  const form = document.querySelector('.post-form');
  if (form) {
    form.addEventListener('keypress', async function(e) {
      if (e.key === 'Enter' && e.ctrlKey) {
        await submitPost();
      }
    });
  }
}

async function submitPost() {
  const title = document.getElementById('postTitle')?.value.trim();
  const type = document.getElementById('postType')?.value;
  const content = document.getElementById('postContent')?.value.trim();
  const author = document.getElementById('postAuthor')?.value.trim() || 'Anonymous Dreamer';
  const imageInput = document.getElementById('imageUpload');

  // Validation
  if (!title) {
    showToast('❌ Please enter a title!', 'error');
    return;
  }

  if (!content) {
    showToast('❌ Please write a description!', 'error');
    return;
  }

  const submitBtn = document.getElementById('submitPost');
  const originalText = submitBtn.innerHTML;
  submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Uploading...';
  submitBtn.disabled = true;

  try {
    let imageData = null;

    // Convert image to base64 if provided
    if (imageInput && imageInput.files.length > 0) {
      imageData = await fileToBase64(imageInput.files[0]);
    }

    // Create post object
    const newPost = {
      title,
      type,
      content,
      author,
      image: imageData,
      likes: 0,
      comments: [],
      timestamp: new Date().toISOString()
    };

    // Send to server
    const response = await fetch('/api/posts', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(newPost)
    });

    if (!response.ok) {
      throw new Error(`Server error: ${response.status}`);
    }

    const savedPost = await response.json();

    // Reset form
    document.querySelector('.post-form').reset();
    document.getElementById('uploadedImageName').textContent = '';

    // Show success message
    showToast('✨ Your creation has been shared! 🎉', 'success');

    // Reload posts
    loadPosts();

    // Scroll to posts
    setTimeout(() => {
      document.querySelector('.posts-section').scrollIntoView({ behavior: 'smooth' });
    }, 500);

  } catch (error) {
    console.error('Error submitting post:', error);
    showToast(`❌ Error: ${error.message}`, 'error');
  } finally {
    submitBtn.innerHTML = originalText;
    submitBtn.disabled = false;
  }
}

function fileToBase64(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(reader.result);
    reader.onerror = reject;
    reader.readAsDataURL(file);
  });
}

// ============ LOAD & DISPLAY POSTS ============

let allPosts = [];
let currentFilter = 'all';

async function loadPosts() {
  try {
    const response = await fetch('/api/posts');
    if (!response.ok) throw new Error('Failed to load posts');
    
    allPosts = await response.json();
    renderPosts();
  } catch (error) {
    console.error('Error loading posts:', error);
    showToast('⚠️ Could not load posts', 'warning');
  }
}

function renderPosts() {
  const grid = document.getElementById('masonryGrid');
  if (!grid) return;

  // Filter posts
  let filteredPosts = allPosts;
  if (currentFilter !== 'all') {
    filteredPosts = allPosts.filter(post => post.type === currentFilter);
  }

  // Clear grid
  grid.innerHTML = '';

  if (filteredPosts.length === 0) {
    grid.innerHTML = `
      <div style="grid-column: 1/-1; text-align: center; padding: 40px 20px;">
        <p style="font-size: 1.2rem; color: #888;">✨ No posts yet in this category!</p>
        <p style="color: #aaa; margin-top: 10px;">Be the first to share your magic 🌙</p>
      </div>
    `;
    return;
  }

  // Render each post
  filteredPosts.forEach((post, index) => {
    const postCard = createPostCard(post, index);
    grid.appendChild(postCard);
  });
}

function createPostCard(post, index) {
  const card = document.createElement('div');
  card.className = 'post-card';
  card.style.animationDelay = `${index * 0.1}s`;

  const typeEmoji = {
    drawing: '🎨',
    recipe: '🍰',
    dream: '🌙',
    magic: '🪄'
  }[post.type] || '✨';

  const timeAgo = getTimeAgo(post.timestamp);

  card.innerHTML = `
    <div class="post-image-wrapper">
      ${post.image ? `<img src="${post.image}" alt="${post.title}" class="post-image">` : `<div class="post-placeholder"><span>${typeEmoji}</span></div>`}
    </div>
    <div class="post-content">
      <div class="post-header">
        <h3 class="post-title">${escapeHtml(post.title)}</h3>
        <span class="post-type">${typeEmoji} ${post.type}</span>
      </div>
      <p class="post-text">${escapeHtml(post.content)}</p>
      <div class="post-footer">
        <div class="post-meta">
          <span class="post-author">👤 ${escapeHtml(post.author)}</span>
          <span class="post-time">⏰ ${timeAgo}</span>
        </div>
        <div class="post-actions">
          <button class="action-btn like-btn" onclick="toggleLike(${allPosts.indexOf(post)})">
            <i class="fas fa-heart"></i> <span class="like-count">${post.likes || 0}</span>
          </button>
          <button class="action-btn comment-btn" onclick="toggleComments(${allPosts.indexOf(post)})">
            <i class="fas fa-comment"></i> <span class="comment-count">${post.comments?.length || 0}</span>
          </button>
          <button class="action-btn share-btn" onclick="sharePost(${allPosts.indexOf(post)})">
            <i class="fas fa-share"></i>
          </button>
        </div>
      </div>
      <div class="post-comments-section" id="comments-${allPosts.indexOf(post)}" style="display: none;">
        <div class="comments-list"></div>
        <div class="comment-input-area">
          <input type="text" placeholder="Add a comment..." class="comment-input" />
          <button class="btn-comment-submit">Send</button>
        </div>
      </div>
    </div>
  `;

  return card;
}

function toggleLike(postIndex) {
  if (!allPosts[postIndex]) return;
  
  allPosts[postIndex].likes = (allPosts[postIndex].likes || 0) + 1;
  savePosts();
  renderPosts();
  showToast('💕 You loved this post!', 'success');
}

function toggleComments(postIndex) {
  const commentsSection = document.getElementById(`comments-${postIndex}`);
  if (commentsSection) {
    commentsSection.style.display = commentsSection.style.display === 'none' ? 'flex' : 'none';
  }
}

function sharePost(postIndex) {
  const post = allPosts[postIndex];
  const text = `Check out "${post.title}" by ${post.author} on CSImagine! 🌸✨`;
  
  if (navigator.share) {
    navigator.share({
      title: post.title,
      text: text,
      url: window.location.href
    }).catch(err => console.log('Share cancelled'));
  } else {
    // Fallback: copy to clipboard
    navigator.clipboard.writeText(text);
    showToast('📋 Post link copied to clipboard!', 'success');
  }
}

async function savePosts() {
  try {
    // Note: This requires backend support to save individual updates
    // For now, posts are saved via submitPost
    console.log('Posts updated:', allPosts);
  } catch (error) {
    console.error('Error saving posts:', error);
  }
}

// ============ FILTER CHIPS ============

function setupFilterChips() {
  const chips = document.querySelectorAll('.filter-chip');
  chips.forEach(chip => {
    chip.addEventListener('click', function() {
      // Remove active from all chips
      chips.forEach(c => c.classList.remove('active'));
      // Add active to clicked chip
      this.classList.add('active');
      // Update filter
      currentFilter = this.dataset.filter;
      renderPosts();
    });
  });
}

// ============ FLOATING ACTION BUTTON ============

function setupFAB() {
  const fab = document.getElementById('createFab');
  if (!fab) return;

  fab.addEventListener('click', function() {
    const createSection = document.getElementById('createSection');
    if (createSection) {
      createSection.scrollIntoView({ behavior: 'smooth' });
      document.getElementById('postTitle')?.focus();
    }
  });

  // Hide FAB when scrolling up, show when scrolling down
  let lastScrollTop = 0;
  window.addEventListener('scroll', function() {
    let scrollTop = window.pageYOffset || document.documentElement.scrollTop;
    if (scrollTop > lastScrollTop) {
      fab.style.opacity = '0.7';
    } else {
      fab.style.opacity = '1';
    }
    lastScrollTop = scrollTop <= 0 ? 0 : scrollTop;
  });
}

// ============ TOAST NOTIFICATIONS ============

function showToast(message, type = 'info') {
  const container = document.getElementById('toastContainer');
  if (!container) return;

  const toast = document.createElement('div');
  toast.className = `toast toast-${type}`;
  toast.innerHTML = `
    <span>${message}</span>
    <button class="toast-close" onclick="this.parentElement.remove()">×</button>
  `;

  container.appendChild(toast);

  // Auto remove after 4 seconds
  setTimeout(() => {
    toast.style.animation = 'slideOutToast 0.3s ease-out';
    setTimeout(() => toast.remove(), 300);
  }, 4000);
}

// ============ SOCKET.IO REAL-TIME ============

socket.on('new_post', function(post) {
  allPosts.unshift(post);
  renderPosts();
  showToast('✨ New post from a dreamer!', 'success');
});

// ============ UTILITY FUNCTIONS ============

function escapeHtml(text) {
  const map = {
    '&': '&amp;',
    '<': '&lt;',
    '>': '&gt;',
    '"': '&quot;',
    "'": '&#039;'
  };
  return text.replace(/[&<>"']/g, m => map[m]);
}

function getTimeAgo(timestamp) {
  const now = new Date();
  const postTime = new Date(timestamp);
  const seconds = Math.floor((now - postTime) / 1000);

  if (seconds < 60) return 'just now';
  const minutes = Math.floor(seconds / 60);
  if (minutes < 60) return `${minutes}m ago`;
  const hours = Math.floor(minutes / 60);
  if (hours < 24) return `${hours}h ago`;
  const days = Math.floor(hours / 24);
  return `${days}d ago`;
}

function updateActiveNavLink() {
  const navLinks = document.querySelectorAll('.nav-link');
  const currentPath = window.location.pathname;

  navLinks.forEach(link => {
    const href = link.getAttribute('href');
    if (href === currentPath) {
      link.classList.add('active');
    } else {
      link.classList.remove('active');
    }
  });
}