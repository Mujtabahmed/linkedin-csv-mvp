# 🚀 Deployment Guide (Production-Ready)

This guide shows how to deploy the LinkedIn ICP Matching System **without Docker** using modern cloud platforms.

## 🏗️ Deployment Architecture

```
┌──────────────────────────────────────────────┐
│  Vercel (Frontend)                           │
│  https://your-app.vercel.app                 │
│  • Next.js hosting                           │
│  • Global CDN                                │
│  • Automatic HTTPS                           │
└──────────────────────────────────────────────┘
              ↓ API calls
┌──────────────────────────────────────────────┐
│  Railway/Render (Backend)                    │
│  https://your-api.railway.app                │
│  • FastAPI server                            │
│  • Python 3.11 runtime                       │
│  • Environment variables                     │
└──────────────────────────────────────────────┘
              ↓                    ↓
┌────────────────────┐  ┌──────────────────────┐
│  Neo4j AuraDB      │  │  Supabase/Neon       │
│  (Graph DB)        │  │  (PostgreSQL)        │
│  Free: 50K nodes   │  │  Free: 500MB         │
└────────────────────┘  └──────────────────────┘
```

---

## 📋 Step 1: Deploy Databases

### A. Neo4j AuraDB (Free Tier)

1. **Create Account**: https://neo4j.com/cloud/aura-free/
2. **Create Database**:
   - Click "New Instance"
   - Choose "AuraDB Free"
   - Name: `linkedin-icp-graph`
   - Wait 2-3 minutes for provisioning
3. **Save Credentials**:
   ```
   URI: neo4j+s://xxxxx.databases.neo4j.io
   Username: neo4j
   Password: <generated-password>
   ```
   ⚠️ **Save these immediately - password shown only once!**

### B. Supabase PostgreSQL (Free Tier)

1. **Create Account**: https://supabase.com
2. **Create Project**:
   - Click "New Project"
   - Name: `linkedin-icp`
   - Database Password: (choose strong password)
   - Region: (closest to you)
3. **Get Connection String**:
   - Go to Settings > Database
   - Copy "Connection string" (Pooling mode)
   - Example: `postgresql://postgres.xxxxx:[password]@aws-0-us-east-1.pooler.supabase.com:5432/postgres`

