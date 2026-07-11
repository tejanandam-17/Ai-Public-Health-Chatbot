/**
 * AI Public Health Chatbot - Frontend JavaScript
 */

// ==================== Configuration ====================
const CONFIG = {
    API_URL: window.location.hostname === 'localhost' 
        ? 'http://localhost:8000' 
        : window.location.origin,
    MAX_RETRIES: 3,
    RETRY_DELAY: 1000,
    TYPING_DELAY: 500
};

// ==================== State ====================
const state = {
    sessionId: 'session_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9),
    isLoading: false,
    messageCount: 0,
    isConnected: false
};

// ==================== DOM Elements ====================
const elements = {
    messagesContainer: document.getElementById('messagesContainer'),
    messages: document.getElementById('messages'),
    welcomeMessage: document.getElementById('welcomeMessage'),
    typingIndicator: document.getElementById('typingIndicator'),
    chatInput: document.getElementById('chatInput'),
    sendButton: document.getElementById('sendButton'),
    statusDot: document.getElementById('statusDot'),
    statusText: document.getElementById('statusText'),
    quickActions: document.getElementById('quickActions')
};

// ==================== Utility Functions ====================
function scrollToBottom() {
    setTimeout(() => {
        elements.messagesContainer.scrollTop = elements.messagesContainer.scrollHeight;
    }, 50);
}

function autoResizeTextarea() {
    elements.chatInput.style.height = 'auto';
    elements.chatInput.style.height = Math.min(elements.chatInput.scrollHeight, 120) + 'px';
}

function formatTime(date) {
    return new Date(date).toLocaleTimeString('en-US', {
        hour: '2-digit',
        minute: '2-digit'
    });
}

function generateId() {
    return 'msg_' + Date.now() + '_' + Math.random().toString(36).substr(2, 6);
}

// ==================== Connection Status ====================
async function checkConnection() {
    try {
        const response = await fetch(`${CONFIG.API_URL}/api/health`);
        if (response.ok) {
            state.isConnected = true;
            elements.statusDot.className = 'status-dot online';
            elements.statusText.textContent = 'Online';
            return true;
        }
    } catch (error) {
        console.warn('Connection check failed:', error);
    }
    
    state.isConnected = false;
    elements.statusDot.className = 'status-dot offline';
    elements.statusText.textContent = 'Offline';
    return false;
}

// ==================== Message Functions ====================
function addMessage(text, sender, data = null) {
    const wrapper = document.createElement('div');
    wrapper.className = `message-wrapper ${sender}`;
    wrapper.id = generateId();
    
    const bubble = document.createElement('div');
    bubble.className = `message ${sender === 'user' ? 'user-message' : 'bot-message'}`;
    
    // Emergency badge
    if (data?.is_emergency) {
        const badge = document.createElement('div');
        badge.className = 'emergency-badge';
        badge.textContent = '🚨 EMERGENCY';
        bubble.appendChild(badge);
    }
    
    // Message content
    const content = document.createElement('div');
    content.className = 'message-content';
    content.innerHTML = text.replace(/\n/g, '<br>');
    bubble.appendChild(content);
    
    // Sources
    if (data?.sources && data.sources.length > 0) {
        const sourcesDiv = document.createElement('div');
        sourcesDiv.className = 'sources';
        sourcesDiv.innerHTML = '<strong>📚 Sources:</strong> ';
        data.sources.forEach(source => {
            const tag = document.createElement('span');
            tag.className = 'source-tag';
            tag.textContent = source.source || 'Unknown';
            sourcesDiv.appendChild(tag);
        });
        bubble.appendChild(sourcesDiv);
    }
    
    // Disclaimer (only for bot messages)
    if (sender === 'bot' && data?.disclaimer) {
        const disclaimerDiv = document.createElement('div');
        disclaimerDiv.className = 'disclaimer-message';
        disclaimerDiv.textContent = data.disclaimer;
        bubble.appendChild(disclaimerDiv);
    }
    
    // Timestamp
    const timestamp = document.createElement('div');
    timestamp.className = 'timestamp';
    timestamp.textContent = formatTime(new Date());
    bubble.appendChild(timestamp);
    
    wrapper.appendChild(bubble);
    elements.messages.appendChild(wrapper);
    state.messageCount++;
    
    scrollToBottom();
}

