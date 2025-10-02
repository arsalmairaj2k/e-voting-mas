# E-Voting System Setup Guide

## 🔧 Configuration Setup

To test the voter registration agent, you need to set up the following services and create a `.env` file.

### Step 1: Create .env file

Create a `.env` file in the project root with the following content:

```env
# Google AI Studio API
GOOGLE_AI_API_KEY=your_google_ai_api_key_here

# Firebase Configuration
FIREBASE_PROJECT_ID=your_firebase_project_id
FIREBASE_PRIVATE_KEY_ID=your_private_key_id
FIREBASE_PRIVATE_KEY="-----BEGIN PRIVATE KEY-----\nyour_private_key_here\n-----END PRIVATE KEY-----\n"
FIREBASE_CLIENT_EMAIL=your_client_email@your_project.iam.gserviceaccount.com
FIREBASE_CLIENT_ID=your_client_id
FIREBASE_AUTH_URI=https://accounts.google.com/o/oauth2/auth
FIREBASE_TOKEN_URI=https://oauth2.googleapis.com/token

# SendGrid Email Service
SENDGRID_API_KEY=your_sendgrid_api_key_here
FROM_EMAIL=your_email@example.com

# Application Settings
APP_NAME=E-Voting System
DEBUG=True
SECRET_KEY=dev-secret-key-change-in-production
```

### Step 2: Get Google AI Studio API Key

1. Go to [Google AI Studio](https://aistudio.google.com/)
2. Sign in with your Google account
3. Click "Get API Key" in the left sidebar
4. Create a new API key
5. Copy the API key and replace `your_google_ai_api_key_here` in your `.env` file

### Step 3: Set up Firebase Project

1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Create a new project or select existing one
3. Go to Project Settings > Service Accounts
4. Click "Generate new private key"
5. Download the JSON file
6. Extract the following values from the JSON:
   - `project_id` → `FIREBASE_PROJECT_ID`
   - `private_key_id` → `FIREBASE_PRIVATE_KEY_ID`
   - `private_key` → `FIREBASE_PRIVATE_KEY`
   - `client_email` → `FIREBASE_CLIENT_EMAIL`
   - `client_id` → `FIREBASE_CLIENT_ID`

### Step 4: Set up SendGrid (Optional for testing)

1. Go to [SendGrid](https://sendgrid.com/)
2. Create a free account
3. Go to Settings > API Keys
4. Create a new API key
5. Copy the key and replace `your_sendgrid_api_key_here`
6. Replace `your_email@example.com` with your email

### Step 5: Test the Configuration

Run the test script to verify your configuration:

```bash
python test_config.py
```

## 🚀 Quick Test Setup (Minimal)

If you want to test just the voter registration agent without email functionality, you can use these minimal settings:

```env
# Required for AI validation
GOOGLE_AI_API_KEY=your_google_ai_api_key_here

# Required for database
FIREBASE_PROJECT_ID=your_firebase_project_id
FIREBASE_PRIVATE_KEY_ID=your_private_key_id
FIREBASE_PRIVATE_KEY="-----BEGIN PRIVATE KEY-----\nyour_private_key_here\n-----END PRIVATE KEY-----\n"
FIREBASE_CLIENT_EMAIL=your_client_email@your_project.iam.gserviceaccount.com
FIREBASE_CLIENT_ID=your_client_id

# Optional (can be dummy values for testing)
SENDGRID_API_KEY=dummy_key_for_testing
FROM_EMAIL=test@example.com

# Application Settings
APP_NAME=E-Voting System
DEBUG=True
SECRET_KEY=dev-secret-key-change-in-production
```

## 🔍 Troubleshooting

- Make sure your `.env` file is in the project root directory
- Ensure all required environment variables are set
- Check that your Firebase project has Firestore enabled
- Verify your Google AI API key has proper permissions
