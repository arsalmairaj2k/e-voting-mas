"""
Email service for sending notifications and ballots
"""
import sendgrid
from sendgrid.helpers.mail import Mail, Email, To, Content
from config import Config
import logging

class EmailService:
    """Email service using SendGrid"""
    
    def __init__(self):
        self.sg = sendgrid.SendGridAPIClient(api_key=Config.SENDGRID_API_KEY)
        self.from_email = Config.FROM_EMAIL
    
    def send_email(self, to_email, subject, content, content_type="text/html"):
        """Send an email using SendGrid"""
        try:
            from_email = Email(self.from_email)
            to_email = To(to_email)
            content = Content(content_type, content)
            
            mail = Mail(from_email, to_email, subject, content)
            response = self.sg.send(mail)
            
            print(f"Email sent successfully to {to_email}. Status: {response.status_code}")
            return True
            
        except Exception as e:
            print(f"Error sending email to {to_email}: {e}")
            return False
    
    def send_voter_registration_confirmation(self, voter_email, voter_name):
        """Send voter registration confirmation email"""
        subject = "Voter Registration Confirmed - E-Voting System"
        content = f"""
        <html>
        <body>
            <h2>Voter Registration Confirmed</h2>
            <p>Dear {voter_name},</p>
            <p>Your voter registration has been successfully confirmed. You are now eligible to participate in upcoming elections.</p>
            <p>You will receive your ballot via email when an election begins.</p>
            <p>Thank you for registering with our E-Voting System.</p>
            <br>
            <p>Best regards,<br>E-Voting System Team</p>
        </body>
        </html>
        """
        return self.send_email(voter_email, subject, content)
    
    def send_ballot_email(self, voter_email, voter_name, ballot_link, election_title):
        """Send ballot email to voter"""
        subject = f"Your Ballot is Ready - {election_title}"
        content = f"""
        <html>
        <body>
            <h2>Your Ballot is Ready</h2>
            <p>Dear {voter_name},</p>
            <p>An election is now open: <strong>{election_title}</strong></p>
            <p>Click the link below to access your ballot and cast your vote:</p>
            <p><a href="{ballot_link}" style="background-color: #007bff; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">Vote Now</a></p>
            <p><strong>Important:</strong> This link is unique to you and can only be used once. Please keep it secure.</p>
            <p>If you have any questions, please contact the election administrator.</p>
            <br>
            <p>Best regards,<br>E-Voting System Team</p>
        </body>
        </html>
        """
        return self.send_email(voter_email, subject, content)
    
    def send_vote_confirmation(self, voter_email, voter_name, election_title):
        """Send vote confirmation email"""
        subject = f"Vote Confirmed - {election_title}"
        content = f"""
        <html>
        <body>
            <h2>Vote Successfully Cast</h2>
            <p>Dear {voter_name},</p>
            <p>Your vote for <strong>{election_title}</strong> has been successfully recorded.</p>
            <p>You will receive the election results once the voting period ends.</p>
            <p>Thank you for participating in the democratic process.</p>
            <br>
            <p>Best regards,<br>E-Voting System Team</p>
        </body>
        </html>
        """
        return self.send_email(voter_email, subject, content)
    
    def send_results_notification(self, voter_email, voter_name, election_title, results_summary):
        """Send election results notification"""
        subject = f"Election Results - {election_title}"
        content = f"""
        <html>
        <body>
            <h2>Election Results</h2>
            <p>Dear {voter_name},</p>
            <p>The results for <strong>{election_title}</strong> are now available:</p>
            <div style="background-color: #f8f9fa; padding: 15px; border-radius: 5px; margin: 10px 0;">
                {results_summary}
            </div>
            <p>Thank you for participating in the democratic process.</p>
            <br>
            <p>Best regards,<br>E-Voting System Team</p>
        </body>
        </html>
        """
        return self.send_email(voter_email, subject, content)
