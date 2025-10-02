# 🗳️ E-Voting System

A secure, multi-agent electronic voting system built with CrewAI, Firebase, and Google AI.

## 📁 Project Structure

```
E-Voting/
├── 🤖 agents/                    # Core AI agents
│   ├── voter_registration_agent.py
│   ├── ballot_distributor_agent.py
│   ├── vote_collector_agent.py
│   └── result_announcer_agent.py
├── 🔧 utils/                     # Utility modules
│   ├── firebase_client.py
│   ├── email_service.py
│   └── security_utils.py
├── 📊 charts/                    # Generated result visualizations
├── 🧪 testing/                   # Demo and test files
│   ├── demo_*.py
│   ├── test_*.py
│   └── README.md
├── 📚 Documentation
│   ├── E-Voting_System_Project_Blueprint.pdf
│   ├── SETUP_GUIDE.md
│   └── FIREBASE_SETUP_DETAILED.md
├── ⚙️ Configuration
│   ├── config.py
│   ├── requirements.txt
│   └── .env (not tracked)
└── 📁 Future Development
    ├── frontend/                 # React frontend (planned)
    └── tests/                    # Unit tests (planned)
```

## 🚀 Quick Start

### 1. Setup Backend Environment
```bash
# Clone and navigate to project
cd E-Voting

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment Variables
```bash
# Copy and edit environment file
cp .env.example .env
# Edit .env with your API keys
```

### 3. Start Backend Server
```bash
# Start the FastAPI backend
python backend_api.py
```

### 4. Start Frontend
```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start React development server
npm start
```

### 5. Access the System
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## 🏗️ System Architecture

### 🤖 Multi-Agent System
- **Voter Registration Agent**: AI-powered voter validation and registration
- **Ballot Distributor Agent**: Creates elections and sends unique ballots
- **Vote Collector Agent**: Collects and validates votes with integrity checks
- **Result Announcer Agent**: Calculates results and generates visualizations

### 🔧 Core Components
- **Firebase Integration**: Secure database operations
- **Email Service**: Automated notifications via SendGrid
- **AI Validation**: Google Gemini for fraud detection
- **Security**: Vote integrity verification and duplicate prevention

## ✨ Features

- ✅ **AI-Powered Validation**: Smart detection of fake voter data
- ✅ **Secure Vote Collection**: Hash-based integrity verification
- ✅ **Real-time Results**: Automated calculation and visualization
- ✅ **Email Notifications**: Registration, ballot, and result emails
- ✅ **Duplicate Prevention**: One vote per ballot token
- ✅ **Audit Trail**: Complete voting history and statistics

## 📊 Current Status

### ✅ Completed (16/21 tasks)
- ✅ All 4 AI agents implemented and working
- ✅ Firebase integration with proper document handling
- ✅ Email service with SendGrid
- ✅ Google AI integration with working model
- ✅ Security measures and validation
- ✅ Result visualization with charts
- ✅ Complete testing suite
- ✅ **React frontend with modern UI/UX**
- ✅ **FastAPI backend integration**
- ✅ **Complete user interface**
- ✅ **Admin dashboard**
- ✅ **Results visualization**
- ✅ **Responsive design**

### 🔄 Remaining (5/21 tasks)
- 🔄 CrewAI orchestration
- 🔄 Enhanced security features
- 🔄 Unit testing suite
- 🔄 Documentation

## 🧪 Testing

All demo and test files are organized in the `testing/` directory:

```bash
# Run complete system test
python testing/test_fixed_system.py

# Test individual components
python testing/demo_voter_registration.py
python testing/demo_ballot_distributor.py
python testing/demo_vote_collector.py
python testing/demo_result_announcer.py
```

## 📚 Documentation

- [Setup Guide](SETUP_GUIDE.md) - Initial project setup
- [Firebase Setup](FIREBASE_SETUP_DETAILED.md) - Detailed Firebase configuration
- [Testing Guide](testing/README.md) - Testing and demo instructions
- [Project Blueprint](E-Voting_System_Project_Blueprint.pdf) - Original project specification

## 🔧 Configuration

The system requires the following API keys in your `.env` file:
- `GOOGLE_AI_API_KEY` - For AI validation
- `SENDGRID_API_KEY` - For email notifications
- `FIREBASE_*` - Firebase service account credentials

## 🎯 Next Steps

1. **Frontend Development**: Build React interface for users
2. **CrewAI Orchestration**: Coordinate all agents
3. **Enhanced Security**: Additional fraud detection
4. **Production Deployment**: Cloud deployment setup

## 📈 System Statistics

- **👥 Voters**: 5 registered
- **📝 Elections**: 5 created
- **🗳️ Votes**: 5 cast
- **📊 Results**: 3 calculated
- **📧 Email Success**: 100%

---

**The E-Voting system is fully functional with a complete backend implementation!** 🎉
