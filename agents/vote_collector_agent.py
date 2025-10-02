"""
Vote Collector Agent for E-Voting System
Handles vote submission, validation, and secure storage
"""
from crewai import Agent, Task, Crew
from utils.firebase_client import FirebaseClient
from utils.email_service import EmailService
from utils.security_utils import SecurityUtils
from config import Config
import google.generativeai as genai
from datetime import datetime
import logging
import json
import hashlib

class VoteCollectorAgent:
    """Agent responsible for collecting, validating, and storing votes"""
    
    def __init__(self):
        self.firebase_client = FirebaseClient()
        self.email_service = EmailService()
        self.security_utils = SecurityUtils()
        
        # Configure Google AI
        genai.configure(api_key=Config.GOOGLE_AI_API_KEY)
        self.model = genai.GenerativeModel('models/gemini-2.5-flash')
        
        # Initialize CrewAI agent
        self.agent = Agent(
            role='Vote Collection Specialist',
            goal='Collect, validate, and securely store votes from voters',
            backstory="""You are an expert in vote collection and validation. 
            You ensure that votes are legitimate, prevent duplicate voting, 
            and maintain the integrity of the voting process.""",
            verbose=True,
            allow_delegation=False
        )
    
    def submit_vote(self, ballot_token: str, vote_data: dict) -> dict:
        """
        Submit a vote using a ballot token
        
        Args:
            ballot_token: The unique token from the ballot link
            vote_data: Dictionary containing vote responses
                - answers: list of dicts with 'question_id' and 'selected_option'
                - voter_notes: str (optional)
        
        Returns:
            dict: Vote submission result
        """
        try:
            # Validate ballot token
            ballot_validation = self._validate_ballot_token(ballot_token)
            if not ballot_validation['valid']:
                return {
                    'success': False,
                    'message': ballot_validation['message'],
                    'vote_id': None
                }
            
            ballot = ballot_validation['ballot']
            
            # Check if already voted
            if ballot.get('voted', False):
                return {
                    'success': False,
                    'message': 'This ballot has already been used to vote',
                    'vote_id': None
                }
            
            # Validate vote data
            vote_validation = self._validate_vote_data(ballot, vote_data)
            if not vote_validation['valid']:
                return {
                    'success': False,
                    'message': vote_validation['message'],
                    'vote_id': None
                }
            
            # Get election details
            election = self._get_election_by_id(ballot['election_id'])
            if not election:
                return {
                    'success': False,
                    'message': 'Election not found',
                    'vote_id': None
                }
            
            # Check if election is still active
            if not self._is_election_active(election):
                return {
                    'success': False,
                    'message': 'Election is no longer active',
                    'vote_id': None
                }
            
            # Generate vote ID and prepare vote record
            vote_id = self.security_utils.generate_voter_id()
            
            # Create vote hash for integrity
            vote_hash = self._create_vote_hash(vote_data, ballot_token)
            
            vote_record = {
                'vote_id': vote_id,
                'election_id': ballot['election_id'],
                'voter_id': ballot['voter_id'],
                'voter_email': ballot['voter_email'],
                'voter_name': ballot['voter_name'],
                'ballot_token': ballot_token,
                'vote_data': vote_data,
                'vote_hash': vote_hash,
                'submitted_at': datetime.now().isoformat(),
                'ip_address': vote_data.get('ip_address', 'unknown'),
                'user_agent': vote_data.get('user_agent', 'unknown'),
                'status': 'submitted'
            }
            
            # Store vote in Firebase
            vote_doc_id = self.firebase_client.add_document(
                Config.VOTES_COLLECTION,
                vote_record
            )
            
            # Update ballot to mark as voted
            self._update_ballot_voted(ballot_token, vote_id)
            
            # Update election vote count
            self._update_election_vote_count(ballot['election_id'])
            
            # Send vote confirmation email
            email_sent = self.email_service.send_vote_confirmation(
                ballot['voter_email'],
                ballot['voter_name'],
                election['title']
            )
            
            if not email_sent:
                logging.warning(f"Failed to send vote confirmation email to {ballot['voter_email']}")
            
            return {
                'success': True,
                'message': 'Vote submitted successfully',
                'vote_id': vote_id,
                'election_title': election['title'],
                'email_sent': email_sent
            }
            
        except Exception as e:
            logging.error(f"Error submitting vote: {e}")
            return {
                'success': False,
                'message': f'Vote submission failed: {str(e)}',
                'vote_id': None
            }
    
    def _validate_ballot_token(self, ballot_token: str) -> dict:
        """Validate ballot token and retrieve ballot information"""
        try:
            if not self.security_utils.is_token_valid(ballot_token):
                return {
                    'valid': False,
                    'message': 'Invalid ballot token format',
                    'ballot': None
                }
            
            # Find ballot by token
            ballots = self.firebase_client.query_collection(
                Config.BALLOTS_COLLECTION,
                'ballot_token',
                '==',
                ballot_token
            )
            
            if not ballots:
                return {
                    'valid': False,
                    'message': 'Ballot token not found',
                    'ballot': None
                }
            
            ballot = ballots[0]
            
            # Check ballot status
            if ballot.get('status') != 'sent':
                return {
                    'valid': False,
                    'message': 'Ballot is not active',
                    'ballot': None
                }
            
            return {
                'valid': True,
                'message': 'Ballot token is valid',
                'ballot': ballot
            }
            
        except Exception as e:
            logging.error(f"Error validating ballot token: {e}")
            return {
                'valid': False,
                'message': f'Token validation error: {str(e)}',
                'ballot': None
            }
    
    def _validate_vote_data(self, ballot: dict, vote_data: dict) -> dict:
        """Validate vote data against election questions"""
        try:
            # Get election questions
            election = self._get_election_by_id(ballot['election_id'])
            if not election:
                return {
                    'valid': False,
                    'message': 'Election not found'
                }
            
            questions = election.get('questions', [])
            answers = vote_data.get('answers', [])
            
            # Check if all questions are answered
            if len(answers) != len(questions):
                return {
                    'valid': False,
                    'message': f'Expected {len(questions)} answers, got {len(answers)}'
                }
            
            # Validate each answer
            for i, (question, answer) in enumerate(zip(questions, answers)):
                if not answer.get('selected_option'):
                    return {
                        'valid': False,
                        'message': f'Answer {i+1} is incomplete - missing selected_option'
                    }
                
                # Check if selected option is valid
                if answer['selected_option'] not in question['options']:
                    return {
                        'valid': False,
                        'message': f'Invalid option selected for question {i+1}'
                    }
            
            return {
                'valid': True,
                'message': 'Vote data is valid'
            }
            
        except Exception as e:
            logging.error(f"Error validating vote data: {e}")
            return {
                'valid': False,
                'message': f'Vote validation error: {str(e)}'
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
    
    def _is_election_active(self, election: dict) -> bool:
        """Check if election is currently active"""
        try:
            from datetime import datetime, timezone
            
            start_time = datetime.fromisoformat(election['start_time'])
            end_time = datetime.fromisoformat(election['end_time'])
            
            # Handle timezone-aware vs timezone-naive datetime comparison
            if start_time.tzinfo is not None:
                # If start_time has timezone info, use UTC now
                now = datetime.now(timezone.utc)
            else:
                # If start_time is timezone-naive, use local now
                now = datetime.now()
            
            is_active = start_time <= now <= end_time
            logging.info(f"Election status check: start={start_time}, end={end_time}, now={now}, active={is_active}")
            
            return is_active
            
        except Exception as e:
            logging.error(f"Error checking election status: {e}")
            return False
    
    def _create_vote_hash(self, vote_data: dict, ballot_token: str) -> str:
        """Create a hash for vote integrity verification"""
        try:
            # Create a string representation of the vote
            vote_string = json.dumps(vote_data, sort_keys=True) + ballot_token
            return hashlib.sha256(vote_string.encode()).hexdigest()
            
        except Exception as e:
            logging.error(f"Error creating vote hash: {e}")
            return ""
    
    def _update_ballot_voted(self, ballot_token: str, vote_id: str) -> bool:
        """Update ballot to mark as voted"""
        try:
            ballots = self.firebase_client.query_collection(
                Config.BALLOTS_COLLECTION,
                'ballot_token',
                '==',
                ballot_token
            )
            
            if ballots:
                ballot = ballots[0]
                ballot_doc_id = ballot.get('firestore_id') or ballot.get('id')
                
                return self.firebase_client.update_document(
                    Config.BALLOTS_COLLECTION,
                    ballot_doc_id,
                    {
                        'voted': True,
                        'vote_id': vote_id,
                        'voted_at': datetime.now().isoformat()
                    }
                )
            
            return False
            
        except Exception as e:
            logging.error(f"Error updating ballot: {e}")
            return False
    
    def _update_election_vote_count(self, election_id: str) -> bool:
        """Update election vote count"""
        try:
            elections = self.firebase_client.query_collection(
                Config.ELECTIONS_COLLECTION,
                'election_id',
                '==',
                election_id
            )
            
            if elections:
                election = elections[0]
                election_doc_id = election.get('firestore_id') or election.get('id')
                
                # Count total votes for this election
                votes = self.firebase_client.query_collection(
                    Config.VOTES_COLLECTION,
                    'election_id',
                    '==',
                    election_id
                )
                
                return self.firebase_client.update_document(
                    Config.ELECTIONS_COLLECTION,
                    election_doc_id,
                    {
                        'votes_cast': len(votes),
                        'last_vote_at': datetime.now().isoformat()
                    }
                )
            
            return False
            
        except Exception as e:
            logging.error(f"Error updating election vote count: {e}")
            return False
    
    def get_vote_by_id(self, vote_id: str) -> dict:
        """Get vote by ID (for verification purposes)"""
        try:
            votes = self.firebase_client.query_collection(
                Config.VOTES_COLLECTION,
                'vote_id',
                '==',
                vote_id
            )
            
            if votes:
                return votes[0]
            return None
            
        except Exception as e:
            logging.error(f"Error getting vote: {e}")
            return None
    
    def get_election_votes(self, election_id: str) -> list:
        """Get all votes for an election"""
        try:
            return self.firebase_client.query_collection(
                Config.VOTES_COLLECTION,
                'election_id',
                '==',
                election_id
            )
        except Exception as e:
            logging.error(f"Error getting election votes: {e}")
            return []
    
    def verify_vote_integrity(self, vote_id: str) -> dict:
        """Verify vote integrity using hash"""
        try:
            vote = self.get_vote_by_id(vote_id)
            if not vote:
                return {
                    'valid': False,
                    'message': 'Vote not found'
                }
            
            # Recreate hash and compare
            original_hash = vote['vote_hash']
            recreated_hash = self._create_vote_hash(vote['vote_data'], vote['ballot_token'])
            
            if original_hash == recreated_hash:
                return {
                    'valid': True,
                    'message': 'Vote integrity verified'
                }
            else:
                return {
                    'valid': False,
                    'message': 'Vote integrity check failed'
                }
                
        except Exception as e:
            logging.error(f"Error verifying vote integrity: {e}")
            return {
                'valid': False,
                'message': f'Integrity check error: {str(e)}'
            }
