"""
Result Announcer Agent for E-Voting System
Handles vote tallying, result calculation, and result publication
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
import matplotlib.pyplot as plt
import plotly.graph_objects as go
import plotly.express as px
from collections import Counter
import pandas as pd

class ResultAnnouncerAgent:
    """Agent responsible for calculating and announcing election results"""
    
    def __init__(self):
        self.firebase_client = FirebaseClient()
        self.email_service = EmailService()
        self.security_utils = SecurityUtils()
        
        # Configure Google AI
        genai.configure(api_key=Config.GOOGLE_AI_API_KEY)
        self.model = genai.GenerativeModel('models/gemini-2.5-flash')
        
        # Initialize CrewAI agent
        self.agent = Agent(
            role='Result Announcement Specialist',
            goal='Calculate, verify, and announce election results with transparency',
            backstory="""You are an expert in election result calculation and announcement. 
            You ensure accurate vote tallying, create comprehensive result reports, 
            and maintain transparency in the electoral process.""",
            verbose=True,
            allow_delegation=False
        )
    
    def calculate_results(self, election_id: str) -> dict:
        """
        Calculate election results from submitted votes
        
        Args:
            election_id: The ID of the election to calculate results for
        
        Returns:
            dict: Election results with statistics
        """
        try:
            # Get election details
            election = self._get_election_by_id(election_id)
            if not election:
                return {
                    'success': False,
                    'message': 'Election not found',
                    'results': None
                }
            
            # Get all votes for this election
            votes = self.firebase_client.query_collection(
                Config.VOTES_COLLECTION,
                'election_id',
                '==',
                election_id
            )
            
            if not votes:
                # Create empty results for elections with no votes
                results = {
                    'election_id': election_id,
                    'election_title': election['title'],
                    'total_votes': 0,
                    'questions': [],
                    'calculated_at': datetime.now().isoformat(),
                    'summary': 'No votes were cast in this election'
                }
                
                # Store empty results
                result_doc_id = self.firebase_client.add_document(
                    Config.RESULTS_COLLECTION,
                    results
                )
                
                # Update election status to completed even with no votes
                self._update_election_status(election_id, 'completed', results)
                
                return {
                    'success': True,
                    'message': 'Election completed successfully (no votes cast)',
                    'results': results,
                    'result_id': result_doc_id
                }
            
            # Calculate results for each question
            questions = election['questions']
            results = {
                'election_id': election_id,
                'election_title': election['title'],
                'total_votes': len(votes),
                'questions': [],
                'calculated_at': datetime.now().isoformat(),
                'voting_statistics': self._calculate_voting_statistics(election, votes)
            }
            
            for question_index, question in enumerate(questions):
                question_results = self._calculate_question_results(
                    question, question_index, votes
                )
                results['questions'].append(question_results)
            
            # Store results in Firebase
            result_doc_id = self.firebase_client.add_document(
                Config.RESULTS_COLLECTION,
                results
            )
            
            # Update election status
            self._update_election_status(election_id, 'completed', results)
            
            return {
                'success': True,
                'message': 'Results calculated successfully',
                'results': results,
                'result_id': result_doc_id
            }
            
        except Exception as e:
            logging.error(f"Error calculating results: {e}")
            return {
                'success': False,
                'message': f'Result calculation failed: {str(e)}',
                'results': None
            }
    
    def _calculate_question_results(self, question: dict, question_index: int, votes: list) -> dict:
        """Calculate results for a specific question"""
        try:
            # Count votes for each option
            option_counts = Counter()
            total_votes_for_question = 0
            
            for vote in votes:
                vote_data = vote.get('vote_data', {})
                answers = vote_data.get('answers', [])
                
                if question_index < len(answers):
                    selected_option = answers[question_index].get('selected_option')
                    if selected_option:
                        option_counts[selected_option] += 1
                        total_votes_for_question += 1
            
            # Calculate percentages
            option_results = []
            for option in question['options']:
                count = option_counts[option]
                percentage = (count / total_votes_for_question * 100) if total_votes_for_question > 0 else 0
                
                option_results.append({
                    'option': option,
                    'votes': count,
                    'percentage': round(percentage, 2)
                })
            
            # Find winner
            winner = max(option_results, key=lambda x: x['votes']) if option_results else None
            
            return {
                'question_index': question_index,
                'question_text': question['question'],
                'total_votes': total_votes_for_question,
                'options': option_results,
                'winner': winner,
                'is_tie': len([opt for opt in option_results if opt['votes'] == winner['votes']]) > 1 if winner else False
            }
            
        except Exception as e:
            logging.error(f"Error calculating question results: {e}")
            return {
                'question_index': question_index,
                'question_text': question['question'],
                'error': str(e)
            }
    
    def _calculate_voting_statistics(self, election: dict, votes: list) -> dict:
        """Calculate overall voting statistics"""
        try:
            total_ballots_sent = election.get('ballots_sent', 0)
            total_votes_cast = len(votes)
            
            voting_rate = (total_votes_cast / total_ballots_sent * 100) if total_ballots_sent > 0 else 0
            
            # Calculate voting timeline
            vote_times = []
            for vote in votes:
                try:
                    vote_time = datetime.fromisoformat(vote['submitted_at'])
                    vote_times.append(vote_time)
                except:
                    continue
            
            return {
                'total_ballots_sent': total_ballots_sent,
                'total_votes_cast': total_votes_cast,
                'voting_rate': round(voting_rate, 2),
                'participation_rate': round(voting_rate, 2),
                'first_vote': min(vote_times).isoformat() if vote_times else None,
                'last_vote': max(vote_times).isoformat() if vote_times else None,
                'voting_duration_hours': self._calculate_voting_duration(election, vote_times)
            }
            
        except Exception as e:
            logging.error(f"Error calculating voting statistics: {e}")
            return {}
    
    def _calculate_voting_duration(self, election: dict, vote_times: list) -> float:
        """Calculate actual voting duration in hours"""
        try:
            if not vote_times:
                return 0
            
            start_time = datetime.fromisoformat(election['start_time'])
            end_time = datetime.fromisoformat(election['end_time'])
            
            actual_start = min(vote_times)
            actual_end = max(vote_times)
            
            duration = (actual_end - actual_start).total_seconds() / 3600
            return round(duration, 2)
            
        except Exception as e:
            logging.error(f"Error calculating voting duration: {e}")
            return 0
    
    def create_result_visualizations(self, results: dict) -> dict:
        """Create visualizations for election results"""
        try:
            visualizations = {
                'charts_created': [],
                'chart_urls': []
            }
            
            # Create charts for each question
            for question in results['questions']:
                if 'error' in question:
                    continue
                
                # Create bar chart
                chart_data = {
                    'options': [opt['option'] for opt in question['options']],
                    'votes': [opt['votes'] for opt in question['options']],
                    'percentages': [opt['percentage'] for opt in question['options']]
                }
                
                # Create Plotly chart
                fig = go.Figure(data=[
                    go.Bar(
                        x=chart_data['options'],
                        y=chart_data['votes'],
                        text=[f"{opt['votes']} votes ({opt['percentage']}%)" for opt in question['options']],
                        textposition='auto',
                        marker_color=['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd'][:len(chart_data['options'])]
                    )
                ])
                
                fig.update_layout(
                    title=f"Results: {question['question_text'][:50]}...",
                    xaxis_title="Options",
                    yaxis_title="Number of Votes",
                    showlegend=False
                )
                
                # Save chart
                chart_filename = f"results_{results['election_id']}_q{question['question_index']}.html"
                chart_path = f"charts/{chart_filename}"
                
                # Create charts directory if it doesn't exist
                import os
                os.makedirs("charts", exist_ok=True)
                
                fig.write_html(chart_path)
                visualizations['charts_created'].append(chart_filename)
                visualizations['chart_urls'].append(chart_path)
            
            # Create overall participation chart
            stats = results['voting_statistics']
            if stats:
                participation_fig = go.Figure(data=[
                    go.Pie(
                        labels=['Voted', 'Did Not Vote'],
                        values=[stats['total_votes_cast'], stats['total_ballots_sent'] - stats['total_votes_cast']],
                        hole=0.3
                    )
                ])
                
                participation_fig.update_layout(
                    title=f"Voting Participation: {results['election_title']}",
                    annotations=[dict(text=f"{stats['voting_rate']}%", x=0.5, y=0.5, font_size=20, showarrow=False)]
                )
                
                participation_chart_path = f"charts/participation_{results['election_id']}.html"
                participation_fig.write_html(participation_chart_path)
                visualizations['charts_created'].append(f"participation_{results['election_id']}.html")
                visualizations['chart_urls'].append(participation_chart_path)
            
            return visualizations
            
        except Exception as e:
            logging.error(f"Error creating visualizations: {e}")
            return {'charts_created': [], 'chart_urls': [], 'error': str(e)}
    
    def announce_results(self, election_id: str) -> dict:
        """
        Announce election results to all voters
        
        Args:
            election_id: The ID of the election to announce results for
        
        Returns:
            dict: Announcement result
        """
        try:
            # Get results
            results = self._get_results_by_election_id(election_id)
            if not results:
                return {
                    'success': False,
                    'message': 'Results not found. Please calculate results first.'
                }
            
            # Create visualizations
            visualizations = self.create_result_visualizations(results)
            
            # Get all voters for this election
            ballots = self.firebase_client.query_collection(
                Config.BALLOTS_COLLECTION,
                'election_id',
                '==',
                election_id
            )
            
            voters = list(set([ballot['voter_email'] for ballot in ballots]))
            
            # Create result summary
            result_summary = self._create_result_summary(results)
            
            # Send result notifications
            emails_sent = 0
            emails_failed = 0
            
            print(f"📧 Sending result notifications to {len(voters)} voters...")
            
            for voter_email in voters:
                try:
                    # Find voter name
                    voter_ballot = next((b for b in ballots if b['voter_email'] == voter_email), None)
                    voter_name = voter_ballot['voter_name'] if voter_ballot else 'Voter'
                    
                    email_sent = self.email_service.send_results_notification(
                        voter_email,
                        voter_name,
                        results['election_title'],
                        result_summary
                    )
                    
                    if email_sent:
                        emails_sent += 1
                        print(f"✅ Results sent to {voter_name} ({voter_email})")
                    else:
                        emails_failed += 1
                        print(f"❌ Failed to send results to {voter_name} ({voter_email})")
                        
                except Exception as e:
                    emails_failed += 1
                    print(f"❌ Error sending results to {voter_email}: {e}")
            
            return {
                'success': True,
                'message': 'Results announced successfully',
                'statistics': {
                    'total_voters': len(voters),
                    'emails_sent': emails_sent,
                    'emails_failed': emails_failed,
                    'success_rate': (emails_sent / len(voters) * 100) if voters else 0
                },
                'visualizations': visualizations,
                'result_summary': result_summary
            }
            
        except Exception as e:
            logging.error(f"Error announcing results: {e}")
            return {
                'success': False,
                'message': f'Result announcement failed: {str(e)}'
            }
    
    def _create_result_summary(self, results: dict) -> str:
        """Create a text summary of the results"""
        try:
            summary = f"<h2>Election Results: {results['election_title']}</h2>"
            summary += f"<p><strong>Total Votes Cast:</strong> {results['total_votes']}</p>"
            
            stats = results['voting_statistics']
            if stats:
                summary += f"<p><strong>Voting Rate:</strong> {stats['voting_rate']}%</p>"
                summary += f"<p><strong>Participation:</strong> {stats['total_votes_cast']} out of {stats['total_ballots_sent']} eligible voters</p>"
            
            summary += "<h3>Question Results:</h3>"
            
            for question in results['questions']:
                if 'error' in question:
                    continue
                
                summary += f"<h4>Q{question['question_index'] + 1}: {question['question_text']}</h4>"
                summary += "<ul>"
                
                for option in question['options']:
                    summary += f"<li><strong>{option['option']}:</strong> {option['votes']} votes ({option['percentage']}%)</li>"
                
                summary += "</ul>"
                
                if question['winner']:
                    if question['is_tie']:
                        summary += f"<p><em>Result: Tie between multiple options</em></p>"
                    else:
                        summary += f"<p><em>Winner: {question['winner']['option']} with {question['winner']['votes']} votes ({question['winner']['percentage']}%)</em></p>"
                
                summary += "<br>"
            
            return summary
            
        except Exception as e:
            logging.error(f"Error creating result summary: {e}")
            return f"Error creating result summary: {str(e)}"
    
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
    
    def _get_results_by_election_id(self, election_id: str) -> dict:
        """Get results by election ID"""
        try:
            results = self.firebase_client.query_collection(
                Config.RESULTS_COLLECTION,
                'election_id',
                '==',
                election_id
            )
            
            if results:
                return results[0]
            return None
            
        except Exception as e:
            logging.error(f"Error getting results: {e}")
            return None
    
    def _update_election_status(self, election_id: str, status: str, results: dict = None) -> bool:
        """Update election status"""
        try:
            logging.info(f"Updating election {election_id} status to {status}")
            
            elections = self.firebase_client.query_collection(
                Config.ELECTIONS_COLLECTION,
                'election_id',
                '==',
                election_id
            )
            
            if elections:
                election = elections[0]
                election_doc_id = election.get('firestore_id') or election.get('id')
                
                logging.info(f"Found election document ID: {election_doc_id}")
                
                update_data = {
                    'status': status,
                    'results_calculated_at': datetime.now().isoformat()
                }
                
                if results:
                    update_data['final_results'] = results
                
                logging.info(f"Updating with data: {update_data}")
                
                success = self.firebase_client.update_document(
                    Config.ELECTIONS_COLLECTION,
                    election_doc_id,
                    update_data
                )
                
                logging.info(f"Update result: {success}")
                return success
            else:
                logging.error(f"No election found with ID: {election_id}")
            
            return False
            
        except Exception as e:
            logging.error(f"Error updating election status: {e}")
            return False
    
    def get_all_results(self) -> list:
        """Get all election results"""
        try:
            return self.firebase_client.get_all_documents(Config.RESULTS_COLLECTION)
        except Exception as e:
            logging.error(f"Error getting all results: {e}")
            return []
