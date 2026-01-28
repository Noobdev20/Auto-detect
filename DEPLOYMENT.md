# 🚀 Deployment Guide - Chain Confusion Resolver

## Overview

This guide covers deploying the Chain Confusion Resolver frontend to Vercel. The frontend is a static site that connects to a separate API server.

## Prerequisites

- GitHub account
- Vercel account (free tier works)
- API server deployed (can be on Vercel, Railway, or any hosting service)

## Step 1: Prepare Your Repository

### Folder Structure

Your project should have this structure:

```
chain-confusion-resolver/
├── index.html          # Main entry point
├── vercel.json        # Vercel configuration
├── .env.example      # Environment variable template
└── README.md
```

### Important Files

1. **index.html** - Your main frontend file (already created)
2. **vercel.json** - Vercel configuration (already created)
3. **.env.example** - Template for environment variables (already created)

## Step 2: Set Up Environment Variables

The frontend needs to know where your API server is located.

### For Local Development

Create a `.env` file (don't commit this):

```bash
VITE_API_URL=http://127.0.0.1:5000
```

### For Production

You'll set this in Vercel's dashboard (see Step 5).

## Step 3: Update index.html API URL

The `index.html` file already has logic to read the API URL from environment variables. Make sure it's set up correctly:

```javascript
const API_URL = (() => {
    // Check for environment variable
    if (typeof window !== 'undefined' && window.env && window.env.API_URL) {
        return window.env.API_URL;
    }
    // Default fallback
    return 'https://your-api-domain.vercel.app' || 'http://127.0.0.1:5000';
})();
```

**Before deploying**, update the fallback URL to your actual API URL.

## Step 4: Push to GitHub

1. **Initialize Git** (if not already done):
   ```bash
   git init
   git add .
   git commit -m "Initial commit - Chain Confusion Resolver"
   ```

2. **Create GitHub Repository**:
   - Go to https://github.com/new
   - Create a new repository
   - Don't initialize with README (you already have one)

3. **Push to GitHub**:
   ```bash
   git remote add origin https://github.com/yourusername/chain-confusion-resolver.git
   git branch -M main
   git push -u origin main
   ```

## Step 5: Deploy to Vercel

### Option A: Via Vercel Dashboard (Recommended)

1. **Go to Vercel**: https://vercel.com
2. **Sign in** with GitHub
3. **Click "Add New Project"**
4. **Import your repository**:
   - Select your GitHub repository
   - Vercel will auto-detect it's a static site
5. **Configure Project**:
   - Framework Preset: "Other"
   - Root Directory: `./` (or leave default)
   - Build Command: (leave empty - it's a static site)
   - Output Directory: (leave empty)
6. **Environment Variables**:
   - Click "Environment Variables"
   - Add: `VITE_API_URL` = `https://your-api-domain.vercel.app`
   - Make sure it's set for "Production", "Preview", and "Development"
7. **Click "Deploy"**

### Option B: Via Vercel CLI

1. **Install Vercel CLI**:
   ```bash
   npm i -g vercel
   ```

2. **Login**:
   ```bash
   vercel login
   ```

3. **Deploy**:
   ```bash
   vercel
   ```

4. **Set Environment Variables**:
   ```bash
   vercel env add VITE_API_URL
   # Enter your API URL when prompted
   ```

5. **Redeploy**:
   ```bash
   vercel --prod
   ```

## Step 6: Update index.html for Production

Since Vercel doesn't automatically inject environment variables into static HTML, you have two options:

### Option A: Build-time Replacement (Recommended)

Create a simple build script that replaces the API URL:

1. **Create `build.js`**:
   ```javascript
   const fs = require('fs');
   const path = require('path');
   
   const apiUrl = process.env.VITE_API_URL || 'https://your-api-domain.vercel.app';
   const htmlPath = path.join(__dirname, 'index.html');
   let html = fs.readFileSync(htmlPath, 'utf8');
   
   // Replace the API URL in the JavaScript
   html = html.replace(
       /return 'https:\/\/your-api-domain\.vercel\.app'/g,
       `return '${apiUrl}'`
   );
   
   fs.writeFileSync(htmlPath, html);
   console.log('Build complete. API URL:', apiUrl);
   ```

2. **Update `vercel.json`**:
   ```json
   {
     "version": 2,
     "builds": [
       {
         "src": "build.js",
         "use": "@vercel/node"
       },
       {
         "src": "index.html",
         "use": "@vercel/static"
       }
     ]
   }
   ```

### Option B: Runtime Configuration (Simpler)

Update `index.html` to read from a config file or use a simpler approach:

```javascript
const API_URL = (() => {
    // Try to get from a config script tag
    const configScript = document.querySelector('script[data-api-url]');
    if (configScript) {
        return configScript.getAttribute('data-api-url');
    }
    // Fallback to environment variable (for build tools)
    if (typeof process !== 'undefined' && process.env && process.env.VITE_API_URL) {
        return process.env.VITE_API_URL;
    }
    // Production default
    return 'https://your-api-domain.vercel.app';
})();
```

Then in your HTML, add:
```html
<script data-api-url="https://your-api-domain.vercel.app"></script>
```

## Step 7: Verify Deployment

1. **Visit your Vercel URL**: `https://your-project.vercel.app`
2. **Test the application**:
   - Enter a transaction hash
   - Click "Analyze Transaction"
   - Verify it connects to your API
3. **Check browser console** for any errors
4. **Verify API calls** are going to the correct endpoint

## Step 8: Custom Domain (Optional)

1. **In Vercel Dashboard**:
   - Go to your project
   - Click "Settings" → "Domains"
   - Add your custom domain
   - Follow DNS configuration instructions

## Troubleshooting

### Issue: API calls failing

**Check:**
- Environment variable `VITE_API_URL` is set correctly in Vercel
- API server is deployed and accessible
- CORS is enabled on API server
- Check browser console for errors

### Issue: Environment variables not working

**Solution:**
- Vercel doesn't inject env vars into static HTML by default
- Use one of the build-time replacement methods above
- Or use a runtime config approach

### Issue: Build failing

**Check:**
- `vercel.json` is correctly configured
- No build command needed for static sites
- All files are committed to Git

### Issue: CORS errors

**Solution:**
- Make sure your API server has CORS enabled
- Add your Vercel domain to allowed origins
- Check `api_server.py` has `CORS(app)` enabled

## Production Checklist

- [ ] API server is deployed and accessible
- [ ] Environment variable `VITE_API_URL` is set in Vercel
- [ ] `index.html` has correct API URL fallback
- [ ] CORS is enabled on API server
- [ ] Tested with a real transaction hash
- [ ] Custom domain configured (if applicable)
- [ ] Analytics/monitoring set up (optional)

## Next Steps

- Set up monitoring (Vercel Analytics)
- Configure custom domain
- Set up CI/CD for automatic deployments
- Add error tracking (Sentry, etc.)

---

**Need Help?**
- Vercel Docs: https://vercel.com/docs
- Vercel Support: https://vercel.com/support
