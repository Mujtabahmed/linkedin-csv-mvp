# LinkedIn Connection Graph & ICP Matching System

A complete MVP system that aggregates LinkedIn connection data from multiple team members, constructs a unified relationship graph, and identifies the best potential customers for B2B software products using AI-powered enrichment and ICP scoring.

Built for **Ember AI** - targeting engineering leaders (VPs, Directors, Managers, CTOs) at growing tech companies (Series A-C, 50-500 employees).

## 🎯 Features

- **Multi-User CSV Ingestion**: Upload LinkedIn connection exports from multiple team members
- **Entity Resolution**: Fuzzy matching to deduplicate people across uploads (handles "Jon Smith" vs "Jonathan Smith")
- **Graph Database**: Neo4j-powered relationship graph for complex queries
- **AI Enrichment**: OpenAI GPT-4o-mini parses job titles to extract seniority, function, decision-making authority
- **ICP Scoring**: Weighted algorithm scores prospects on Company Fit (40%) + Person Fit (40%) + Relationship Strength (20%)
- **Smart Search**: Filter by company, title, seniority, function, ICP tier, score range
- **Interactive UI**: Next.js frontend with prospects leaderboard, search, and upload interfaces

## 🏗️ Architecture

```
┌─────────────────────────────────────────┐
│     Frontend (Next.js)                  │
│  Upload │ Prospects │ Search            │
└─────────────────────────────────────────┘
              ↓ REST API
┌─────────────────────────────────────────┐
│     Backend (FastAPI)                   │
│  • CSV Ingestion                        │
│  • Entity Resolution (Fuzzy Match)      │
│  • AI Enrichment (OpenAI)               │
│  • ICP Scoring                          │
│  • Graph Queries                        │
└─────────────────────────────────────────┘
         ↓                    ↓
┌──────────────────┐  ┌──────────────────┐
│   Neo4j Graph    │  │   PostgreSQL     │
│ (Relationships)  │  │ (Raw Data, Cache)│
└──────────────────┘  └──────────────────┘
```

## 📋 Prerequisites

- **Docker & Docker Compose** (for Neo4j & PostgreSQL)
- **Python 3.11+**
- **Node.js 18+** and npm
- **OpenAI API Key**

## 🚀 Quick Start

### 1. Clone and Setup

```bash
cd Linkedin_CSV_MVP
```

### 2. Configure Backend

```bash
cd backend
cp .env.example .env
```

Edit `.env` and add your OpenAI API key:

```env
OPENAI_API_KEY=sk-your-actual-api-key-here
```

### 3. Start Databases with Docker Compose

```bash
# From project root
docker-compose up -d neo4j postgres
```

This starts:
- **Neo4j** at http://localhost:7474 (Bolt: 7687)
  - Username: `neo4j`
  - Password: `password123`
- **PostgreSQL** at localhost:5432
  - Database: `linkedin_icp`
  - Username: `postgres`
  - Password: `password123`

### 4. Install Backend Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 5. Run Backend Server

