#!/usr/bin/env python3
"""
CrewAI Orchestrator for E-Voting System
Coordinates multiple AI agents to work together as a crew
"""

import os
import sys
from typing import Dict, Any, List
from datetime import datetime, timedelta

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from crewai import Agent, Task, Crew, Process
from crewai.tools import BaseTool
from pydantic import BaseModel, Field

# Import our existing agents
from agents.voter_registration_agent import VoterRegistrationAgent
from agents.ballot_distributor_agent import BallotDistributorAgent
from agents.vote_collector_agent import VoteCollectorAgent
from agents.result_announcer_agent import ResultAnnouncerAgent
from config import Config


class VoterRegistrationTool(BaseTool):
    """Tool for voter registration operations"""
    name: str = "voter_registration_tool"
    description: str = "Register new voters in the system with validation and email confirmation"
    
    def _run(self, voter_data: Dict[str, Any]) -> Dict[str, Any]:
        """Register a voter"""
        registration_agent = VoterRegistrationAgent()
        return registration_agent.register_voter(voter_data)


class ElectionManagementTool(BaseTool):
    """Tool for election creation and management"""
    name: str = "election_management_tool"
    description: str = "Create elections and manage election lifecycle"
    
    def _run(self, election_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create an election"""
        ballot_agent = BallotDistributorAgent()
        return ballot_agent.create_election(election_data)


class BallotDistributionTool(BaseTool):
    """Tool for ballot distribution operations"""
    name: str = "ballot_distribution_tool"
    description: str = "Distribute ballots to registered voters via email"
    
    def _run(self, election_id: str) -> Dict[str, Any]:
        """Distribute ballots for an election"""
        ballot_agent = BallotDistributorAgent()
        return ballot_agent.distribute_ballots(election_id)


class VoteCollectionTool(BaseTool):
    """Tool for vote collection and validation"""
    name: str = "vote_collection_tool"
    description: str = "Collect and validate votes from voters"
    
    def _run(self, ballot_token: str, vote_data: Dict[str, Any]) -> Dict[str, Any]:
        """Submit a vote"""
        vote_agent = VoteCollectorAgent()
        return vote_agent.submit_vote(ballot_token, vote_data)


class ResultCalculationTool(BaseTool):
    """Tool for result calculation and announcement"""
    name: str = "result_calculation_tool"
    description: str = "Calculate election results and create visualizations"
    
    def _run(self, election_id: str) -> Dict[str, Any]:
        """Calculate results for an election"""
        result_agent = ResultAnnouncerAgent()
        return result_agent.calculate_results(election_id)


class EVotingCrew:
    """Main CrewAI orchestrator for the E-Voting system"""
    
    def __init__(self):
        """Initialize the E-Voting crew with agents and tools"""
        
        # Initialize tools
        self.voter_registration_tool = VoterRegistrationTool()
        self.election_management_tool = ElectionManagementTool()
        self.ballot_distribution_tool = BallotDistributionTool()
        self.vote_collection_tool = VoteCollectionTool()
        self.result_calculation_tool = ResultCalculationTool()
        
        # Define agents
        self.setup_agents()
        
    def setup_agents(self):
        """Set up CrewAI agents with roles and goals"""
        
        # Voter Registration Specialist
        self.voter_registrar = Agent(
            role='Voter Registration Specialist',
            goal='Efficiently register eligible voters and ensure data integrity',
            backstory="""You are an experienced voter registration specialist with a keen eye for detail. 
            Your mission is to ensure that every eligible citizen can participate in the democratic process 
            while maintaining the highest standards of data security and validation.""",
            tools=[self.voter_registration_tool],
            verbose=True,
            allow_delegation=False
        )
        
        # Election Administrator
        self.election_admin = Agent(
            role='Election Administrator',
            goal='Create and manage elections with precision and security',
            backstory="""You are a seasoned election administrator responsible for setting up fair and 
            secure elections. You coordinate with other team members to ensure smooth election operations 
            from creation to ballot distribution.""",
            tools=[self.election_management_tool, self.ballot_distribution_tool],
            verbose=True,
            allow_delegation=True
        )
        
        # Vote Collection Supervisor
        self.vote_supervisor = Agent(
            role='Vote Collection Supervisor',
            goal='Securely collect and validate all votes while preventing fraud',
            backstory="""You are a vigilant vote collection supervisor with expertise in election security. 
            Your role is to ensure that every vote is authentic, properly validated, and securely stored 
            while maintaining voter privacy.""",
            tools=[self.vote_collection_tool],
            verbose=True,
            allow_delegation=False
        )
        
        # Results Analyst
        self.results_analyst = Agent(
            role='Results Analyst',
            goal='Calculate accurate results and create comprehensive reports',
            backstory="""You are a meticulous results analyst with expertise in statistical analysis and 
            data visualization. Your mission is to provide transparent, accurate, and comprehensive 
            election results that build public trust in the democratic process.""",
            tools=[self.result_calculation_tool],
            verbose=True,
            allow_delegation=False
        )
    
    def run_complete_election_workflow(self, election_data: Dict[str, Any]) -> Dict[str, Any]:
        """Run a complete election workflow from creation to results"""
        
        # Define tasks for the complete workflow
        tasks = [
            Task(
                description=f"""Create a new election with the following details:
                Title: {election_data.get('title')}
                Description: {election_data.get('description')}
                Questions: {election_data.get('questions')}
                
                Ensure all election parameters are properly configured and the election is ready for ballot distribution.""",
                agent=self.election_admin,
                expected_output="Election creation confirmation with election ID and status"
            ),
            
            Task(
                description="""Once the election is created, distribute ballots to all registered voters.
                Ensure that:
                1. All eligible voters receive their ballots via email
                2. Each ballot contains a unique token for security
                3. Voters receive clear instructions on how to vote
                
                Coordinate with the voter registration system to get the list of eligible voters.""",
                agent=self.election_admin,
                expected_output="Ballot distribution report with number of ballots sent and delivery status"
            ),
            
            Task(
                description="""Monitor the vote collection process throughout the election period.
                Your responsibilities include:
                1. Validating each incoming vote for authenticity
                2. Ensuring no duplicate votes are accepted
                3. Maintaining vote security and privacy
                4. Providing periodic updates on voting progress
                
                Be vigilant for any suspicious activity or potential fraud attempts.""",
                agent=self.vote_supervisor,
                expected_output="Vote collection monitoring report with security status and vote counts"
            ),
            
            Task(
                description="""After the election period ends, calculate the final results.
                Your tasks include:
                1. Tallying all valid votes
                2. Calculating percentages and statistics
                3. Creating visualizations and charts
                4. Generating comprehensive result reports
                5. Ensuring result transparency and accuracy
                
                Provide detailed analysis that can be easily understood by all stakeholders.""",
                agent=self.results_analyst,
                expected_output="Complete election results with statistics, visualizations, and analysis report"
            )
        ]
        
        # Create and run the crew
        crew = Crew(
            agents=[self.election_admin, self.vote_supervisor, self.results_analyst],
            tasks=tasks,
            process=Process.sequential,
            verbose=True
        )
        
        return crew.kickoff()
    
    def run_voter_registration_workflow(self, voters_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Run voter registration workflow for multiple voters"""
        
        tasks = [
            Task(
                description=f"""Register the following voters in the system:
                {voters_data}
                
                For each voter:
                1. Validate all required information
                2. Check for duplicate registrations
                3. Generate unique voter IDs
                4. Send confirmation emails
                5. Store voter data securely
                
                Ensure data integrity and security throughout the process.""",
                agent=self.voter_registrar,
                expected_output="Voter registration report with success/failure status for each voter"
            )
        ]
        
        crew = Crew(
            agents=[self.voter_registrar],
            tasks=tasks,
            process=Process.sequential,
            verbose=True
        )
        
        return crew.kickoff()
    
    def run_election_monitoring_workflow(self, election_id: str) -> Dict[str, Any]:
        """Run election monitoring and management workflow"""
        
        tasks = [
            Task(
                description=f"""Monitor the ongoing election with ID: {election_id}
                
                Your responsibilities:
                1. Track voting progress and participation rates
                2. Monitor for any security issues or anomalies
                3. Ensure all votes are being properly collected and validated
                4. Provide regular status updates
                5. Coordinate with other agents as needed
                
                Maintain high security standards throughout the monitoring process.""",
                agent=self.vote_supervisor,
                expected_output="Election monitoring report with current status, vote counts, and security assessment"
            ),
            
            Task(
                description=f"""Provide administrative oversight for election ID: {election_id}
                
                Tasks include:
                1. Ensuring smooth election operations
                2. Coordinating between different agents
                3. Handling any operational issues
                4. Maintaining election timeline and deadlines
                5. Preparing for result calculation phase
                
                Ensure all election procedures are followed correctly.""",
                agent=self.election_admin,
                expected_output="Administrative report on election operations and readiness for results"
            )
        ]
        
        crew = Crew(
            agents=[self.vote_supervisor, self.election_admin],
            tasks=tasks,
            process=Process.hierarchical,
            manager_agent=self.election_admin,
            verbose=True
        )
        
        return crew.kickoff()


def main():
    """Demo of CrewAI orchestration"""
    print("🤖 Initializing E-Voting CrewAI System...")
    
    # Initialize the crew
    evoting_crew = EVotingCrew()
    
    # Example election data
    election_data = {
        'title': 'CrewAI Demo Election 2024',
        'description': 'Demonstration of multi-agent election workflow using CrewAI',
        'questions': [
            {
                'question': 'Who should be the next student council president?',
                'options': ['Alice Johnson', 'Bob Smith', 'Carol Davis', 'David Wilson']
            },
            {
                'question': 'What should be the priority for next semester?',
                'options': ['Campus Safety', 'Academic Resources', 'Student Activities', 'Infrastructure']
            }
        ]
    }
    
    print("🚀 Starting complete election workflow...")
    
    try:
        # Run the complete workflow
        result = evoting_crew.run_complete_election_workflow(election_data)
        
        print("✅ CrewAI Election Workflow Completed!")
        print(f"Result: {result}")
        
    except Exception as e:
        print(f"❌ Error in CrewAI workflow: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
