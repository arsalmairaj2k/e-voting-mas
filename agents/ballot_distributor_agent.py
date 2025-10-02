"""
Ballot Distributor Agent for E-Voting System
Handles ballot creation, token generation, and distribution to voters
"""
from crewai import Agent, Task, Crew
from utils.firebase_client import FirebaseClient
from utils.email_service import EmailService
from utils.security_utils import SecurityUtils
from config import Config
import google.generativeai as genai
from datetime import datetime, timedelta
import logging
import json

class BallotDistributorAgent:
    """Agent responsible for creating and distributing ballots to voters"""
    
    def __init__(self):
        self.firebase_client = FirebaseClient()
        self.email_service = EmailService()
        self.security_utils = SecurityUtils()
        
        # Configure Google AI
        genai.configure(api_key=Config.GOOGLE_AI_API_KEY)
        self.model = genai.GenerativeModel('models/gemini-2.5-flash')
        
        # Initialize CrewAI agent
        self.agent = Agent(
            role='Ballot Distribution Specialist',
            goal='Create unique ballots and distribute them to eligible voters',
            backstory="""You are an expert in ballot creation and distribution. 
            You ensure that each voter receives a unique, secure ballot with proper 
            voting instructions and that all eligible voters are notified.""",
            verbose=True,
            allow_delegation=False
        )
    
    def create_election(self, election_data: dict) -> dict:
        """
        Create a new election with ballot questions
        
        Args:
            election_data: Dictionary containing election information
                - title: str
                - description: str
                - questions: list of dicts with 'question' and 'options'
                - start_time: datetime (optional)
                - end_time: datetime (optional)
                - eligible_voters: list of voter_ids (optional, if empty all voters)
        
        Returns:
            dict: Election creation result
        """
        try:
            # Validate election data
            validation_result = self._validate_election_data(election_data)
            if not validation_result['valid']:
                return {
                    'success': False,
                    'message': validation_result['message'],
                    'election_id': None
                }
            
            # Generate election ID
            election_id = self.security_utils.generate_voter_id()
            
            # Set default times if not provided
            start_time = election_data.get('start_time', datetime.now())
            end_time = election_data.get('end_time', datetime.now() + timedelta(hours=24))
            
            # Prepare election data
            election_record = {
                'election_id': election_id,
                'title': election_data['title'],
                'description': election_data['description'],
                'questions': election_data['questions'],
                'start_time': start_time.isoformat(),
                'end_time': end_time.isoformat(),
                'status': 'created',
                'created_at': datetime.now().isoformat(),
                'eligible_voters': election_data.get('eligible_voters', []),
                'total_voters': 0,
                'ballots_sent': 0,
                'votes_cast': 0
            }
            
            # Store election in Firebase
            doc_id = self.firebase_client.add_document(
                Config.ELECTIONS_COLLECTION,
                election_record
            )
            
            return {
                'success': True,
                'message': 'Election created successfully',
                'election_id': election_id,
                'document_id': doc_id
            }
            
        except Exception as e:
            logging.error(f"Error creating election: {e}")
            return {
                'success': False,
                'message': f'Election creation failed: {str(e)}',
                'election_id': None
            }
    
    def distribute_ballots(self, election_id: str) -> dict:
        """
        Distribute ballots to all eligible voters for an election
        
        Args:
            election_id: The ID of the election to distribute ballots for
        
        Returns:
            dict: Distribution result with statistics
        """
        try:
            # Get election details
            election = self._get_election_by_id(election_id)
            if not election:
                return {
                    'success': False,
                    'message': 'Election not found',
                    'statistics': {}
                }
            
            # Get eligible voters
            eligible_voters = self._get_eligible_voters(election)
            
            if not eligible_voters:
                return {
                    'success': False,
                    'message': 'No eligible voters found',
                    'statistics': {}
                }
            
            # Generate and send ballots
            ballots_sent = 0
            ballots_failed = 0
            ballot_links = []
            
            print(f"📧 Distributing ballots to {len(eligible_voters)} voters...")
            
            for voter in eligible_voters:
                try:
                    # Generate unique ballot token
                    ballot_token = self.security_utils.generate_vote_token()
                    
                    # Create ballot record
                    ballot_data = {
                        'election_id': election_id,
                        'voter_id': voter['voter_id'],
                        'voter_email': voter['email'],
                        'voter_name': voter['name'],
                        'ballot_token': ballot_token,
                        'ballot_link': f"http://localhost:3000/vote/{ballot_token}",
                        'created_at': datetime.now().isoformat(),
                        'status': 'sent',
                        'voted': False,
                        'vote_data': None
                    }
                    
                    # Store ballot in Firebase
                    ballot_doc_id = self.firebase_client.add_document(
                        Config.BALLOTS_COLLECTION,
                        ballot_data
                    )
                    
                    # Send ballot email
                    email_sent = self.email_service.send_ballot_email(
                        voter['email'],
                        voter['name'],
                        ballot_data['ballot_link'],
                        election['title']
                    )
                    
                    if email_sent:
                        ballots_sent += 1
                        ballot_links.append({
                            'voter_name': voter['name'],
                            'voter_email': voter['email'],
                            'ballot_link': ballot_data['ballot_link']
                        })
                        print(f"✅ Ballot sent to {voter['name']} ({voter['email']})")
                    else:
                        ballots_failed += 1
                        print(f"❌ Failed to send ballot to {voter['name']} ({voter['email']})")
                        
                        # Update ballot status to failed
                        self.firebase_client.update_document(
                            Config.BALLOTS_COLLECTION,
                            ballot_doc_id,
                            {'status': 'failed'}
                        )
                
                except Exception as e:
                    ballots_failed += 1
                    print(f"❌ Error processing ballot for {voter['name']}: {e}")
            
            # Update election statistics (find document by election_id)
            elections = self.firebase_client.query_collection(
                Config.ELECTIONS_COLLECTION,
                'election_id',
                '==',
                election_id
            )
            
            if elections:
                # Get the document ID from the query result
                election_doc = elections[0]
                election_doc_id = election_doc.get('firestore_id') or election_doc.get('id') or election_id

                self.firebase_client.update_document(
                    Config.ELECTIONS_COLLECTION,
                    election_doc_id,
                    {
                        'ballots_sent': ballots_sent,
                        'status': 'active',
                        'ballot_distribution_completed': datetime.now().isoformat()
                    }
                )
            
            return {
                'success': True,
                'message': f'Ballot distribution completed',
                'statistics': {
                    'total_voters': len(eligible_voters),
                    'ballots_sent': ballots_sent,
                    'ballots_failed': ballots_failed,
                    'success_rate': (ballots_sent / len(eligible_voters)) * 100 if eligible_voters else 0
                },
                'ballot_links': ballot_links
            }
            
        except Exception as e:
            logging.error(f"Error distributing ballots: {e}")
            return {
                'success': False,
                'message': f'Ballot distribution failed: {str(e)}',
                'statistics': {}
            }
    
    def _validate_election_data(self, election_data: dict) -> dict:
        """Validate election data"""
        try:
            required_fields = ['title', 'description', 'questions']
            for field in required_fields:
                if not election_data.get(field):
                    return {
                        'valid': False,
                        'message': f'Missing required field: {field}'
                    }
            
            # Validate questions format
            questions = election_data['questions']
            if not isinstance(questions, list) or len(questions) == 0:
                return {
                    'valid': False,
                    'message': 'Questions must be a non-empty list'
                }
            
            for i, question in enumerate(questions):
                if not question.get('question') or not question.get('options'):
                    return {
                        'valid': False,
                        'message': f'Question {i+1} must have question text and options'
                    }
                
                if not isinstance(question['options'], list) or len(question['options']) < 2:
                    return {
                        'valid': False,
                        'message': f'Question {i+1} must have at least 2 options'
                    }
            
            return {
                'valid': True,
                'message': 'Election data is valid'
            }
            
        except Exception as e:
            return {
                'valid': False,
                'message': f'Validation error: {str(e)}'
            }
    
    def _get_election_by_id(self, election_id: str) -> dict:
        """Get election by ID"""
        try:
            elections = self.firebase_client.query_collection(
                Config.ELECTIONS_COLLECTION,
                'election_id',
                '==',
                election_id
            )
            
            if elections:
                return elections[0]
            return None
            
        except Exception as e:
            logging.error(f"Error getting election: {e}")
            return None
    
    def _get_eligible_voters(self, election: dict) -> list:
        """Get list of eligible voters for an election"""
        try:
            # If specific voters are specified
            if election.get('eligible_voters'):
                eligible_voter_ids = election['eligible_voters']
                all_voters = self.firebase_client.get_all_documents(Config.VOTERS_COLLECTION)
                return [voter for voter in all_voters if voter['voter_id'] in eligible_voter_ids]
            
            # Otherwise, get all active voters
            all_voters = self.firebase_client.get_all_documents(Config.VOTERS_COLLECTION)
            return [voter for voter in all_voters if voter.get('status') == 'active']
            
        except Exception as e:
            logging.error(f"Error getting eligible voters: {e}")
            return []
    
    def get_election_status(self, election_id: str) -> dict:
        """Get current status of an election"""
        try:
            election = self._get_election_by_id(election_id)
            if not election:
                return {
                    'success': False,
                    'message': 'Election not found'
                }
            
            # Get ballot statistics
            ballots = self.firebase_client.query_collection(
                Config.BALLOTS_COLLECTION,
                'election_id',
                '==',
                election_id
            )
            
            total_ballots = len(ballots)
            voted_ballots = len([b for b in ballots if b.get('voted', False)])
            
            return {
                'success': True,
                'election': election,
                'statistics': {
                    'total_ballots': total_ballots,
                    'ballots_sent': election.get('ballots_sent', 0),
                    'votes_cast': voted_ballots,
                    'voting_rate': (voted_ballots / total_ballots * 100) if total_ballots > 0 else 0
                }
            }
            
        except Exception as e:
            logging.error(f"Error getting election status: {e}")
            return {
                'success': False,
                'message': f'Error getting election status: {str(e)}'
            }
    
    def get_all_elections(self) -> list:
        """Get all elections"""
        try:
            return self.firebase_client.get_all_documents(Config.ELECTIONS_COLLECTION)
        except Exception as e:
            logging.error(f"Error getting all elections: {e}")
            return []
