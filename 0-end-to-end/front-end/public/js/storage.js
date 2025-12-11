// Storage Manager for LocalStorage operations
class StorageManager {
    constructor() {
        this.CONVERSATIONS_KEY = 'agentic_rag_conversations';
        this.SETTINGS_KEY = 'agentic_rag_settings';
        this.CURRENT_CONVERSATION_KEY = 'agentic_rag_current';
    }

    // Get all conversations
    getConversations() {
        const data = localStorage.getItem(this.CONVERSATIONS_KEY);
        return data ? JSON.parse(data) : [];
    }

    // Save all conversations
    saveConversations(conversations) {
        localStorage.setItem(this.CONVERSATIONS_KEY, JSON.stringify(conversations));
    }

    // Get single conversation by ID
    getConversation(id) {
        const conversations = this.getConversations();
        return conversations.find(conv => conv.id === id);
    }

    // Save or update a conversation
    saveConversation(conversation) {
        const conversations = this.getConversations();
        const index = conversations.findIndex(conv => conv.id === conversation.id);
        
        if (index >= 0) {
            conversations[index] = conversation;
        } else {
            conversations.push(conversation);
        }
        
        this.saveConversations(conversations);
    }

    // Delete a conversation
    deleteConversation(id) {
        let conversations = this.getConversations();
        conversations = conversations.filter(conv => conv.id !== id);
        this.saveConversations(conversations);
        
        // Clear current if it's the deleted one
        if (this.getCurrentConversationId() === id) {
            this.setCurrentConversationId(null);
        }
    }

    // Clear all conversations
    clearAll() {
        localStorage.removeItem(this.CONVERSATIONS_KEY);
        localStorage.removeItem(this.CURRENT_CONVERSATION_KEY);
    }

    // Get settings
    getSettings() {
        const data = localStorage.getItem(this.SETTINGS_KEY);
        return data ? JSON.parse(data) : {
            systemMessage: '',
            streamingEnabled: false
        };
    }

    // Save settings
    saveSettings(settings) {
        localStorage.setItem(this.SETTINGS_KEY, JSON.stringify(settings));
    }

    // Get current conversation ID
    getCurrentConversationId() {
        return localStorage.getItem(this.CURRENT_CONVERSATION_KEY);
    }

    // Set current conversation ID
    setCurrentConversationId(id) {
        if (id) {
            localStorage.setItem(this.CURRENT_CONVERSATION_KEY, id);
        } else {
            localStorage.removeItem(this.CURRENT_CONVERSATION_KEY);
        }
    }

    // Create new conversation
    createConversation(title = null) {
        const conversation = {
            id: this.generateId(),
            title: title || `Conversation ${this.getConversations().length + 1}`,
            messages: [],
            createdAt: new Date().toISOString(),
            updatedAt: new Date().toISOString()
        };
        
        this.saveConversation(conversation);
        return conversation;
    }

    // Generate unique ID
    generateId() {
        return `conv_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
    }

    // Update conversation title
    updateConversationTitle(id, title) {
        const conversation = this.getConversation(id);
        if (conversation) {
            conversation.title = title;
            conversation.updatedAt = new Date().toISOString();
            this.saveConversation(conversation);
        }
    }

    // Add message to conversation
    addMessage(conversationId, message) {
        const conversation = this.getConversation(conversationId);
        if (conversation) {
            conversation.messages.push({
                ...message,
                timestamp: new Date().toISOString()
            });
            conversation.updatedAt = new Date().toISOString();
            
            // Auto-generate title from first user message if not set
            if (conversation.messages.length === 1 && message.role === 'user' && 
                conversation.title.startsWith('Conversation ')) {
                const shortTitle = message.content.substring(0, 50) + 
                    (message.content.length > 50 ? '...' : '');
                conversation.title = shortTitle;
            }
            
            this.saveConversation(conversation);
        }
    }
}

// Export for use in other modules
window.StorageManager = StorageManager;
