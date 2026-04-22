const socket = io();

// Heart Bubbles
function createHeartBubble() {
    const heart = document.createElement('div');
    heart.className = 'heart-bubble';
    const size = 20 + Math.random() * 40;
    heart.style.fontSize = size + 'px';
    heart.style.left = Math.random() * window.innerWidth + 'px';
    heart.style.animationDuration = 3 + Math.random() * 4 + 's';
    document.body.appendChild(heart);
    setTimeout(() => heart.remove(), 7000);
}

// Ants on hover
function createAnt(targetElement) {
    const ant = document.createElement('div');
    ant.className = 'ant';
    const creatures = ['🐜', '🐞', '🦋', '🐝', '🐌'];
    ant.textContent = creatures[Math.floor(Math.random() * creatures.length)];
    const rect = targetElement.getBoundingClientRect();
    ant.style.left = rect.left + Math.random() * rect.width + 'px';
    ant.style.top = rect.top + Math.random() * rect.height + 'px';
    ant.style.animationDuration = 4 + Math.random() * 5 + 's';
    document.body.appendChild(ant);
    setTimeout(() => ant.remove(), 8000);
}

// Funny Candle
let candleElement = null;
function showFunnyCandle() {
    if (candleElement) return;
    candleElement = document.createElement('div');
    candleElement.className = 'funny-candle';
    candleElement.onclick = () => {
        alert('🕯️ "You lit my fire!" - The Magic Candle');
        createHeartBubble();
        createHeartBubble();
    };
    document.body.appendChild(candleElement);
    setTimeout(() => {
        if (candleElement) candleElement.remove();
        candleElement = null;
    }, 15000);
}

// Newton's Cradle Loader
let cradleLoader = null;
function showCradleLoader() {
    if (cradleLoader) return;
    cradleLoader = document.createElement('div');
    cradleLoader.className = 'cradle-loader';
    for (let i = 0; i < 5; i++) {
        const ball = document.createElement('div');
        ball.className = 'ball';
        cradleLoader.appendChild(ball);
    }
    document.body.appendChild(cradleLoader);
}

function hideCradleLoader() {
    if (cradleLoader) {
        cradleLoader.remove();
        cradleLoader = null;
    }
}

// Lanterns
function createLantern() {
    const lantern = document.createElement('div');
    lantern.className = 'lantern';
    lantern.style.left = Math.random() * window.innerWidth + 'px';
    lantern.style.animationDuration = 3 + Math.random() * 2 + 's';
    document.body.appendChild(lantern);
    setTimeout(() => lantern.remove(), 5000);
}

// Share post with heart bubbles
document.getElementById('shareBtn').onclick = async () => {
    const title = document.getElementById('postTitle').value;
    const content = document.getElementById('postContent').value;
    const type = document.getElementById('postType').value;
    const imageUrl = document.getElementById('imageUrl').value;
    
    if (!title || !content) {
        alert('✨ Please add a title and description for your dream! ✨');
        return;
    }
    
    // Heart bubbles celebration
    for (let i = 0; i < 15; i++) {
        setTimeout(() => createHeartBubble(), i * 80);
    }
    
    await fetch('/api/posts', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ title, content, type, imageUrl })
    });
    
    document.getElementById('postTitle').value = '';
    document.getElementById('postContent').value = '';
    document.getElementById('imageUrl').value = '';
    loadPosts();
};

// LLM Chat
document.getElementById('askBtn').onclick = async () => {
    const q = document.getElementById('userQuestion').value;
    if (!q) return;
    
    const chatLog = document.getElementById('chatLog');
    chatLog.innerHTML += `<div class="user-msg">🧚 ${escapeHtml(q)}</div>`;
    document.getElementById('userQuestion').value = '';
    chatLog.scrollTop = chatLog.scrollHeight;
    
    showCradleLoader();
    
    try {
        const res = await fetch('/api/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message: q })
        });
        const data = await res.json();
        hideCradleLoader();
        chatLog.innerHTML += `<div class="bot-msg">🌸 ${escapeHtml(data.reply)}</div>`;
        chatLog.scrollTop = chatLog.scrollHeight;
        
        // Celebrate good questions
        if (data.reply.length > 30) {
            for (let i = 0; i < 3; i++) {
                setTimeout(() => createHeartBubble(), i * 200);
            }
        }
    } catch (error) {
        hideCradleLoader();
        chatLog.innerHTML += `<div class="bot-msg">😢 A fairy glitch occurred! Please try again. 😢</div>`;
        chatLog.scrollTop = chatLog.scrollHeight;
    }
};

// Escape HTML
function escapeHtml(str) {
    return str.replace(/[&<>]/g, function(m) {
        if (m === '&') return '&amp;';
        if (m === '<') return '&lt;';
        if (m === '>') return '&gt;';
        return m;
    });
}

// Load posts from server
async function loadPosts() {
    const res = await fetch('/api/posts');
    const posts = await res.json();
    const grid = document.getElementById('postsGrid');
    grid.innerHTML = '';
    posts.forEach(post => {
        const card = document.createElement('div');
        card.className = 'card card-3d';
        card.innerHTML = `
            <div class="card-front">
                <div class="type">${post.type === 'drawing' ? '🎨 Magical Drawing' : '🍪 Enchanted Recipe'}</div>
                <h3>${escapeHtml(post.title)}</h3>
                ${post.imageUrl ? `<img src="${escapeHtml(post.imageUrl)}" alt="dream art" onerror="this.style.display='none'">` : ''}
                <p>${escapeHtml(post.content.substring(0, 100))}${post.content.length > 100 ? '...' : ''}</p>
                <small>✨ ${new Date(post.created_at).toLocaleDateString()}</small>
            </div>
            <div class="card-back">
                <h3>✨ Full Dream ✨</h3>
                <p>${escapeHtml(post.content)}</p>
                <small>🌟 Shared with love</small>
                <button class="magic-btn" onclick="event.stopPropagation(); createHeartBubble();">❤️ Send Love</button>
            </div>
        `;
        
        card.addEventListener('mouseenter', () => {
            for (let i = 0; i < 2; i++) {
                setTimeout(() => createAnt(card), i * 200);
            }
        });
        
        card.addEventListener('click', () => {
            card.classList.toggle('flipped');
            setTimeout(() => card.classList.toggle('flipped'), 4000);
        });
        
        grid.appendChild(card);
    });
}

// Socket handlers
socket.on('animate', (data) => {
    // Create a heart bubble when hand wave is detected from others
    if (Math.random() < 0.3) {
        createHeartBubble();
    }
});

// Make functions global for hand.js
window.createLantern = createLantern;
window.showFunnyCandle = showFunnyCandle;
window.createHeartBubble = createHeartBubble;

// Initial load
loadPosts();