**Alternative: Neon PostgreSQL** (https://neon.tech)
- Also free tier
- Similar setup process
- Get connection string from dashboard

---

## 📋 Step 2: Deploy Backend (Railway or Render)

### Option A: Railway (Recommended)

#### Prerequisites
- GitHub account
- Railway account (https://railway.app)

#### Steps

1. **Push Code to GitHub**:
   ```bash
   cd Linkedin_CSV_MVP
   git init
   git add .
   git commit -m "Initial commit"
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/linkedin-icp-mvp.git
   git push -u origin main
   ```

2. **Deploy on Railway**:
   - Go to https://railway.app
   - Click "Start a New Project"
   - Choose "Deploy from GitHub repo"
   - Select your `linkedin-icp-mvp` repository
   - Railway will auto-detect Python and start building

3. **Configure Environment Variables**:
   - In Railway dashboard, click on your service
   - Go to "Variables" tab
   - Add these variables:

   ```env
   # Neo4j Configuration
   NEO4J_URI=neo4j+s://xxxxx.databases.neo4j.io
   NEO4J_USER=neo4j
   NEO4J_PASSWORD=your-auradb-password

   # PostgreSQL Configuration
   POSTGRES_HOST=aws-0-us-east-1.pooler.supabase.com
   POSTGRES_PORT=5432
   POSTGRES_DB=postgres
   POSTGRES_USER=postgres.xxxxx
   POSTGRES_PASSWORD=your-supabase-password

   # OR use full connection string
   DATABASE_URL=postgresql://postgres.xxxxx:[password]@aws-0-us-east-1.pooler.supabase.com:5432/postgres

   # OpenAI Configuration
   OPENAI_API_KEY=sk-your-actual-openai-api-key
   OPENAI_MODEL=gpt-4o-mini

   # Application Settings
   APP_NAME=LinkedIn ICP Matching System
   DEBUG=False
   ```

4. **Configure Build Settings**:
   - Railway auto-detects, but verify:
   - Build Command: `pip install -r backend/requirements.txt`
   - Start Command: `cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT`

5. **Generate Domain**:
   - Go to Settings > Networking
   - Click "Generate Domain"
   - You'll get: `https://your-app.up.railway.app`
   - ✅ **Save this URL - you'll need it for frontend!**

#### Cost: Railway Free Tier
- $5 credit/month (enough for small MVP)
- After credit: ~$5-10/month for light usage

---

### Option B: Render

1. **Create Account**: https://render.com
2. **New Web Service**:
   - Connect GitHub repository
   - Name: `linkedin-icp-backend`
   - Environment: `Python 3`
   - Build Command: `pip install -r backend/requirements.txt`
   - Start Command: `cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT`

3. **Add Environment Variables** (same as Railway above)

4. **Deploy**:
   - Click "Create Web Service"
   - Wait 5-10 minutes for first deploy
   - You'll get: `https://your-app.onrender.com`

#### Cost: Render Free Tier
- Free tier available (spins down after 15 min inactivity)
- Paid: $7/month (always-on)

---

## 📋 Step 3: Deploy Frontend (Vercel)

### Prerequisites
- Vercel account (https://vercel.com)
- GitHub repository with your code

### Steps

1. **Update Frontend API URL**:
   ```bash
   cd frontend
   ```

   Edit `next.config.js`:
   ```javascript
   /** @type {import('next').NextConfig} */
   const nextConfig = {
     reactStrictMode: true,
     env: {
       NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL || 'https://your-backend.up.railway.app',
     },
   }

   module.exports = nextConfig
   ```

2. **Deploy to Vercel**:
   - Go to https://vercel.com/new
   - Import your GitHub repository
   - Vercel auto-detects Next.js

3. **Configure Project**:
   - Framework Preset: `Next.js`
   - Root Directory: `frontend`
   - Build Command: `npm run build` (auto-detected)
   - Output Directory: `.next` (auto-detected)

4. **Add Environment Variable**:
   - In Vercel dashboard > Settings > Environment Variables
   - Add:
     ```
     NEXT_PUBLIC_API_URL=https://your-backend.up.railway.app
     ```
   - ⚠️ **No trailing slash!**

5. **Deploy**:
   - Click "Deploy"
   - Wait 2-3 minutes
   - You'll get: `https://your-app.vercel.app`

6. **Enable CORS on Backend**:
   - Update `backend/app/main.py`:
   ```python
   app.add_middleware(
       CORSMiddleware,
       allow_origins=[
           "https://your-app.vercel.app",  # Your Vercel domain
           "http://localhost:3000"          # Keep for local dev
       ],
       allow_credentials=True,
       allow_methods=["*"],
       allow_headers=["*"],
   )
   ```
   - Push to GitHub (Railway/Render will auto-redeploy)

---

## 📋 Step 4: Test Deployment

### 1. Test Backend Health
```bash
curl https://your-backend.up.railway.app/health
```

Expected response:
```json
{
  "status": "healthy",
  "app_name": "LinkedIn ICP Matching System",
  "version": "1.0.0"
}
```

### 2. Test Backend API Docs
Visit: `https://your-backend.up.railway.app/docs`

You should see Swagger UI with all endpoints.

### 3. Test Frontend
Visit: `https://your-app.vercel.app`

You should see the dashboard with statistics.

### 4. Test Full Flow
1. Upload a test LinkedIn CSV
2. Check backend logs in Railway/Render dashboard
3. Verify data appears in Neo4j AuraDB (via Neo4j Bloom browser)
4. Check prospects leaderboard loads

---

## 🔧 Local Development (No Docker)

If you want to develop locally without Docker:

### Option 1: Use Cloud Databases Directly
```bash
# Backend
cd backend
cp .env.example .env

# Edit .env with your cloud database credentials
NEO4J_URI=neo4j+s://xxxxx.databases.neo4j.io
POSTGRES_HOST=aws-0-us-east-1.pooler.supabase.com
# ... etc

pip install -r requirements.txt
uvicorn app.main:app --reload

# Frontend
cd frontend
cp .env.local.example .env.local

# Edit .env.local
NEXT_PUBLIC_API_URL=http://localhost:8000

npm install
npm run dev
```

### Option 2: Use Docker for Local Dev Only
```bash
# Use Docker Compose for local databases
docker-compose up -d neo4j postgres

# Connect to local databases
NEO4J_URI=bolt://localhost:7687
POSTGRES_HOST=localhost

# When deploying, switch to cloud database credentials
```

---

## 💰 Cost Breakdown

### Free Tier (Sufficient for MVP)
- **Vercel Frontend**: Free (100GB bandwidth, unlimited requests)
- **Railway Backend**: $5 credit/month (renews monthly)
- **Neo4j AuraDB**: Free (50K nodes, 4GB storage)
- **Supabase PostgreSQL**: Free (500MB database, 2GB bandwidth)
- **OpenAI API**: Pay-as-you-go (~$0.60 per 10K profiles)

**Total Monthly Cost**: **$0-5** for light usage

### Production Scale (10K-100K profiles)
- **Vercel**: $20/month (Pro plan - optional)
- **Railway**: $10-20/month (actual usage)
- **Neo4j AuraDB**: $65/month (Professional - 200K nodes)
- **Supabase**: $25/month (Pro plan)
- **OpenAI**: $5-10/month (for enrichment)

**Total Monthly Cost**: **$100-140** for production scale

---

## 🐛 Troubleshooting

### Backend Won't Connect to Neo4j
```bash
# Check Neo4j AuraDB status
# In Neo4j console: https://console.neo4j.io

# Verify URI format (must use neo4j+s://)
NEO4J_URI=neo4j+s://xxxxx.databases.neo4j.io  ✅
NEO4J_URI=bolt://xxxxx.databases.neo4j.io      ❌
```

### CORS Errors on Frontend
```bash
# Update backend/app/main.py
allow_origins=[
    "https://your-actual-vercel-domain.vercel.app",  # ✅
    "https://*.vercel.app",                           # ❌ (wildcards don't work)
]
```

### Railway Build Fails
```bash
# Check Railway logs
# Common issues:
# 1. Missing requirements.txt in backend/
# 2. Wrong Python version (use 3.11)
# 3. Start command path incorrect

# Fix start command:
cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

### Environment Variables Not Working
```bash
# In Railway/Render, ensure no quotes around values:
OPENAI_API_KEY=sk-abc123  ✅
OPENAI_API_KEY="sk-abc123" ❌

# In .env files, quotes are OK:
OPENAI_API_KEY="sk-abc123"  ✅
```

---

## 🔄 Continuous Deployment

### Auto-Deploy on Git Push

**Railway/Render**:
- Automatically redeploys on GitHub push to main branch
- No configuration needed

**Vercel**:
- Automatically redeploys frontend on GitHub push
- Preview deployments for PRs

**Workflow**:
```bash
# 1. Make changes locally
git add .
git commit -m "Add new feature"
git push origin main

# 2. Vercel + Railway auto-deploy (2-5 minutes)

# 3. Visit your live site
https://your-app.vercel.app
```

---

## 📚 Additional Resources

- **Neo4j AuraDB Docs**: https://neo4j.com/docs/aura/
- **Supabase Docs**: https://supabase.com/docs
- **Railway Docs**: https://docs.railway.app
- **Render Docs**: https://render.com/docs
- **Vercel Docs**: https://vercel.com/docs

---

## ✅ Deployment Checklist

- [ ] Create Neo4j AuraDB instance (save credentials!)
- [ ] Create Supabase/Neon PostgreSQL (save connection string!)
- [ ] Get OpenAI API key
- [ ] Push code to GitHub
- [ ] Deploy backend to Railway/Render (add env vars)
- [ ] Test backend health endpoint
- [ ] Deploy frontend to Vercel (add API URL env var)
- [ ] Update CORS in backend with Vercel URL
- [ ] Test full upload flow
- [ ] Set up custom domain (optional)
- [ ] Enable monitoring/logging (optional)

---

**Need Help?** Check logs in:
- Railway: Project > Deployments > View Logs
- Render: Dashboard > Logs tab
- Vercel: Deployments > Function Logs
- Neo4j: Console > Database > Logs
