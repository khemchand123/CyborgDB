# CyborgDB Hackathon 2025 - Encrypted Vector Search Portal

🚀 **PharmaSafe-Inspired UI/UX** for the CyborgDB Hackathon - Build AI Solutions Impervious To Vector Inversion

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.8+-green.svg)
![Flask](https://img.shields.io/badge/flask-3.0.0-red.svg)

## 🎯 Overview

A cutting-edge web application featuring the **exact same UI/UX as the PharmaSafe banned_pharma project**, adapted for CyborgDB Hackathon 2025. This portal showcases encrypted vector search use cases across Healthcare, FinTech, and Open Innovation sectors.

### ✨ Key Features

- **🎨 PharmaSafe-Inspired Design**: Glassmorphism effects, animated gradients, red theme
- **🔌 Dual API Toggle**: iOS-style switch between Production (Primary) and Test (Secondary) APIs
- **🤖 Multi-Model Support**: 7 AI models including Groq Mixtral, Claude 3, GPT-4, LLaMA 3
- **📚 19 Template Use Cases**: Pre-configured queries across 3 themes
- **🎭 Theme Filtering**: Healthcare (6), FinTech (7), Open Innovation (6)
- **⚡ Real-Time Search**: Encrypted vector search with performance metrics
- **📊 Results Visualization**: Comprehensive analysis, implementation, and security details

## 🏗️ Architecture

```
cyborgDbFrontend/
├── app.py                 # Flask backend with dual API endpoints
├── index.html             # Main UI with PharmaSafe styling
├── result.html            # Results display page
├── requirements.txt       # Python dependencies
└── README.md              # This file
```

### 🔌 API Endpoints

- **Primary (Production)**: `/api/v1/cyborg-primary`
- **Secondary (Test)**: `/api/v2/cyborg-secondary`

Both endpoints accept POST requests with:
```json
{
  "prompt": "Your query here...",
  "model": "groq-mixtral-8x7b"
}
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- pip package manager

### Installation

```bash
# 1. Clone or navigate to the project directory
cd d:\cyborgDbFrontend

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the application
python app.py
```

### Access the Application

Open your browser and navigate to:
```
http://localhost:5000
```

## 🎨 UI/UX Features

### Header Section
- **Animated Gradient Background**: 20-second infinite gradient shift
- **Typewriter Effect**: Rotating taglines about CyborgDB capabilities
- **API Toggle**: iOS-style switch in top-right corner

### Model Selection
- **7 AI Models**: Groq Mixtral 8x7B (default), Claude 3 Sonnet/Opus, GPT-4 Turbo/4o, LLaMA 3 70B, Gemini Pro
- **Centered Dropdown**: Red gradient border with glassmorphism

### Search Section
- **Large Textarea**: Multi-line query input
- **🔍 Search Button**: Red gradient with hover effects
- **Template Integration**: Click any template to load pre-configured query

### Templates Section
- **19 Use Case Cards**: Organized by theme with icons and badges
- **Theme Filter Pills**: All / Healthcare / FinTech / Innovation
- **Hover Effects**: translateY(-12px) scale(1.03) with shadow
- **Security Ratings**: Visual star ratings for each use case

## 📋 Template Use Cases

### 🏥 Healthcare (6 templates)
1. **HIPAA-Compliant Medical Chatbot** - Patient record queries with encryption
2. **Clinical Decision Support** - PHI-protected recommendations
3. **Medical Literature Search** - Encrypted trial data research
4. **Symptom Checker** - Privacy-first diagnostics
5. **Insurance Claims Assistant** - Member data protection
6. **Drug Interaction Checker** - Secure medication analysis

### 💰 FinTech (7 templates)
1. **Real-Time Fraud Detection** - Sub-millisecond pattern detection
2. **Transaction Anomaly Detection** - Behavioral analysis with AML
3. **Account Takeover Prevention** - Encrypted behavioral biometrics
4. **Money Laundering Detection** - AML/KYC compliance
5. **Credit Risk Modeling** - Privacy-preserving creditworthiness
6. **KYC/AML Screening** - Identity verification without PII
7. **Payment Routing Optimization** - Transaction pattern intelligence

### 💡 Open Innovation (6 templates)
1. **Multi-tenant B2B SaaS** - Cryptographic tenant isolation
2. **Legal Tech Platform** - Attorney-client privilege protection
3. **HR/Recruiting System** - Candidate matching without PII
4. **Supply Chain Optimization** - Encrypted vendor intelligence
5. **E-commerce Recommendations** - Privacy-preserving personalization
6. **Government Intelligence** - Inter-agency secure data sharing

## 🔐 Security Features

- **End-to-end Encryption**: All vectors encrypted in use
- **Zero-knowledge Architecture**: Data never decrypted server-side
- **Multi-tenant Isolation**: Separate encryption keys per tenant
- **Compliance Ready**: HIPAA, PCI-DSS, SOC2 compatible
- **Cryptographic Audit Trails**: Full transparency

## ⚙️ Configuration

### Update API Endpoints

Edit `app.py` lines 8-9 to configure your actual CyborgDB endpoints:

```python
CYBORG_PRIMARY_API = "http://your-primary-api.com/v1/cyborg-search"
CYBORG_SECONDARY_API = "http://your-secondary-api.com/v2/cyborg-search"
```

### Mock Data

The application currently returns mock responses. Replace the `call_cyborg_api()` function in `app.py` with actual API integration:

```python
import requests

def call_cyborg_api(query, model, api_mode="primary"):
    endpoint = CYBORG_PRIMARY_API if api_mode == "primary" else CYBORG_SECONDARY_API
    
    response = requests.post(endpoint, json={
        "prompt": query,
        "model": model
    })
    
    return response.json()
```

## 📊 Performance Metrics

Expected performance characteristics:
- **Query Latency**: < 1ms for encrypted search
- **Vectors Searched**: Billion+ scale
- **Encryption Overhead**: Negligible
- **Throughput**: 10K+ queries per second

## 🛠️ Tech Stack

- **Backend**: Flask 3.0.0
- **CORS**: flask-cors 4.0.0
- **Frontend**: Pure HTML5/CSS3/JavaScript (No frameworks)
- **Fonts**: Inter (UI), Fira Code (code blocks)
- **Design**: Glassmorphism, animated gradients, CSS animations

## 🎭 Design System

### Color Palette
- **Primary Red**: #dc2626, #ef4444, #b91c1c
- **Background**: #0f172a, #1e1b4b, #312e81 (animated gradient)
- **Text**: #f1f5f9 (primary), #94a3b8 (secondary)
- **Purple Accent**: #8b5cf6, #a78bfa (FinTech theme)
- **Blue Accent**: #3b82f6, #60a5fa (Innovation theme)

### Typography
- **Font Family**: 'Inter' for UI, 'Fira Code' for code
- **Title**: 4rem (64px), weight 800
- **Subtitle**: 1.5rem (24px), weight 600
- **Body**: 1rem (16px), weight 400-600

### Effects
- **Glassmorphism**: backdrop-blur(25px) with rgba backgrounds
- **Hover Animations**: translateY(-12px) scale(1.03)
- **Gradient Shift**: 20s infinite animation
- **Typewriter**: 50ms character delay, 3s pause between phrases

## 📱 Responsive Design

- **Desktop**: 3-column grid for templates
- **Tablet**: 2-column grid
- **Mobile**: Single-column layout with adjusted spacing

## 🐛 Troubleshooting

### Port Already in Use

If port 5000 is occupied:

```bash
# Windows
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# Or change the port in app.py
app.run(debug=True, host='0.0.0.0', port=8080)
```

### Flask Not Found

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### CORS Issues

Ensure `flask-cors` is installed and enabled in `app.py`:

```python
from flask_cors import CORS
app = Flask(__name__)
CORS(app)
```

## 🤝 Contributing

This is a hackathon project template. Feel free to:
1. Fork the repository
2. Add your actual CyborgDB API integration
3. Customize templates and use cases
4. Extend with additional features

## 📄 License

MIT License - see LICENSE file for details

## 🙏 Acknowledgments

- **PharmaSafe Design**: UI/UX inspiration from banned_pharma project
- **CyborgDB Team**: Encrypted vector search technology
- **Hackathon 2025**: Innovation challenge organizers

## 📞 Support

For questions or issues:
- Create an issue in the repository
- Contact: [your-email@example.com]
- Discord: [your-discord-server]

---

**Built with ❤️ for CyborgDB Hackathon 2025**

*Build AI Solutions Impervious To Vector Inversion* 🚀