async function sendMessage(text) {
    if (state.isLoading || !text.trim()) return;
    
    // Check connection
    if (!state.isConnected) {
        const connected = await checkConnection();
        if (!connected) {
            addMessage(
                '❌ **Connection Error:** Cannot connect to the server. Please make sure the backend is running.',
                'bot',
                { isError: true }
            );
            return;
        }
    }
    
    // Hide welcome message
    elements.welcomeMessage.style.display = 'none';
    
    // Add user message
    addMessage(text, 'user');
    
    // Show typing indicator
    state.isLoading = true;
    elements.sendButton.disabled = true;
    elements.chatInput.disabled = true;
    elements.typingIndicator.style.display = 'flex';
    scrollToBottom();
    
    try {
        const response = await fetch(`${CONFIG.API_URL}/api/chat`, {
            method: 'POST',
            headers: { 
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ 
                text: text.trim(), 
                session_id: state.sessionId 
            })
        });
        
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        
        // Hide typing indicator
        elements.typingIndicator.style.display = 'none';
        
        // Add bot message
        addMessage(data.response, 'bot', data);
        
    } catch (error) {
        console.error('Error:', error);
        elements.typingIndicator.style.display = 'none';
        addMessage(
            '❌ **Error:** I encountered a problem. Please check:\n\n' +
            '1. The backend server is running on port 8000\n' +
            '2. You have a stable internet connection\n' +
            '3. Try again in a moment\n\n' +
            `**Error details:** ${error.message}`,
            'bot',
            { isError: true }
        );
    } finally {
        state.isLoading = false;
        elements.sendButton.disabled = false;
        elements.chatInput.disabled = false;
        elements.chatInput.focus();
        scrollToBottom();
    }
}

// ==================== Quick Actions ====================
elements.quickActions.addEventListener('click', (e) => {
    const btn = e.target.closest('.quick-btn');
    if (btn) {
        const query = btn.dataset.query;
        if (query) {
            sendMessage(query);
        }
    }
});

// ==================== Event Listeners ====================

// Send button
elements.sendButton.addEventListener('click', (e) => {
    e.preventDefault();
    const text = elements.chatInput.value.trim();
    if (text && !state.isLoading) {
        elements.chatInput.value = '';
        autoResizeTextarea();
        sendMessage(text);
    }
});

// Enter key to send (Shift+Enter for new line)
elements.chatInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        elements.sendButton.click();
    }
});

// Auto-resize textarea
elements.chatInput.addEventListener('input', autoResizeTextarea);

// Focus input on load
setTimeout(() => elements.chatInput.focus(), 500);

// ==================== Keyboard Shortcuts ====================
document.addEventListener('keydown', (e) => {
    // Ctrl+Enter to send
    if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) {
        e.preventDefault();
        elements.sendButton.click();
    }
});

// ==================== Initialize ====================
async function init() {
    console.log('🩺 AI Health Assistant loaded successfully!');
    console.log('📡 API URL:', CONFIG.API_URL);
    console.log('🔑 Session ID:', state.sessionId);
    console.log('💡 Type a question or click a quick button to start!');
    console.log('📚 Features: Symptoms | Vaccines | Nutrition | Mental Health | Hygiene | Prevention');
    
    // Check connection
    await checkConnection();
    
    // Periodic connection check
    setInterval(checkConnection, 30000);
}

// Initialize when DOM is ready
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
} else {
    init();
}

// ==================== Error Handling ====================
window.addEventListener('error', (e) => {
    console.error('Global error:', e.message);
});

window.addEventListener('unhandledrejection', (e) => {
    console.error('Unhandled promise rejection:', e.reason);
});

// ==================== Export for debugging ====================
window.__healthChatbot = {
    state,
    CONFIG,
    elements,
    sendMessage,
    checkConnection,
    addMessage
};