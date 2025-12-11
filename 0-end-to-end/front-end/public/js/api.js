// API Client for Agentic RAG backend
class APIClient {
    constructor() {
        this.baseUrl = '';
        this.init();
    }

    async init() {
        try {
            const response = await fetch('/api/config');
            const config = await response.json();
            this.baseUrl = config.apiBaseUrl;
        } catch (error) {
            console.error('Failed to load API configuration:', error);
            this.baseUrl = 'http://localhost:55000';
        }
    }

    // Send query using POST /query endpoint
    async sendQuery(query, systemMessage = null) {
        const response = await fetch(`${this.baseUrl}/query`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                query: query,
                system_message: systemMessage || undefined
            })
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.message || 'API request failed');
        }

        return await response.json();
    }

    // Stream query using WebSocket
    streamQuery(query, systemMessage, onMessage, onComplete, onError) {
        const wsUrl = this.baseUrl.replace('http', 'ws') + '/ws/query';
        const ws = new WebSocket(wsUrl);

        ws.onopen = () => {
            ws.send(JSON.stringify({
                query: query,
                system_message: systemMessage || undefined
            }));
        };

        ws.onmessage = (event) => {
            try {
                const data = JSON.parse(event.data);
                onMessage(data);

                if (data.type === 'complete') {
                    onComplete(data);
                } else if (data.type === 'error') {
                    onError(new Error(data.content));
                }
            } catch (error) {
                onError(error);
            }
        };

        ws.onerror = (error) => {
            onError(new Error('WebSocket connection error'));
        };

        ws.onclose = () => {
            // Connection closed
        };

        return ws;
    }

    // Check backend health
    async checkHealth() {
        try {
            const response = await fetch(`${this.baseUrl}/health`);
            return await response.json();
        } catch (error) {
            throw new Error('Backend is not accessible');
        }
    }
}

// Export for use in other modules
window.APIClient = APIClient;
