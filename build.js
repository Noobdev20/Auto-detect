#!/usr/bin/env node
/**
 * Build script for Vercel deployment
 * Replaces API URL in index.html with environment variable
 */

const fs = require('fs');
const path = require('path');

const apiUrl = process.env.VITE_API_URL || process.env.API_URL || 'http://127.0.0.1:5000';
const htmlPath = path.join(__dirname, 'index.html');

console.log('Building with API URL:', apiUrl);

try {
    let html = fs.readFileSync(htmlPath, 'utf8');
    
    // Replace the default API URL with the environment variable
    html = html.replace(
        /return 'http:\/\/127\.0\.0\.1:5000'; \/\/ Change to your production API URL/g,
        `return '${apiUrl}';`
    );
    
    // Also add as data attribute for runtime access
    if (!html.includes('data-api-url')) {
        html = html.replace(
            '<head>',
            `<head>\n    <script data-api-url="${apiUrl}"></script>`
        );
    } else {
        html = html.replace(
            /<script data-api-url="[^"]*"><\/script>/,
            `<script data-api-url="${apiUrl}"></script>`
        );
    }
    
    fs.writeFileSync(htmlPath, html);
    console.log('✅ Build complete. API URL set to:', apiUrl);
} catch (error) {
    console.error('❌ Build failed:', error);
    process.exit(1);
}
