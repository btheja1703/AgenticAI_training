# Agentic RAG Frontend

Web application frontend for the Agentic RAG system, built with Node.js, Express, and Vanilla JavaScript.

## Features

- **Professional UI**: Built with Tabler admin template
- **Multi-page Application**: Home, About, Chat, and Contact pages
- **Real-time Chat**: WebSocket streaming and REST API support
- **Conversation Management**: LocalStorage-based persistence
- **Multiple Conversations**: Save and switch between conversation threads
- **Configurable Settings**: System messages and streaming toggle
- **Responsive Design**: Mobile-friendly layout
- **Dark Blue Theme**: Professional color scheme

## Quick Start

### Local Development

1. Install dependencies:
```bash
npm install
```

2. Configure environment (optional):
```bash
# Edit .env file
PORT=56000
API_BASE_URL=http://localhost:55000
```

3. Start the server:
```bash
npm start
```

4. Open browser:
```
http://localhost:56000
```

### Docker Deployment

1. Build and run:
```bash
docker-compose up -d
```

2. Access application:
```
http://localhost:56000
```

3. Stop:
```bash
docker-compose down
```

## Pages

### Home (`/`)
- Welcome page with system overview
- Feature highlights
- Project architecture information
- Quick links to chat and documentation

### About Us (`/about`)
- Detailed feature descriptions
- Technical stack information
- How it works (step-by-step)
- Use cases

### Chat (`/chat`)
- Main chat interface
- Conversation history sidebar
- Real-time and direct response modes
- Settings for system messages
- LocalStorage persistence

### Contact (`/contact`)
- Contact form (demo)
- Contact information
- Support details

## Chat Features

### Conversation Management
- **New Conversation**: Start fresh conversations
- **Save Conversations**: Auto-saved to localStorage
- **Load Conversations**: Access conversation history
- **Delete Conversations**: Remove individual conversations
- **Clear All**: Delete all stored conversations

### Settings
- **System Message**: Customize agent behavior
- **Streaming Toggle**: Enable/disable WebSocket streaming
- Real-time vs. complete responses

### Message Display
- User and assistant message differentiation
- Processing time and tool usage metadata
- Typing indicators
- Streaming status badges

## Project Structure

```
front-end/
├── public/
│   ├── index.html          # Home page
│   ├── about.html          # About page
│   ├── chat.html           # Chat interface
│   ├── contact.html        # Contact page
│   ├── css/
│   │   └── custom.css      # Custom styles
│   ├── js/
│   │   ├── api.js          # API client
│   │   ├── storage.js      # LocalStorage manager
│   │   └── chat.js         # Chat application logic
│   └── img/
│       └── favicon.ico
├── server.js               # Express server
├── package.json
├── .env                    # Environment configuration
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## API Integration

The frontend connects to the Agentic RAG backend API:

- **POST /query**: Direct complete responses
- **WS /ws/query**: WebSocket streaming responses
- **GET /health**: Backend health check

API base URL is configurable via environment variable.

## Configuration

### Environment Variables

```env
PORT=56000                              # Frontend server port
API_BASE_URL=http://localhost:55000    # Backend API URL
NODE_ENV=development                    # Environment
```

### LocalStorage Keys

- `agentic_rag_conversations`: All conversations
- `agentic_rag_settings`: User settings
- `agentic_rag_current`: Current conversation ID

## Technology Stack

- **Runtime**: Node.js 20+
- **Server**: Express.js
- **UI Framework**: Tabler (Bootstrap-based)
- **JavaScript**: Vanilla ES6+
- **Storage**: LocalStorage API
- **Real-time**: WebSocket API
- **Icons**: Tabler Icons
- **Security**: Helmet.js
- **Compression**: compression middleware

## Docker

### Image Details
- **Name**: `mm-agentic-rag-front-end`
- **Base**: `node:20-alpine`
- **Port**: `56000`
- **User**: Non-root user `nodejs`

### Build Manually
```bash
docker build -t mm-agentic-rag-front-end .
```

### Run Manually
```bash
docker run -p 56000:56000 \
  -e API_BASE_URL=http://localhost:55000 \
  mm-agentic-rag-front-end
```

## Development

### Scripts

- `npm start`: Start production server
- `npm run dev`: Start development server with nodemon

### Adding New Pages

1. Create HTML file in `public/`
2. Add route in `server.js`
3. Update navigation in all pages

### Customization

- **Colors**: Edit CSS variables in `custom.css`
- **Layout**: Modify HTML templates
- **Functionality**: Update JavaScript modules

## Browser Support

- Modern browsers (Chrome, Firefox, Safari, Edge)
- WebSocket support required for streaming
- LocalStorage support required for persistence

## License

MIT License - see [LICENSE](LICENSE) file for details

## Contributing

Contributions are welcome! Please ensure:
- Code follows existing patterns
- Test all features before submitting
- Update documentation as needed

## Support

For issues or questions:
- Check the documentation
- Review the backend API at `http://localhost:55000/docs`
- Contact the development team

## Notes

- Conversations are stored in browser localStorage
- Clear browser data will delete all conversations
- Backend must be running for chat functionality
- WebSocket connection requires ws:// protocol support
