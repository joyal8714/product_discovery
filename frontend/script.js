const chatMessages = document.getElementById('chatMessages');
const messageInput = document.getElementById('messageInput');
const sendBtn = document.getElementById('sendBtn');
const welcomeScreen = document.getElementById('welcomeScreen');
const newChatBtn = document.getElementById('newChatBtn');
const uploadBtn = document.getElementById('uploadBtn');
const fileInput = document.getElementById('fileInput');
const imagePreviewContainer = document.getElementById('imagePreviewContainer');
const imagePreview = document.getElementById('imagePreview');
const removeImageBtn = document.getElementById('removeImageBtn');

let currentImageData = null;

const API_URL = '/chat';

function generateThreadId() {
    return 'thread_' + Math.random().toString(36).substring(2, 15);
}

let currentThreadId = generateThreadId();

// ===== Auto-resize textarea =====
messageInput.addEventListener('input', () => {
    messageInput.style.height = 'auto';
    messageInput.style.height = Math.min(messageInput.scrollHeight, 120) + 'px';
});

// ===== Send on Enter (Shift+Enter for newline) =====
messageInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
    }
});

sendBtn.addEventListener('click', sendMessage);

// ===== Image Upload =====
uploadBtn.addEventListener('click', () => {
    fileInput.click();
});

fileInput.addEventListener('change', (e) => {
    const file = e.target.files[0];
    if (file) {
        const reader = new FileReader();
        reader.onload = (e) => {
            currentImageData = e.target.result;
            imagePreview.src = currentImageData;
            imagePreviewContainer.style.display = 'inline-block';
        };
        reader.readAsDataURL(file);
    }
});

removeImageBtn.addEventListener('click', () => {
    currentImageData = null;
    fileInput.value = '';
    imagePreviewContainer.style.display = 'none';
});

// ===== Quick prompt chips =====
document.querySelectorAll('.prompt-chip').forEach(chip => {
    chip.addEventListener('click', () => {
        messageInput.value = chip.dataset.prompt;
        sendMessage();
    });
});

// ===== New Chat =====
newChatBtn.addEventListener('click', () => {
    currentThreadId = generateThreadId();
    chatMessages.innerHTML = '';
    chatMessages.appendChild(createWelcomeScreen());
});

// ===== Core: Send Message =====
async function sendMessage() {
    const query = messageInput.value.trim();
    if (!query && !currentImageData) return;

    // Hide welcome screen
    if (welcomeScreen) welcomeScreen.remove();

    // Add user message
    let userHtml = query ? `<p>${escapeHtml(query)}</p>` : '';
    if (currentImageData) {
        userHtml = `<img src="${currentImageData}" style="max-width: 100%; max-height: 200px; border-radius: 8px; margin-bottom: 8px;"><br>` + userHtml;
    }
    appendMessage('user', userHtml || 'Sent an image', true);

    const payloadImageData = currentImageData;

    messageInput.value = '';
    messageInput.style.height = 'auto';
    currentImageData = null;
    fileInput.value = '';
    imagePreviewContainer.style.display = 'none';

    // Show typing indicator
    const typingEl = appendTyping();

    // Disable input while loading
    sendBtn.disabled = true;
    messageInput.disabled = true;
    uploadBtn.disabled = true;

    try {
        const res = await fetch(`${API_URL}?thread_id=${currentThreadId}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                query: query,
                image_data: payloadImageData
            })
        });

        if (!res.ok) throw new Error(`Server error: ${res.status}`);

        const data = await res.json();
        typingEl.remove();

        // Build bot response
        const botContent = buildBotResponse(data);
        appendMessage('bot', botContent, true);
    } catch (err) {
        typingEl.remove();
        appendMessage('bot', `<p style="color:#f87171;">⚠️ Something went wrong: ${err.message}</p><p>Please try again.</p>`, true);
    } finally {
        sendBtn.disabled = false;
        messageInput.disabled = false;
        uploadBtn.disabled = false;
        messageInput.focus();
    }
}

// ===== Build bot response HTML =====
function buildBotResponse(data) {
    let html = '';

    // Main text response
    if (data.response) {
        // Convert markdown-like formatting
        const formatted = formatText(data.response);
        html += formatted;
    }

    // Product cards
    if (data.show_cards && data.search_results && data.search_results.length > 0) {
        html += '<div class="product-cards">';
        data.search_results.forEach(product => {
            const proxyImgSrc = product.image ? `/proxy-image?url=${encodeURIComponent(product.image)}` : '';
            const faviconSrc = product.source ? `https://www.google.com/s2/favicons?domain=${encodeURIComponent(product.source)}&sz=128` : '';
            
            html += `
                <div class="product-card">
                    <div class="product-card-image-wrapper">
                        ${proxyImgSrc ? `<img class="product-card-image" src="${proxyImgSrc}" alt="${escapeHtml(product.title || 'Product')}" onerror="this.onerror=null; if('${faviconSrc}'){this.src='${faviconSrc}'; this.classList.add('favicon-fallback')} else {this.style.display='none'}">` : `<div class="product-card-placeholder">💎</div>`}
                    </div>
                    <div class="product-card-body">
                        <div class="product-card-title">${escapeHtml(product.title || 'Product')}</div>
                        <div class="product-card-meta">
                            <span>💰 ${escapeHtml(product.price || 'Visit retailer for price')}</span>
                            <span>🏪 ${escapeHtml(product.source || 'Unknown')}</span>
                        </div>
                        ${product.snippet ? `<div class="product-card-snippet">${escapeHtml(product.snippet)}</div>` : ''}
                        ${product.link ? `<a class="product-card-link" href="${escapeHtml(product.link)}" target="_blank" rel="noopener">🔗 Visit retailer →</a>` : ''}
                    </div>
                </div>
            `;
        });
        html += '</div>';

        // Disclaimer
        html += `
            <div class="disclaimer-box">
                ⚠️ <strong>Disclaimer:</strong> All product information, prices, shipping, and return policies are sourced from third-party retailer websites. We cannot guarantee accuracy — please verify details directly on the retailer's website before purchasing.
            </div>
        `;
    }

    return html;
}