```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend API will be available at:
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs (Swagger UI)
- **ReDoc**: http://localhost:8000/redoc

### 6. Install Frontend Dependencies

```bash
cd frontend
npm install
```

### 7. Configure Frontend

```bash
cd frontend
cp .env.local.example .env.local
```

Edit `.env.local`:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### 8. Run Frontend

```bash
cd frontend
npm run dev
```

Frontend will be available at: http://localhost:3000

## 📖 Usage Guide

### Step 1: Export LinkedIn Connections

1. Go to LinkedIn Settings & Privacy
2. Click "Get a copy of your data"
3. Select "Connections"
4. Click "Request archive"
5. Download the CSV when ready

### Step 2: Upload CSV

1. Navigate to http://localhost:3000/upload
2. Enter your name and email
3. Select your LinkedIn CSV file
4. Click "Upload CSV"

The system will:
- Parse and validate the CSV
- Create Person and Company nodes in Neo4j
- Store raw data in PostgreSQL for audit trail
- Return upload summary

### Step 3: Run Enrichment (Automatic)

After upload, the system automatically:
1. **Enriches** person data using GPT-4o-mini:
   - Parses job titles → Seniority Level (IC, Manager, Director, VP, C-Level)
   - Extracts function (Engineering, Product, Sales, etc.)
   - Infers decision-making authority
2. **Calculates ICP Scores**:
   - Company Fit (40%): Funding stage, employee size, industry
   - Person Fit (40%): Seniority, function, decision authority
   - Relationship Strength (20%): Connection degree (1st, 2nd, 3rd)
   - Overall Score (0-100) → Tier Classification (A/B/C/D)

### Step 4: View Prospects

Navigate to http://localhost:3000/prospects to see:
- **ICP Leaderboard**: Top prospects sorted by score
- **Filters**: By tier (A/B/C/D) or minimum score
- **Details**: Name, title, company, seniority, score, tier

### Step 5: Search & Filter

Navigate to http://localhost:3000/search to:
- Search by name or title keywords
- Filter by company
- View all connections with their ICP scores

## 🔧 API Endpoints

### Upload
- `POST /api/v1/upload/` - Upload CSV file
- `GET /api/v1/upload/status/{upload_id}` - Check upload status

### Entity Resolution
- `POST /api/v1/dedupe/run` - Find duplicate persons
- `POST /api/v1/dedupe/auto-merge` - Auto-merge high-confidence duplicates (≥90%)
- `GET /api/v1/dedupe/review` - Get matches for human review (50-90%)
- `POST /api/v1/dedupe/merge` - Manually confirm a merge

### Enrichment
- `POST /api/v1/enrich/persons` - Enrich persons with LLM (parse titles)
- `POST /api/v1/enrich/companies` - Enrich company data

### ICP Scoring
- `POST /api/v1/score/calculate` - Calculate ICP scores
- `GET /api/v1/score/leaderboard` - Get top prospects (with tier/score filters)

### Search
- `GET /api/v1/search/` - Search with filters (company, seniority, function, tier, score)
- `GET /api/v1/search/persons` - Get all persons

### Graph Queries
- `POST /api/v1/graph/intro-path` - Find introduction paths to target company
- `GET /api/v1/graph/person/{id}` - Get person with connections
- `GET /api/v1/graph/company/{name}/people` - Get all people at company
- `GET /api/v1/graph/stats` - Get overall statistics

## 📊 Example ICP Scoring

**Scenario**: Staff Engineer at Google vs CTO at 5-Person Startup

**Person A: Staff Engineer at Google**
- Company Fit: 20% (company too large: 100K+ employees, public)
- Person Fit: 36% (IC, not a decision-maker)
- Relationship: 20% (1st degree)
- **Overall Score: 26.4 → Tier D**

**Person B: CTO at 5-Person Startup**
- Company Fit: 40% (company too small but tech industry)
- Person Fit: 86% (C-level, decision-maker, engineering function)
- Relationship: 20% (1st degree)
- **Overall Score: 54.4 → Tier C**

**Winner**: CTO (has decision authority, potential future customer)

## 🔐 Entity Resolution Example

**Input**:
- User A uploads: "Jon Smith, VP Eng at Acme"
- User B uploads: "Jonathan Smith, VP Engineering at Acme Corporation"

**Resolution Process**:
1. Normalize names: "jon smith" vs "jonathan smith" → 81% similar (nickname expansion)
2. Normalize companies: "acme" vs "acme" → 100% similar (suffix removal)
3. **Confidence: 0.81 × 0.6 + 1.0 × 0.4 + 0.15 (bonus) = 0.95**
4. **Decision**: Auto-merge (confidence ≥ 90%)

## 🧪 Testing

### Manual Testing Flow

1. **Upload 2 CSVs** with overlapping connections:
   ```
   # CSV 1 (Alice): Connections from Alice's network
   # CSV 2 (Bob): Connections from Bob's network (some overlap with Alice)
   ```

2. **Run Deduplication**:
   ```bash
   curl -X POST http://localhost:8000/api/v1/dedupe/run
   ```

3. **Run Enrichment**:
   ```bash
   curl -X POST http://localhost:8000/api/v1/enrich/persons \
     -H "Content-Type: application/json" \
     -d '{"limit": 100}'
   ```

4. **Calculate ICP Scores**:
   ```bash
   curl -X POST http://localhost:8000/api/v1/score/calculate \
     -H "Content-Type: application/json" \
     -d '{"limit": 100}'
   ```

5. **Get Leaderboard**:
   ```bash
   curl http://localhost:8000/api/v1/score/leaderboard?tier=A&limit=10
   ```

6. **Test Graph Query** ("Who can introduce me to someone at Google?"):
   ```bash
   curl -X POST http://localhost:8000/api/v1/graph/intro-path \
     -H "Content-Type: application/json" \
     -d '{
       "team_member_email": "alice@emberai.com",
       "target_company": "Google",
       "max_hops": 2
     }'
   ```

## 💰 Cost Estimation

**LLM Costs** (OpenAI GPT-4o-mini):
- Title parsing: ~$0.15 per 10K profiles
- ICP scoring reasoning: ~$0.45 per 10K profiles
- **Total: ~$0.60 per 10K profiles** (negligible for MVP)

**Infrastructure** (for 10K-100K profiles):
- Neo4j AuraDB Free Tier: $0 (up to 50K nodes)
- PostgreSQL (Supabase/Render): $0-25/month
- **Total: ~$0-25/month**

## 🏢 Production Considerations

### Scalability (100K+ Profiles)

1. **Neo4j Indexing**:
   - Already implemented: person_full_name, person_email, person_icp_score indexes
   - Query optimization: Always use LIMIT, avoid full table scans

2. **Batch Processing**:
   - CSV processing: 1000-row chunks
   - LLM enrichment: 50 profiles per API call
   - Batch Neo4j inserts for performance

3. **Caching**:
   - LLM responses cached in PostgreSQL (avoid reprocessing)
   - Query results cached for 5-10 minutes (optional Redis)

4. **Blocking Strategy**:
   - Entity resolution uses company-based blocking (O(n²) → O(n log n))
   - Only compares people within same company

### Security

- Add authentication (JWT tokens) for API endpoints
- Rate limiting for API calls
- Input validation and sanitization
- HTTPS in production
- Environment secrets management (AWS Secrets Manager, etc.)

### Monitoring

- Log aggregation (ELK Stack or Datadog)
- Performance monitoring (track slow Cypher queries)
- LLM cost tracking
- Error rate monitoring

## 🐛 Troubleshooting

### Neo4j Connection Failed
```bash
# Check Neo4j is running
docker ps | grep neo4j

