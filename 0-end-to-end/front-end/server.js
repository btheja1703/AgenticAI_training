const express = require('express');
const path = require('path');
const compression = require('compression');
const helmet = require('helmet');
require('dotenv').config();

const app = express();
const PORT = process.env.PORT || 56000;
const API_BASE_URL = process.env.API_BASE_URL || 'http://localhost:55000';

// Security and compression middleware
app.use(helmet({
    contentSecurityPolicy: false, // Allow inline scripts for simplicity
}));
app.use(compression());

// Serve static files
app.use(express.static(path.join(__dirname, 'public')));

// API configuration endpoint for frontend
app.get('/api/config', (req, res) => {
    res.json({
        apiBaseUrl: API_BASE_URL
    });
});

// Routes
app.get('/', (req, res) => {
    res.sendFile(path.join(__dirname, 'public', 'index.html'));
});

app.get('/about', (req, res) => {
    res.sendFile(path.join(__dirname, 'public', 'about.html'));
});

app.get('/chat', (req, res) => {
    res.sendFile(path.join(__dirname, 'public', 'chat.html'));
});

app.get('/contact', (req, res) => {
    res.sendFile(path.join(__dirname, 'public', 'contact.html'));
});

// 404 handler
app.use((req, res) => {
    res.status(404).sendFile(path.join(__dirname, 'public', 'index.html'));
});

// Start server
app.listen(PORT, () => {
    console.log(`\n╔${'═'.repeat(60)}╗`);
    console.log(`║${' '.repeat(15)}Agentic RAG Frontend${' '.repeat(25)}║`);
    console.log(`╚${'═'.repeat(60)}╝\n`);
    console.log(`🚀 Server running on: http://localhost:${PORT}`);
    console.log(`📡 API Backend: ${API_BASE_URL}`);
    console.log(`\n📄 Pages:`);
    console.log(`   - Home:    http://localhost:${PORT}/`);
    console.log(`   - About:   http://localhost:${PORT}/about`);
    console.log(`   - Chat:    http://localhost:${PORT}/chat`);
    console.log(`   - Contact: http://localhost:${PORT}/contact\n`);
});
