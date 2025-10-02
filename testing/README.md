# Testing Directory

This directory contains all demo and test files for the E-Voting System.

## 📁 File Organization

### 🧪 Demo Files
- `demo_voter_registration.py` - Test voter registration with AI validation
- `demo_ballot_distributor.py` - Test ballot creation and distribution
- `demo_vote_collector.py` - Test vote collection and validation
- `demo_result_announcer.py` - Test result calculation and announcement
- `demo_complete_system.py` - Full system demo (with AI validation)
- `demo_complete_system_no_ai.py` - Full system demo (bypassing AI)
- `demo_complete_voting_flow.py` - Complete voting workflow demo
- `demo_firebase_only.py` - Firebase-only testing
- `demo_simple.py` - Simple registration demo

### 🔍 Test Files
- `test_config.py` - Test configuration setup
- `test_ballot_link.py` - Test ballot link generation
- `test_duplicate_vote.py` - Test duplicate vote prevention
- `test_vote_system.py` - Test complete vote system
- `test_fixed_system.py` - Test the fully fixed system
- `test_google_ai_models.py` - Test available AI models
- `test_real_voters.py` - Test with real voter data

## 🚀 How to Use

### Quick Start
```bash
# Activate virtual environment
source venv/bin/activate

# Run the complete system test
python testing/test_fixed_system.py

# Or run individual demos
python testing/demo_voter_registration.py
python testing/demo_ballot_distributor.py
python testing/demo_vote_collector.py
python testing/demo_result_announcer.py
```

### Testing Workflow
1. **Configuration Test**: `python testing/test_config.py`
2. **Individual Agent Tests**: Run each `demo_*.py` file
3. **Complete System Test**: `python testing/test_fixed_system.py`

## 📊 What Each Test Does

### Demo Files
- **Voter Registration**: Tests AI validation and voter storage
- **Ballot Distribution**: Tests election creation and email sending
- **Vote Collection**: Tests vote submission and integrity checks
- **Result Announcement**: Tests result calculation and visualization

### Test Files
- **Config Test**: Validates all environment variables
- **System Tests**: End-to-end workflow validation
- **Security Tests**: Duplicate vote prevention
- **AI Tests**: Model availability and validation

## ⚠️ Important Notes

- All demo files use sample/test data
- Some tests require valid API keys (Google AI, SendGrid, Firebase)
- Email tests will send actual emails to test addresses
- Firebase tests will create/update real database records

## 🔧 Troubleshooting

If tests fail:
1. Check your `.env` file configuration
2. Verify API keys are valid
3. Ensure Firebase is properly set up
4. Check internet connection for API calls
