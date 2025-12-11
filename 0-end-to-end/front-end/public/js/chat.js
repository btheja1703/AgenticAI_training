// Main Chat Application
class ChatApp {
    constructor() {
        this.storage = new StorageManager();
        this.api = new APIClient();
        this.currentConversationId = null;
        this.currentWebSocket = null;
        this.init();
    }

    init() {
        this.loadSettings();
        this.setupEventListeners();
        this.loadConversations();
        this.restoreSession();
    }

    setupEventListeners() {
        // Send message
        document.getElementById('sendBtn').addEventListener('click', () => this.sendMessage());
        document.getElementById('messageInput').addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });

        // New conversation
        document.getElementById('newConversationBtn').addEventListener('click', () => this.newConversation());

        // Settings
        document.getElementById('settingsBtn').addEventListener('click', () => this.openSettings());
        document.getElementById('saveSettingsBtn').addEventListener('click', () => this.saveSettings());

        // Clear all
        document.getElementById('clearAllBtn').addEventListener('click', () => this.clearAll());
    }

    loadSettings() {
        const settings = this.storage.getSettings();
        document.getElementById('systemMessage').value = settings.systemMessage || '';
        document.getElementById('streamingToggle').checked = settings.streamingEnabled || false;
    }

    saveSettings() {
        const settings = {
            systemMessage: document.getElementById('systemMessage').value,
            streamingEnabled: document.getElementById('streamingToggle').checked
        };
        this.storage.saveSettings(settings);
        
        // Close modal
        const modalEl = document.getElementById('settingsModal');
        if (typeof bootstrap !== 'undefined') {
            const modal = bootstrap.Modal.getInstance(modalEl);
            if (modal) modal.hide();
        } else {
            // Fallback: manually hide modal
            modalEl.classList.remove('show');
            modalEl.style.display = 'none';
            document.body.classList.remove('modal-open');
            
            // Remove backdrop
            const backdrop = document.getElementById('modalBackdrop');
            if (backdrop) backdrop.remove();
        }
        
        this.showToast('Settings saved successfully');
    }

    openSettings() {
        const modalEl = document.getElementById('settingsModal');
        if (typeof bootstrap !== 'undefined') {
            const modal = new bootstrap.Modal(modalEl);
            modal.show();
        } else {
            // Fallback: manually show modal
            modalEl.classList.add('show');
            modalEl.style.display = 'block';
            document.body.classList.add('modal-open');
            
            // Add backdrop
            const backdrop = document.createElement('div');
            backdrop.className = 'modal-backdrop fade show';
            backdrop.id = 'modalBackdrop';
            document.body.appendChild(backdrop);
        }
    }

    loadConversations() {
        const conversations = this.storage.getConversations();
        const container = document.getElementById('conversationList');
        
        if (conversations.length === 0) {
            container.innerHTML = '<div class="text-center text-muted p-3">No conversations yet</div>';
            return;
        }

        container.innerHTML = conversations.map(conv => `
            <div class="conversation-item list-group-item list-group-item-action ${conv.id === this.currentConversationId ? 'active' : ''}" 
                 data-id="${conv.id}">
                <div class="d-flex w-100 justify-content-between">
                    <h6 class="mb-1">${this.escapeHtml(conv.title)}</h6>
                    <button class="btn btn-sm btn-ghost-danger delete-conversation" data-id="${conv.id}">
                        <i class="ti ti-trash icon"></i>
                    </button>
                </div>
                <small class="text-muted">${new Date(conv.updatedAt).toLocaleDateString()}</small>
            </div>
        `).join('');

        // Add click listeners
        container.querySelectorAll('.conversation-item').forEach(item => {
            item.addEventListener('click', (e) => {
                if (!e.target.closest('.delete-conversation')) {
                    this.loadConversation(item.dataset.id);
                }
            });
        });

        container.querySelectorAll('.delete-conversation').forEach(btn => {
            btn.addEventListener('click', (e) => {
                e.stopPropagation();
                this.deleteConversation(btn.dataset.id);
            });
        });
    }

    newConversation() {
        const conversation = this.storage.createConversation();
        this.currentConversationId = conversation.id;
        this.storage.setCurrentConversationId(conversation.id);
        this.loadConversations();
        this.displayMessages([]);
    }

    loadConversation(id) {
        this.currentConversationId = id;
        this.storage.setCurrentConversationId(id);
        const conversation = this.storage.getConversation(id);
        if (conversation) {
            this.displayMessages(conversation.messages);
            this.loadConversations(); // Refresh to update active state
        }
    }

    deleteConversation(id) {
        if (confirm('Are you sure you want to delete this conversation?')) {
            this.storage.deleteConversation(id);
            if (this.currentConversationId === id) {
                this.newConversation();
            } else {
                this.loadConversations();
            }
        }
    }

    clearAll() {
        if (confirm('Are you sure you want to delete all conversations? This cannot be undone.')) {
            this.storage.clearAll();
            this.newConversation();
            this.showToast('All conversations cleared');
        }
    }

    restoreSession() {
        const lastConvId = this.storage.getCurrentConversationId();
        if (lastConvId && this.storage.getConversation(lastConvId)) {
            this.loadConversation(lastConvId);
        } else {
            this.newConversation();
        }
    }

    async sendMessage() {
        const input = document.getElementById('messageInput');
        const message = input.value.trim();
        
        if (!message) return;

        // Ensure we have a conversation
        if (!this.currentConversationId) {
            this.newConversation();
        }

        // Add user message
        this.storage.addMessage(this.currentConversationId, {
            role: 'user',
            content: message
        });

        // Display user message
        this.addMessageToUI('user', message);
        input.value = '';

        const settings = this.storage.getSettings();
        const systemMessage = settings.systemMessage || null;

        if (settings.streamingEnabled) {
            this.sendStreamingMessage(message, systemMessage);
        } else {
            this.sendDirectMessage(message, systemMessage);
        }

        // Reload conversations to update title
        this.loadConversations();
    }

    async sendDirectMessage(query, systemMessage) {
        this.showTyping();

        try {
            const response = await this.api.sendQuery(query, systemMessage);
            this.hideTyping();
            
            const assistantMessage = {
                role: 'assistant',
                content: response.answer,
                metadata: response.metadata
            };

            this.storage.addMessage(this.currentConversationId, assistantMessage);
            this.addMessageToUI('assistant', response.answer, response.metadata);
        } catch (error) {
            this.hideTyping();
            this.showError(error.message);
        }
    }

    sendStreamingMessage(query, systemMessage) {
        let fullContent = '';
        let messageElement = null;
        const metadata = { streaming: true };

        this.showTyping();

        try {
            this.currentWebSocket = this.api.streamQuery(
                query,
                systemMessage,
                (data) => {
                    this.hideTyping();

                    if (data.type === 'step') {
                        if (!messageElement) {
                            messageElement = this.addMessageToUI('assistant', data.content, { streaming: true });
                        } else {
                            fullContent += '\n' + data.content;
                            this.updateMessageContent(messageElement, fullContent);
                        }
                    }
                },
                (data) => {
                    // Complete
                    if (messageElement) {
                        const finalMetadata = data.metadata || {};
                        this.updateMessageMetadata(messageElement, finalMetadata);
                        
                        this.storage.addMessage(this.currentConversationId, {
                            role: 'assistant',
                            content: fullContent,
                            metadata: finalMetadata
                        });
                    }
                },
                (error) => {
                    this.hideTyping();
                    this.showError(error.message);
                }
            );
        } catch (error) {
            this.hideTyping();
            this.showError(error.message);
        }
    }

    displayMessages(messages) {
        const container = document.getElementById('chatMessages');
        container.innerHTML = '';

        if (messages.length === 0) {
            container.innerHTML = `
                <div class="empty-state">
                    <i class="ti ti-message-circle"></i>
                    <p>Start a conversation by typing a message below</p>
                </div>
            `;
            return;
        }

        messages.forEach(msg => {
            this.addMessageToUI(msg.role, msg.content, msg.metadata, false);
        });

        this.scrollToBottom();
    }

    addMessageToUI(role, content, metadata = {}, scroll = true) {
        const container = document.getElementById('chatMessages');
        const isEmpty = container.querySelector('.empty-state');
        if (isEmpty) container.innerHTML = '';

        const messageDiv = document.createElement('div');
        messageDiv.className = `message message-${role}`;
        
        const contentDiv = document.createElement('div');
        contentDiv.className = 'message-content';
        contentDiv.textContent = content;
        
        messageDiv.appendChild(contentDiv);

        if (metadata) {
            const metadataDiv = document.createElement('div');
            metadataDiv.className = 'message-metadata';
            
            if (metadata.streaming) {
                metadataDiv.innerHTML = '<span class="badge badge-streaming">Streaming...</span>';
            } else if (metadata.processing_time_ms) {
                metadataDiv.innerHTML = `
                    <small>
                        ${metadata.processing_time_ms}ms
                        ${metadata.tools_used ? ` • Tools: ${metadata.tools_used.join(', ')}` : ''}
                    </small>
                `;
            }
            
            messageDiv.appendChild(metadataDiv);
        }

        container.appendChild(messageDiv);
        
        if (scroll) this.scrollToBottom();
        
        return messageDiv;
    }

    updateMessageContent(messageElement, content) {
        const contentDiv = messageElement.querySelector('.message-content');
        if (contentDiv) {
            contentDiv.textContent = content;
        }
        this.scrollToBottom();
    }

    updateMessageMetadata(messageElement, metadata) {
        const metadataDiv = messageElement.querySelector('.message-metadata');
        if (metadataDiv && metadata.processing_time_ms) {
            metadataDiv.innerHTML = `
                <small>
                    ${metadata.processing_time_ms}ms
                    ${metadata.tools_used ? ` • Tools: ${metadata.tools_used.join(', ')}` : ''}
                </small>
            `;
        }
    }

    showTyping() {
        const container = document.getElementById('chatMessages');
        const typing = document.createElement('div');
        typing.id = 'typingIndicator';
        typing.className = 'message message-assistant';
        typing.innerHTML = `
            <div class="typing-indicator">
                <span></span><span></span><span></span>
            </div>
        `;
        container.appendChild(typing);
        this.scrollToBottom();
    }

    hideTyping() {
        const typing = document.getElementById('typingIndicator');
        if (typing) typing.remove();
    }

    scrollToBottom() {
        const container = document.getElementById('chatMessages');
        container.scrollTop = container.scrollHeight;
    }

    showError(message) {
        this.showToast(`Error: ${message}`, 'danger');
    }

    showToast(message, type = 'success') {
        // Create toast notification (simplified)
        alert(message);
    }

    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
}

// Initialize app when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    window.chatApp = new ChatApp();
});
