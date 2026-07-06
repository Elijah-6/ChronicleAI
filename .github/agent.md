# ChronicleAI: AI Showrunner Agent

ChronicleAI is an autonomous short-drama creation pipeline for the Qwen Cloud Global AI Hackathon.

## Technical Stack

- **Language**: Python 3.12+
- **Package Manager**: `uv`
- **Backend**: FastAPI
- **Database**: PostgreSQL (via SQLAlchemy/Alembic)
- **Frontend**: React + Tailwind CSS
- **AI Integration**: Qwen Cloud SDK (DashScope), Wan/HappyHorse for Video Gen
- **Deployment**: Alibaba Cloud ECS (Ubuntu 22.04 LTS)

## Folder Structure

/
├── .github/          # AI Agent instructions
├── src/
│   ├── backend/      # FastAPI application
│   │   ├── api/      # Routes and Endpoints
│   │   ├── core/     # Config, DB, and AI Clients
│   │   ├── models/   # Database ORM models
│   │   └── services/ # Agent logic (Narrative, Video, Assembly)
│   ├── frontend/     # React + Tailwind application
│   └── scripts/      # Deployment and utility scripts
├── tests/
├── pyproject.toml    # Managed by uv
└── README.md
