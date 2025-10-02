"""
FastAPI Backend for E-Voting System
Connects the React frontend to the AI agents
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import sys
import os

# Add the project root to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agents.voter_registration_agent import VoterRegistrationAgent
from agents.ballot_distributor_agent import BallotDistributorAgent
from agents.vote_collector_agent import VoteCollectorAgent
from agents.result_announcer_agent import ResultAnnouncerAgent
from crewai_orchestrator import EVotingCrew
from utils.firebase_client import FirebaseClient
from config import Config
from datetime import datetime, timedelta

# Initialize FastAPI app
app = FastAPI(
    title="E-Voting System API",
    description="Backend API for the E-Voting System",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize agents
voter_agent = VoterRegistrationAgent()
ballot_agent = BallotDistributorAgent()
vote_agent = VoteCollectorAgent()
result_agent = ResultAnnouncerAgent()
firebase_client = FirebaseClient()

# Initialize CrewAI orchestrator
evoting_crew = EVotingCrew()

# Pydantic models
class VoterRegistration(BaseModel):
    name: str
    email: str
    id_number: str
    phone: str
    address: str
    date_of_birth: str

class ElectionCreate(BaseModel):
    title: str
    description: str
    questions: List[dict]
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None

class VoteSubmission(BaseModel):
    ballot_token: str
    vote_data: dict

# API Routes

@app.get("/")
async def root():
    return {"message": "E-Voting System API", "version": "1.0.0"}

@app.get("/api/stats")
async def get_system_stats():
    """Get system statistics"""
    try:
        voters = firebase_client.get_all_documents(Config.VOTERS_COLLECTION)
        elections = firebase_client.get_all_documents(Config.ELECTIONS_COLLECTION)
        votes = firebase_client.get_all_documents(Config.VOTES_COLLECTION)
        results = firebase_client.get_all_documents(Config.RESULTS_COLLECTION)
        
        return {
            "total_voters": len(voters),
            "total_elections": len(elections),
            "total_votes": len(votes),
            "total_results": len(results)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Voter Registration
@app.post("/api/voters/register")
async def register_voter(voter_data: VoterRegistration):
    """Register a new voter"""
    try:
        result = voter_agent.register_voter(voter_data.dict())
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Elections
@app.post("/api/elections/create")
async def create_election(election_data: ElectionCreate):
    """Create a new election"""
    try:
        # Set default times if not provided
        if not election_data.start_time:
            election_data.start_time = datetime.now()
        if not election_data.end_time:
            election_data.end_time = datetime.now() + timedelta(hours=24)
        
        result = ballot_agent.create_election(election_data.dict())
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/elections")
async def get_elections():
    """Get all elections"""
    try:
        elections = firebase_client.get_all_documents(Config.ELECTIONS_COLLECTION)
        return elections
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/elections/{election_id}")
async def get_election(election_id: str):
    """Get a specific election"""
    try:
        elections = firebase_client.query_collection(
            Config.ELECTIONS_COLLECTION,
            'election_id',
            '==',
            election_id
        )
        if elections:
            return elections[0]
        else:
            raise HTTPException(status_code=404, detail="Election not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/elections/{election_id}")
async def delete_election(election_id: str):
    """Delete an election and all related data"""
    try:
        # Find the election
        elections = firebase_client.query_collection(
            Config.ELECTIONS_COLLECTION,
            'election_id',
            '==',
            election_id
        )
        
        if not elections:
            raise HTTPException(status_code=404, detail="Election not found")
        
        election = elections[0]
        election_doc_id = election.get('firestore_id') or election.get('id')
        
        if not election_doc_id:
            raise HTTPException(status_code=500, detail="Could not determine election document ID")
        
        # Delete related ballots
        ballots = firebase_client.query_collection(
            Config.BALLOTS_COLLECTION,
            'election_id',
            '==',
            election_id
        )
        
        for ballot in ballots:
            ballot_doc_id = ballot.get('firestore_id') or ballot.get('id')
            if ballot_doc_id:
                firebase_client.delete_document(Config.BALLOTS_COLLECTION, ballot_doc_id)
        
        # Delete related votes
        votes = firebase_client.query_collection(
            Config.VOTES_COLLECTION,
            'election_id',
            '==',
            election_id
        )
        
        for vote in votes:
            vote_doc_id = vote.get('firestore_id') or vote.get('id')
            if vote_doc_id:
                firebase_client.delete_document(Config.VOTES_COLLECTION, vote_doc_id)
        
        # Delete related results
        results = firebase_client.query_collection(
            Config.RESULTS_COLLECTION,
            'election_id',
            '==',
            election_id
        )
        
        for result in results:
            result_doc_id = result.get('firestore_id') or result.get('id')
            if result_doc_id:
                firebase_client.delete_document(Config.RESULTS_COLLECTION, result_doc_id)
        
        # Finally, delete the election itself
        success = firebase_client.delete_document(Config.ELECTIONS_COLLECTION, election_doc_id)
        
        if success:
            return {
                "success": True,
                "message": f"Election '{election.get('title')}' and all related data deleted successfully",
                "deleted_election_id": election_id
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to delete election")
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting election: {str(e)}")

@app.post("/api/elections/{election_id}/distribute")
async def distribute_ballots(election_id: str):
    """Distribute ballots for an election"""
    try:
        result = ballot_agent.distribute_ballots(election_id)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Ballots
@app.get("/api/ballots/{token}")
async def get_ballot(token: str):
    """Get ballot information by token"""
    try:
        ballots = firebase_client.query_collection(
            Config.BALLOTS_COLLECTION,
            'ballot_token',
            '==',
            token
        )
        if ballots:
            ballot = ballots[0]
            # Get election details
            elections = firebase_client.query_collection(
                Config.ELECTIONS_COLLECTION,
                'election_id',
                '==',
                ballot['election_id']
            )
            if elections:
                ballot['election'] = elections[0]
            return ballot
        else:
            raise HTTPException(status_code=404, detail="Ballot not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Votes
@app.post("/api/votes/submit")
async def submit_vote(vote_data: VoteSubmission):
    """Submit a vote"""
    try:
        result = vote_agent.submit_vote(vote_data.ballot_token, vote_data.vote_data)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Results
@app.post("/api/elections/{election_id}/calculate-results")
async def calculate_results(election_id: str):
    """Calculate results for an election"""
    try:
        result = result_agent.calculate_results(election_id)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/elections/{election_id}/results")
async def get_results(election_id: str):
    """Get results for an election"""
    try:
        results = firebase_client.query_collection(
            Config.RESULTS_COLLECTION,
            'election_id',
            '==',
            election_id
        )
        if results:
            return results[0]
        else:
            raise HTTPException(status_code=404, detail="Results not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/elections/{election_id}/announce")
async def announce_results(election_id: str):
    """Announce results for an election"""
    try:
        result = result_agent.announce_results(election_id)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# CrewAI Orchestration Endpoints
@app.post("/api/crewai/complete-election")
async def run_complete_election_workflow(election_data: ElectionCreate):
    """Run complete election workflow using CrewAI orchestration"""
    try:
        result = evoting_crew.run_complete_election_workflow(election_data.dict())
        return {
            "success": True,
            "message": "CrewAI election workflow completed successfully",
            "result": result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"CrewAI workflow error: {str(e)}")

@app.post("/api/crewai/register-voters")
async def run_voter_registration_workflow(voters_data: List[VoterRegistration]):
    """Run voter registration workflow using CrewAI"""
    try:
        voters_list = [voter.dict() for voter in voters_data]
        result = evoting_crew.run_voter_registration_workflow(voters_list)
        return {
            "success": True,
            "message": "CrewAI voter registration workflow completed",
            "result": result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"CrewAI workflow error: {str(e)}")

@app.post("/api/crewai/monitor-election/{election_id}")
async def run_election_monitoring_workflow(election_id: str):
    """Run election monitoring workflow using CrewAI"""
    try:
        result = evoting_crew.run_election_monitoring_workflow(election_id)
        return {
            "success": True,
            "message": "CrewAI election monitoring completed",
            "result": result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"CrewAI workflow error: {str(e)}")

@app.get("/api/crewai/status")
async def get_crewai_status():
    """Get CrewAI system status"""
    try:
        return {
            "status": "active",
            "agents": {
                "voter_registrar": "ready",
                "election_admin": "ready", 
                "vote_supervisor": "ready",
                "results_analyst": "ready"
            },
            "workflows_available": [
                "complete_election",
                "voter_registration", 
                "election_monitoring"
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
