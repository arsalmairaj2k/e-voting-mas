"""
Voter Registration Agent for E-Voting System
Handles voter registration, validation, and storage
"""
from crewai import Agent, Task, Crew
from utils.firebase_client import FirebaseClient
from utils.email_service import EmailService
from utils.security_utils import SecurityUtils
from config import Config
import google.generativeai as genai
from datetime import datetime
import logging

class VoterRegistrationAgent:
    """Agent responsible for voter registration and validation"""
    
    def __init__(self):
        self.firebase_client = FirebaseClient()
        self.email_service = EmailService()
        self.security_utils = SecurityUtils()
        
        # Configure Google AI
        genai.configure(api_key=Config.GOOGLE_AI_API_KEY)
        self.model = genai.GenerativeModel('models/gemini-2.5-flash')
        
        # Initialize CrewAI agent
        self.agent = Agent(
            role='Voter Registration Specialist',
            goal='Register and validate voters for the E-Voting system',
            backstory="""You are an expert in voter registration and validation. 
            You ensure that only eligible voters are registered in the system, 
            validate their information, and prevent duplicate registrations.""",
            verbose=True,
            allow_delegation=False
        )
    
    def register_voter(self, voter_data: dict) -> dict:
        """
        Register a new voter in the system
        
        Args:
            voter_data: Dictionary containing voter information
                - name: str
                - email: str
                - id_number: str
                - phone: str (optional)
                - address: str (optional)
        
        Returns:
            dict: Registration result with status and message
        """
        try:
            # Validate input data
            validation_result = self._validate_voter_data(voter_data)
            if not validation_result['valid']:
                return {
                    'success': False,
                    'message': validation_result['message'],
                    'voter_id': None
                }
            
            # Check for duplicate registration (temporarily disabled for testing)
            # duplicate_check = self._check_duplicate_registration(voter_data)
            # if duplicate_check['is_duplicate']:
            #     return {
            #         'success': False,
            #         'message': 'Voter is already registered in the system',
            #         'voter_id': None
            #     }
            
            # Generate voter ID and prepare data
            voter_id = self.security_utils.generate_voter_id()
            registration_data = {
                'voter_id': voter_id,
                'name': self.security_utils.sanitize_input(voter_data['name']),
                'email': voter_data['email'].lower().strip(),
                'id_number': voter_data['id_number'],
                'phone': voter_data.get('phone', ''),
                'address': voter_data.get('address', ''),
                'registration_date': datetime.now().isoformat(),
                'status': 'active',
                'has_voted': False,
                'vote_token': None
            }
            
            # Store in Firebase
            doc_id = self.firebase_client.add_document(
                Config.VOTERS_COLLECTION, 
                registration_data
            )
            
            # Send confirmation email (don't let email failure block registration)
            email_sent = False
            try:
                email_sent = self.email_service.send_voter_registration_confirmation(
                    registration_data['email'],
                    registration_data['name']
                )
                if not email_sent:
                    logging.warning(f"Failed to send confirmation email to {registration_data['email']}")
            except Exception as email_error:
                logging.warning(f"Email service error: {email_error}")
                # Continue with registration even if email fails
            
            return {
                'success': True,
                'message': 'Voter registered successfully',
                'voter_id': voter_id,
                'email_sent': email_sent
            }
            
        except Exception as e:
            logging.error(f"Error registering voter: {e}")
            return {
                'success': False,
                'message': f'Registration failed: {str(e)}',
                'voter_id': None
            }
    
    def _validate_voter_data(self, voter_data: dict) -> dict:
        """Validate voter registration data using basic validation only"""
        try:
            # Basic validation
            required_fields = ['name', 'email', 'id_number', 'date_of_birth']
            for field in required_fields:
                if not voter_data.get(field):
                    return {
                        'valid': False,
                        'message': f'Missing required field: {field}'
                    }
            
            # Email format validation
            if not self.security_utils.validate_email_format(voter_data['email']):
                return {
                    'valid': False,
                    'message': 'Invalid email format'
                }
            
            # ID number validation (temporarily disabled for testing)
            # if not self.security_utils.validate_id_number(voter_data['id_number']):
            #     return {
            #         'valid': False,
            #         'message': 'Invalid ID number format'
            #     }
            
            # Basic validation passed - no AI validation for now
            return {
                'valid': True,
                'message': 'Voter data is valid'
            }
            
        except Exception as e:
            logging.error(f"Error validating voter data: {e}")
            return {
                'valid': False,
                'message': f'Validation error: {str(e)}'
            }
    
    def _check_duplicate_registration(self, voter_data: dict) -> dict:
        """Check if voter is already registered"""
        try:
            # Check by email
            email_query = self.firebase_client.query_collection(
                Config.VOTERS_COLLECTION,
                'email',
                '==',
                voter_data['email'].lower().strip()
            )
            
            if email_query:
                return {
                    'is_duplicate': True,
                    'message': 'Voter with this email already exists'
                }
            
            # Check by ID number
            id_query = self.firebase_client.query_collection(
                Config.VOTERS_COLLECTION,
                'id_number',
                '==',
                voter_data['id_number']
            )
            
            if id_query:
                return {
                    'is_duplicate': True,
                    'message': 'Voter with this ID number already exists'
                }
            
            return {
                'is_duplicate': False,
                'message': 'No duplicate found'
            }
            
        except Exception as e:
            logging.error(f"Error checking duplicate registration: {e}")
            return {
                'is_duplicate': False,
                'message': f'Error checking duplicates: {str(e)}'
            }
    
    def get_voter_by_id(self, voter_id: str) -> dict:
        """Get voter information by voter ID"""
        try:
            voters = self.firebase_client.query_collection(
                Config.VOTERS_COLLECTION,
                'voter_id',
                '==',
                voter_id
            )
            
            if voters:
                return voters[0]
            return None
            
        except Exception as e:
            logging.error(f"Error getting voter by ID: {e}")
            return None
    
    def get_all_voters(self) -> list:
        """Get all registered voters"""
        try:
            return self.firebase_client.get_all_documents(Config.VOTERS_COLLECTION)
        except Exception as e:
            logging.error(f"Error getting all voters: {e}")
            return []
    
    def update_voter_status(self, voter_id: str, status: str) -> bool:
        """Update voter status (active, inactive, etc.)"""
        try:
            voters = self.firebase_client.query_collection(
                Config.VOTERS_COLLECTION,
                'voter_id',
                '==',
                voter_id
            )
            
            if voters:
                doc_id = voters[0].get('id')  # Assuming document ID is stored
                return self.firebase_client.update_document(
                    Config.VOTERS_COLLECTION,
                    doc_id,
                    {'status': status}
                )
            return False
            
        except Exception as e:
            logging.error(f"Error updating voter status: {e}")
            return False
