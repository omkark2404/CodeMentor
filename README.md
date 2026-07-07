# CodeMentor

AI-Powered Code Analysis Using GPT-2 Transfer Learning

CodeMentor is a full-stack web application that analyzes code snippets for bugs, provides fixes, and suggests industry-standard improvements using advanced AI technology. Built with Flask (Python) backend and React frontend, it leverages Hugging Face's GPT-2 model for intelligent code analysis.

## Project Structure

```
CodeMentor/
├── backend/                  # Flask application (API, DB, analyzer)
│   ├── __pycache__/
│   ├── app.py                # Main Flask app
│   ├── auth.py               # Authentication (JWT)
│   ├── database.py           # SQLite database manager
│   ├── analyzer.py           # GPT-2 analysis logic
│   ├── static_analyzer.py    # Static analysis (linters, etc.)
│   ├── websocket.py          # WebSocket namespace
│   ├── finetune.py           # Model fine-tuning
│   ├── dataset_generator.py  # Dataset generation for fine-tuning
│   ├── requirements.txt      # Python dependencies
│   ├── Dockerfile            # Docker config
│   ├── Procfile              # Render deployment config
│   └── test_app.py           # Backend tests
├── frontend/                 # React + TypeScript + Vite + Tailwind
│   ├── dist/                 # Build output
│   ├── public/               # Public assets
│   ├── src/
│   │   ├── components/       # React components
│   │   ├── contexts/         # React contexts (Auth, Theme, Analysis)
│   │   ├── services/         # API services
│   │   ├── types/            # TypeScript types
│   │   ├── utils/            # Utility functions/constants
│   │   ├── App.tsx
│   │   ├── index.css
│   │   └── main.tsx
│   ├── .env.local            # Local environment variables
│   ├── .eslintrc.json
│   ├── index.html
│   ├── package.json
│   ├── tailwind.config.js
│   ├── tsconfig.json
│   ├── vite.config.js
│   └── vercel.json
├── .gitignore
├── codementor.db             # SQLite database (generated)
├── codementor.log            # Application log (generated)
├── start_dev.py              # Dev server startup script
└── README.md
```

## Features

- **Code Analysis**: Static analysis + AI-powered analysis using GPT-2
- **Multiple Language Support**: C, C++, C#, Python, Java, JavaScript, R, Rust
- **User Authentication**: JWT-based auth with bcrypt password hashing
- **Analysis History**: Save and retrieve past analyses
- **Feedback System**: Provide ratings and feedback on analyses
- **Metrics Dashboard**: View model performance and usage statistics
- **Real-time Analysis**: WebSocket support for progressive updates
- **Light/Dark Theme**: Toggle between light and dark themes

## Getting Started

### Prerequisites

- Python 3.10+
- Node.js 18+
- npm 8+

### Local Development

#### Option 1: Use the dev server script (Recommended)

From the root directory:

```bash
python start_dev.py
```

This script will:
- Start the Flask backend on http://localhost:5000
- Start the Vite frontend on http://localhost:5173
- Monitor both servers and handle cleanup

#### Option 2: Start services manually

##### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. (Optional) Create and activate a virtual environment:
   - **Windows**:
     ```bash
     python -m venv venv
     .\venv\Scripts\activate
     ```
   - **macOS/Linux**:
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run the backend server:
   ```bash
   python app.py
   ```

##### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. (Optional) Create a `.env.local` file in `frontend/` to set backend URL (if not using default):
   ```
   VITE_BACKEND_URL=http://localhost:5000
   ```

4. Run the development server:
   ```bash
   npm run dev
   ```

### Environment Variables

#### Backend (Optional, defaults provided)
- `SECRET_KEY`: Secret key for JWT signing (default: `dev_secret_key`)
- `ALLOWED_ORIGINS`: CORS allowed origins (default: `*`)
- `REDIS_URL`: Redis URL for rate limiting storage (default: `memory://`)
- `DEBUG`: Enable debug mode (default: `False`)

#### Frontend (Optional, defaults provided)
- `VITE_BACKEND_URL`: Backend API URL (default: `http://localhost:5000`)

## How It Works

### Code Analysis Process

1. **Code Submission**: User submits code via the web interface
2. **Static Analysis**: Backend runs static analysis tools (linters, syntax checkers, etc.)
3. **AI Analysis**: If available, GPT-2 model analyzes the code using transfer learning
4. **Results Merging**: Combines static and AI analysis results
5. **Storage & Response**: Saves analysis to database and returns results to frontend

### AI Model Details

- **Model**: GPT-2 (pre-trained on diverse text data)
- **Transfer Learning**: Fine-tunable for code analysis tasks (see `backend/finetune.py`)
- **Static Analysis Tools**:
  - Python: pylint, ast.parse
  - JavaScript: ESLint, simple heuristics
  - C/C++: clang-tidy, cpplint, compiler syntax checks
  - C#: dotnet analyzers, csc
  - Java: Checkstyle, javac lint
  - R: lintr, bracket balance check
  - Rust: cargo clippy, rustc

## API Endpoints

### Health & Status
- `GET /api/v1/health`: Comprehensive health check (DB + model)
- `GET /health`: Simple health check
- `GET /api/model-status`: Detailed model status

### Authentication
- `POST /api/v1/register`: Register a new user
- `POST /api/v1/login`: User login (returns JWT token)

### Analysis
- `POST /api/v1/analyze`: Analyze code (requires auth)
- `GET /api/v1/history`: Get user's analysis history (requires auth, paginated)
- `POST /api/v1/feedback`: Submit feedback on an analysis (requires auth)
- `GET /api/v1/metrics`: Get model metrics

## Deployment

### Backend (Render)
- Use the `backend/Dockerfile` or `Procfile` for Render deployment
- Set environment variables in Render dashboard

### Frontend (Vercel)
- Connect your repo to Vercel, it will auto-deploy
- Set `VITE_BACKEND_URL` in Vercel environment variables

## License

MIT License - see LICENSE file for details (if applicable)

## Acknowledgments

- Hugging Face for transformers library
- Flask & React communities
- Tailwind CSS
- Render & Vercel for hosting
