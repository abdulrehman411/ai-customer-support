# AI Customer Support Inbox

An end-to-end intelligent support automation system designed for modern customer service teams. This application transforms historical support data (FAQs, help documentation, previous support tickets) into a self-learning, context-aware support assistant capable of triaging, analyzing, and responding to customer inquiries with high accuracy.

## Features

- **Unified Knowledge Ingestion**: Upload and synchronize historical support content (CSV, PDF, DOCX, Markdown, HTML)
- **Smart Inbox Interface**: Clean web dashboard for email triage and analysis
- **Intelligent Email Triage**: Automatic intent classification, priority scoring, and sentiment analysis
- **RAG-Based Evidence Retrieval**: Retrieves relevant knowledge base content with citations for context
- **Draft Reply Generation**: AI-generated responses with tone control and confidence scoring
- **Email Integration**: Send generated replies directly via SMTP to customer email addresses
- **Human Review Controls**: Inline editing, export options, and approval workflows
- **Export Capabilities**: Download replies in Markdown, HTML, or JSON format

## Tech Stack

- **Backend**: FastAPI (Python) with comprehensive REST API endpoints
- **Frontend**: Next.js 16 (React 19.2.0 + TypeScript) with Tailwind CSS v4
- **Vector Database**: ChromaDB for semantic search and similarity matching
- **Language Model**: Groq API integration (llama-3.1-70b-versatile) for fast inference
- **Embeddings**: Local sentence-transformers (all-MiniLM-L6-v2) for self-hosted embeddings without API calls

## Prerequisites

- Docker and Docker Compose
- Node.js 18+ (for local frontend development)
- Python 3.11+ (for local backend development)
- Groq API key (get from https://console.groq.com/keys)

## Quick Start

### 1. Clone and Setup

```bash
cd AI-Customer-Support
cp .env.example .env
```

### 2. Configure Environment Variables

Edit `.env` and configure your API keys and secrets:

```env
GROQ_API_KEY=your_groq_api_key_here
JWT_SECRET_KEY=generate_with_openssl_rand_hex_32  # Run: openssl rand -hex 32
```

**Note**: For SMTP and email configuration, see **EMAIL_SETUP.md**. Additional configuration options are available in **SETUP.md**.

### 3. Start with Docker Compose

```bash
docker compose build --no-cache
docker compose up -d
```

This command will start:
- ChromaDB on port 8000
- Backend API on port 8001
- Frontend on port 3000

### 4. Access the Application

- Frontend: http://localhost:3000
- Backend API: http://localhost:8001
- API Docs: http://localhost:8001/docs

### 5. Verify Installation

```bash
curl http://localhost:8001/health
curl http://localhost:3000
```

## Documentation

- **SETUP.md** - Complete setup, deployment, and troubleshooting guide
- **EMAIL_SETUP.md** - Email configuration (SMTP, Gmail, Outlook, etc.)
- **README.md** - This file (project overview)

## API Endpoints

- `POST /ingest/` - Upload and ingest documents
- `POST /triage/` - Analyze and triage emails
- `POST /retrieve/` - Retrieve relevant context
- `POST /reply/` - Generate draft replies
- `POST /send-email/` - Send emails via SMTP
- `GET /export/` - Export replies in various formats
- `GET /health` - Health check
- `GET /health/llm` - LLM service status

## Usage

1. **Import Knowledge Base**: Navigate to the Data Sources tab and upload your support tickets (CSV format) and knowledge base articles (PDF, Markdown, or DOCX files)

2. **Process Incoming Emails**: Go to the Inbox tab, paste or upload an email, and click the Analyze Email button

3. **Review Analysis Results**: Examine the AI-generated analysis including intent classification, priority score, sentiment analysis, and relevant knowledge base articles

4. **Edit and Refine Response**: Review and edit the AI-generated reply, adjust tone if needed, and select your preferred action

## Configuration

See **SETUP.md** for complete configuration details including environment variables, Docker setup, logging, and troubleshooting.

## Security

This project includes comprehensive security improvements:

- **Input Validation** - Email, filename, file type, and content validation
- **Rate Limiting** - IP-based rate limiting (100 requests/minute default)
- **Security Headers** - MIME sniffing, XSS, and clickjacking prevention
- **Error Handling** - Structured logging and proper HTTP status codes
- **Authentication Framework** - JWT tokens and bcrypt password hashing
- **Secrets Management** - .env protection and secure configuration
- **Docker Security** - Non-root users, health checks, and multi-stage builds

Refer to SETUP.md for detailed security information and configuration options.

## License

MIT

## Contributing

Contributions are welcome! Please open an issue or submit a pull request.

