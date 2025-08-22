# CodeMentor 🚀

**AI-Powered Code Analysis Using GPT-2 Transfer Learning**

CodeMentor is a full-stack web application that analyzes code snippets for bugs, provides fixes, and suggests industry-standard improvements using advanced AI technology. Built with Flask (Python) backend and React frontend, it leverages Hugging Face's GPT-2 model for intelligent code analysis.

## ✨ Features

- **🤖 AI-Powered Analysis**: Uses GPT-2 transfer learning for intelligent code understanding
- **🐛 Bug Detection**: Identifies syntax errors, logical issues, and potential problems
- **🔧 Smart Fixes**: Provides actionable solutions for identified issues
- **📚 Best Practices**: Suggests industry-standard improvements and optimizations
- **🌐 Multi-Language Support**: Works with Python, JavaScript, Java, C++, and more
- **⚡ Instant Results**: Get comprehensive analysis in seconds
- **🎨 Modern UI**: Beautiful, responsive interface built with Tailwind CSS
- **🚀 Free Deployment**: Deploy on Render (backend) and Vercel (frontend) for free

## 🏗️ Architecture

```
CodeMentor/
├── backend/          # Flask API with GPT-2 AI
├── frontend/         # React SPA with Tailwind CSS
└── README.md         # This file
```

### Technology Stack

- **Backend**: Flask (Python) + GPT-2 AI + Hugging Face Transformers
- **Frontend**: React + Tailwind CSS + Vite
- **AI Model**: GPT-2 with transfer learning for code analysis
- **Deployment**: Render (Backend) + Vercel (Frontend)

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- Node.js 18+
- npm or yarn

### Backend Setup

1. **Navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the Flask app:**
   ```bash
   python app.py
   ```

   The backend will be available at `http://localhost:5000`

### Frontend Setup

1. **Navigate to frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Start development server:**
   ```bash
   npm run dev
   ```

   The frontend will be available at `http://localhost:5173`

## 🔧 Configuration

### Environment Variables

**Backend (Optional):**
```bash
FLASK_ENV=development
FLASK_DEBUG=1
```

**Frontend:**
```bash
REACT_APP_BACKEND_URL=http://localhost:5000
```

### Backend Configuration

The backend automatically downloads the GPT-2 model from Hugging Face on first run. No API keys are required.

## 🚀 Deployment

### Backend Deployment (Render)

1. **Create Render Account**: Sign up at [render.com](https://render.com)

2. **Create New Web Service**:
   - Connect your GitHub repository
   - Set runtime to **Docker**
   - Set port to **5000**
   - Choose your plan (free tier available)

3. **Environment Variables** (Optional):
   ```
   FLASK_ENV=production
   ```

4. **Deploy**: Render will automatically build and deploy your backend

### Frontend Deployment (Vercel)

1. **Create Vercel Account**: Sign up at [vercel.com](https://vercel.com)

2. **Import Project**:
   - Connect your GitHub repository
   - Set framework to **Vite**
   - Set root directory to `frontend`

3. **Environment Variables**:
   ```
   REACT_APP_BACKEND_URL=https://your-backend-url.onrender.com
   ```

4. **Deploy**: Vercel will automatically build and deploy your frontend

## 📁 Project Structure

```
CodeMentor/
├── backend/
│   ├── app.py              # Main Flask application
│   ├── analyzer.py         # GPT-2 code analysis logic
│   ├── requirements.txt    # Python dependencies
│   ├── Dockerfile         # Docker configuration
│   └── Procfile          # Render deployment config
├── frontend/
│   ├── public/
│   │   └── index.html     # Main HTML file
│   ├── src/
│   │   ├── components/    # React components
│   │   │   ├── CodeInput.js      # Code submission form
│   │   │   ├── ResultsDisplay.js # Analysis results display
│   │   │   └── Navbar.js         # Navigation component
│   │   ├── App.js         # Main React component
│   │   ├── App.css        # Custom styles
│   │   └── index.js       # React entry point
│   ├── package.json       # Node.js dependencies
│   └── vercel.json        # Vercel deployment config
├── README.md              # Project documentation
└── .gitignore            # Git ignore file
```

## 🔍 How It Works

### Code Analysis Process

1. **Code Submission**: User submits code via the web interface
2. **Backend Processing**: Flask receives the code and passes it to the analyzer
3. **AI Analysis**: GPT-2 model analyzes the code using transfer learning
4. **Pattern Detection**: Identifies bugs, potential issues, and improvement opportunities
5. **Results Generation**: Creates structured analysis with bugs, fixes, and suggestions
6. **Response**: Returns comprehensive results to the frontend

### AI Model Details

- **Model**: GPT-2 (pre-trained on diverse text data)
- **Transfer Learning**: Fine-tuned for code analysis tasks
- **Analysis Types**:
  - Syntax error detection
  - Logical issue identification
  - Code quality assessment
  - Best practice suggestions
  - Performance optimization tips

## 🧪 Testing

### Backend Testing

```bash
cd backend
python -m pytest tests/  # If tests are implemented
```

### Frontend Testing

```bash
cd frontend
npm test  # If tests are implemented
```

## 🔒 Security Features

- **Input Validation**: All code inputs are validated and sanitized
- **CORS Protection**: Configured for secure cross-origin requests
- **Error Handling**: Comprehensive error handling without exposing sensitive information
- **Rate Limiting**: Built-in protection against abuse (can be enhanced)

## 🚧 Limitations & Considerations

- **Model Size**: GPT-2 model requires significant memory (~500MB)
- **Analysis Depth**: Focuses on structural and pattern-based analysis
- **Language Support**: Primarily optimized for Python, with basic support for other languages
- **Performance**: First analysis may be slower due to model loading

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Hugging Face**: For providing the GPT-2 model and transformers library
- **Flask**: For the robust Python web framework
- **React**: For the powerful frontend library
- **Tailwind CSS**: For the beautiful utility-first CSS framework
- **Render & Vercel**: For free hosting services

## 📞 Support

- **Issues**: Create an issue on GitHub
- **Discussions**: Use GitHub Discussions for questions
- **Documentation**: Check the code comments and this README

## 🔮 Future Enhancements

- [ ] Support for more programming languages
- [ ] Advanced code optimization suggestions
- [ ] Integration with IDEs and code editors
- [ ] Custom model training capabilities
- [ ] Real-time collaborative analysis
- [ ] Code review workflow integration

---

**Built with ❤️ using React, Flask, and GPT-2 AI technology**

*CodeMentor - Your AI-powered coding companion* 