# View logs
docker logs linkedin-icp-neo4j

# Restart Neo4j
docker-compose restart neo4j
```

### PostgreSQL Connection Failed
```bash
# Check PostgreSQL is running
docker ps | grep postgres

# Test connection
docker exec -it linkedin-icp-postgres psql -U postgres -d linkedin_icp
```

### OpenAI API Errors
- **Invalid API Key**: Check `.env` file has correct `OPENAI_API_KEY`
- **Rate Limit**: Reduce `BATCH_SIZE` in settings (default: 50)
- **Timeout**: Increase `OPENAI_MAX_TOKENS` if responses truncated

### Frontend Not Loading
```bash
# Clear Next.js cache
cd frontend
rm -rf .next
npm run dev
```

## 📝 Project Structure

```
linkedin-icp-mvp/
├── backend/
│   ├── app/
│   │   ├── api/v1/endpoints/     # API routes
│   │   ├── config/               # Settings, ICP config
│   │   ├── db/                   # Neo4j & PostgreSQL clients
│   │   ├── integrations/         # OpenAI client
│   │   ├── models/               # Pydantic models
│   │   ├── services/             # Business logic
│   │   └── utils/                # CSV parser, fuzzy matching, normalization
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── frontend/
│   ├── app/                      # Next.js pages (upload, prospects, search)
│   ├── components/               # React components
│   ├── lib/                      # API client, types
│   ├── package.json
│   └── next.config.js
├── docker-compose.yml
└── README.md
```

## 🎓 Key Design Decisions

1. **Neo4j vs NetworkX**: Neo4j for native graph queries and scalability
2. **GPT-4o-mini vs GPT-4o**: 15x cheaper, sufficient accuracy for title parsing
3. **RapidFuzz vs fuzzywuzzy**: Faster C++ implementation
4. **Blocking Strategy**: Group by company before fuzzy matching (reduce comparisons)
5. **Conservative Enrichment**: Only infer what's confidently determinable
6. **Rule-based Reasoning**: Use simple rules vs LLM for ICP score reasoning (save costs)

## 📚 Technical Highlights

- **Entity Resolution**: 95% confidence for "Jon Smith" → "Jonathan Smith" matches
- **Graph Queries**: Find introduction paths with `shortestPath()` algorithm
- **ICP Scoring**: Weighted algorithm with configurable thresholds
- **LLM Caching**: Avoid reprocessing with PostgreSQL-backed cache
- **Fuzzy Matching**: Token sort ratio + partial ratio for name similarity
- **Company Normalization**: Remove suffixes ("Inc", "Corp", "Ltd") for matching

## 🔗 Resources

- **Neo4j Browser**: http://localhost:7474
- **API Documentation**: http://localhost:8000/docs
- **Frontend**: http://localhost:3000

## 📄 License

MIT License - Built for Ember AI technical assessment

---

**Questions or Issues?** Check the API docs at http://localhost:8000/docs or review the plan file at [C:\Users\DELL\.claude\plans\humble-enchanting-crab.md](C:\Users\DELL\.claude\plans\humble-enchanting-crab.md)