// ===== Format markdown text to HTML =====
function formatText(text) {
    let html = escapeHtml(text);

    // Horizontal rules: --- or ***
    html = html.replace(/^(-{3,}|\*{3,})$/gm, '<hr>');

    // Headers: ### → h3, ## → h2, # → h1
    html = html.replace(/^#### (.+)$/gm, '<h4>$1</h4>');
    html = html.replace(/^### (.+)$/gm, '<h3>$1</h3>');
    html = html.replace(/^## (.+)$/gm, '<h2>$1</h2>');
    html = html.replace(/^# (.+)$/gm, '<h1>$1</h1>');

    // Bold + Italic: ***text***
    html = html.replace(/\*\*\*(.*?)\*\*\*/g, '<strong><em>$1</em></strong>');
    // Bold: **text**
    html = html.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    // Italic: *text*
    html = html.replace(/\*(.*?)\*/g, '<em>$1</em>');

    // Inline code: `text`
    html = html.replace(/`([^`]+)`/g, '<code>$1</code>');

    // Links: [text](url)
    html = html.replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2" target="_blank" rel="noopener">$1</a>');

    // Markdown tables: detect and convert
    html = convertMarkdownTables(html);

    // Bullet lists: lines starting with - or •
    html = html.replace(/^[\s]*[-•]\s+(.+)$/gm, '<li>$1</li>');
    html = html.replace(/((?:<li>.*<\/li>\n?)+)/g, '<ul>$1</ul>');

    // Numbered lists: lines starting with 1. 2. etc.
    html = html.replace(/^\d+\.\s+(.+)$/gm, '<li>$1</li>');
    // Wrap consecutive <li> not inside <ul> into <ol>
    html = html.replace(/(<li>(?:(?!<\/?[uo]l>).)*<\/li>\n?)+/g, (match) => {
        if (match.includes('<ul>')) return match;
        return '<ol>' + match + '</ol>';
    });

    // Paragraphs: double newlines
    html = html.replace(/\n{2,}/g, '</p><p>');
    // Single line breaks
    html = html.replace(/\n/g, '<br>');

    // Wrap in paragraph
    html = '<p>' + html + '</p>';

    // Clean up empty paragraphs
    html = html.replace(/<p>\s*<\/p>/g, '');
    // Don't wrap block elements in <p>
    html = html.replace(/<p>(<h[1-4]>)/g, '$1');
    html = html.replace(/(<\/h[1-4]>)<\/p>/g, '$1');
    html = html.replace(/<p>(<table)/g, '$1');
    html = html.replace(/(<\/table>)<\/p>/g, '$1');
    html = html.replace(/<p>(<[uo]l>)/g, '$1');
    html = html.replace(/(<\/[uo]l>)<\/p>/g, '$1');
    html = html.replace(/<p>(<hr>)<\/p>/g, '$1');
    html = html.replace(/<p><br>/g, '<p>');
    html = html.replace(/<br><\/p>/g, '</p>');

    return html;
}

// ===== Convert markdown tables to HTML =====
function convertMarkdownTables(html) {
    const lines = html.split('\n');
    let result = [];
    let tableLines = [];
    let inTable = false;

    for (let i = 0; i < lines.length; i++) {
        const line = lines[i].trim();
        const isTableRow = line.startsWith('|') && line.endsWith('|') && line.includes('|');

        if (isTableRow) {
            tableLines.push(line);
            inTable = true;
        } else {
            if (inTable && tableLines.length > 0) {
                result.push(buildTable(tableLines));
                tableLines = [];
                inTable = false;
            }
            result.push(lines[i]);
        }
    }
    // Flush remaining table
    if (tableLines.length > 0) {
        result.push(buildTable(tableLines));
    }

    return result.join('\n');
}

function buildTable(lines) {
    // Filter out separator rows (|---|---|)
    const dataRows = lines.filter(line => !line.match(/^\|[\s-:|]+\|$/));
    if (dataRows.length === 0) return '';

    let tableHtml = '<table>';

    dataRows.forEach((row, idx) => {
        const cells = row.split('|').filter((_, i, arr) => i > 0 && i < arr.length - 1).map(c => c.trim());
        const tag = idx === 0 ? 'th' : 'td';
        const rowTag = idx === 0 ? 'thead' : (idx === 1 ? 'tbody' : '');

        if (idx === 0) tableHtml += '<thead>';
        if (idx === 1) tableHtml += '<tbody>';

        tableHtml += '<tr>' + cells.map(c => `<${tag}>${c}</${tag}>`).join('') + '</tr>';

        if (idx === 0) tableHtml += '</thead>';
    });

    if (dataRows.length > 1) tableHtml += '</tbody>';
    tableHtml += '</table>';
    return tableHtml;
}

// ===== Append message to chat =====
function appendMessage(type, content, isHtml = false) {
    const wrapper = document.createElement('div');
    wrapper.className = `message ${type}`;

    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.textContent = type === 'user' ? '👤' : '💎';

    const bubble = document.createElement('div');
    bubble.className = 'message-content';

    if (isHtml) {
        bubble.innerHTML = content;
    } else {
        bubble.innerHTML = `<p>${escapeHtml(content)}</p>`;
    }

    wrapper.appendChild(avatar);
    wrapper.appendChild(bubble);
    chatMessages.appendChild(wrapper);

    // Scroll to bottom
    chatMessages.scrollTop = chatMessages.scrollHeight;
    return wrapper;
}

// ===== Typing indicator =====
function appendTyping() {
    const wrapper = document.createElement('div');
    wrapper.className = 'message bot';
    wrapper.innerHTML = `
        <div class="message-avatar">💎</div>
        <div class="message-content">
            <div class="typing-indicator">
                <span></span><span></span><span></span>
            </div>
        </div>
    `;
    chatMessages.appendChild(wrapper);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    return wrapper;
}

// ===== Welcome screen builder =====
function createWelcomeScreen() {
    const div = document.createElement('div');
    div.className = 'welcome-screen';
    div.id = 'welcomeScreen';
    div.innerHTML = `
        <div class="welcome-icon">💎</div>
        <h2>Welcome to JewelBot</h2>
        <p>I help you find and compare jewelry from trusted global retailers. Tell me what you're looking for!</p>
        <div class="quick-prompts">
            <button class="prompt-chip" data-prompt="Find me a gold engagement ring under 50000">💍 Gold engagement ring</button>
            <button class="prompt-chip" data-prompt="Show me diamond necklaces from trusted retailers">📿 Diamond necklaces</button>
            <button class="prompt-chip" data-prompt="Best silver bracelets under 10000">✨ Silver bracelets</button>
            <button class="prompt-chip" data-prompt="Compare platinum vs gold wedding bands">⚖️ Compare metals</button>
        </div>
    `;
    // Re-attach click handlers
    div.querySelectorAll('.prompt-chip').forEach(chip => {
        chip.addEventListener('click', () => {
            messageInput.value = chip.dataset.prompt;
            sendMessage();
        });
    });
    return div;
}

// ===== Escape HTML =====
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
