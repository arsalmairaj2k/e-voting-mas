import React, { useState, useEffect } from 'react';
import {
  Container,
  Typography,
  Box,
  Card,
  CardContent,
  Button,
  Alert,
  CircularProgress,
  FormControl,
  FormLabel,
  RadioGroup,
  FormControlLabel,
  Radio,
  Paper,
  Divider,
} from '@mui/material';
import {
  HowToVote,
  CheckCircle,
  Error,
  Warning,
} from '@mui/icons-material';
import { useParams, useNavigate } from 'react-router-dom';
import { apiService } from '../services/api';

const Vote = () => {
  const { token } = useParams();
  const navigate = useNavigate();
  const [ballot, setBallot] = useState(null);
  const [election, setElection] = useState(null);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [message, setMessage] = useState({ type: '', text: '' });
  const [answers, setAnswers] = useState({});

  useEffect(() => {
    loadBallot();
  }, [token]);

  const loadBallot = async () => {
    try {
      console.log('Loading ballot for token:', token);
      const ballotData = await apiService.getBallot(token);
      console.log('Ballot data:', ballotData);
      setBallot(ballotData);
      
      if (ballotData.election_id) {
        console.log('Loading election data for ID:', ballotData.election_id);
        const electionData = await apiService.getElection(ballotData.election_id);
        console.log('Election data:', electionData);
        setElection(electionData);
      }
    } catch (error) {
      console.error('Error loading ballot:', error);
      setMessage({
        type: 'error',
        text: 'Invalid ballot token or ballot not found.',
      });
    } finally {
      setLoading(false);
    }
  };

  const handleAnswerChange = (questionIndex, selectedOption) => {
    setAnswers({
      ...answers,
      [questionIndex]: selectedOption,
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    setMessage({ type: '', text: '' });

    try {
      const voteData = {
        answers: Object.entries(answers).map(([questionIndex, selectedOption]) => ({
          question_id: parseInt(questionIndex),
          question_text: election.questions[parseInt(questionIndex)].question,
          selected_option: selectedOption,
        })),
        ip_address: 'unknown', // Will be set by backend
        user_agent: navigator.userAgent,
      };

      const result = await apiService.submitVote(token, voteData);
      
      if (result.success) {
        setMessage({
          type: 'success',
          text: `Vote submitted successfully! Vote ID: ${result.vote_id}`,
        });
        
        // Redirect to results after 3 seconds
        setTimeout(() => {
          navigate(`/results/${election.election_id}`);
        }, 3000);
      } else {
        setMessage({
          type: 'error',
          text: result.message || 'Vote submission failed. Please try again.',
        });
      }
    } catch (error) {
      setMessage({
        type: 'error',
        text: 'Vote submission failed. Please try again.',
      });
    } finally {
      setSubmitting(false);
    }
  };

  const isAllQuestionsAnswered = () => {
    if (!election) return false;
    return election.questions.every((_, index) => answers[index]);
  };

  if (loading) {
    return (
      <Container maxWidth="md">
        <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: '50vh' }}>
          <CircularProgress size={60} />
        </Box>
      </Container>
    );
  }

  if (!ballot || !election) {
    return (
      <Container maxWidth="md">
        <Box sx={{ py: 4 }}>
          <Alert severity="error" icon={<Error />}>
            {message.text || 'Ballot not found or invalid token.'}
          </Alert>
        </Box>
      </Container>
    );
  }

  if (ballot.voted) {
    return (
      <Container maxWidth="md">
        <Box sx={{ py: 4 }}>
          <Alert severity="warning" icon={<Warning />}>
            This ballot has already been used to vote. Each ballot can only be used once.
          </Alert>
        </Box>
      </Container>
    );
  }

  return (
    <Container maxWidth="md">
      <Box sx={{ py: 4 }}>
        <Box sx={{ textAlign: 'center', mb: 4 }}>
          <HowToVote sx={{ fontSize: 60, color: 'primary.main', mb: 2 }} />
          <Typography variant="h3" component="h1" gutterBottom>
            Cast Your Vote
          </Typography>
          <Typography variant="h6" color="text.secondary">
            {election.title}
          </Typography>
        </Box>

        {message.text && (
          <Alert
            severity={message.type}
            icon={message.type === 'success' ? <CheckCircle /> : <Error />}
            sx={{ mb: 3 }}
          >
            {message.text}
          </Alert>
        )}

        <Card>
          <CardContent sx={{ p: 4 }}>
            <Box sx={{ mb: 3 }}>
              <Typography variant="h6" gutterBottom>
                Voter Information
              </Typography>
              <Paper sx={{ p: 2, backgroundColor: 'grey.50' }}>
                <Typography variant="body1">
                  <strong>Name:</strong> {ballot.voter_name}
                </Typography>
                <Typography variant="body1">
                  <strong>Email:</strong> {ballot.voter_email}
                </Typography>
              </Paper>
            </Box>

            <Divider sx={{ my: 3 }} />

            <Box component="form" onSubmit={handleSubmit}>
              <Typography variant="h6" gutterBottom>
                Election Questions
              </Typography>
              
              {election.questions.map((question, questionIndex) => (
                <FormControl key={questionIndex} component="fieldset" sx={{ mb: 4, width: '100%' }}>
                  <FormLabel component="legend" sx={{ mb: 2, fontWeight: 'bold' }}>
                    {questionIndex + 1}. {question.question}
                  </FormLabel>
                  <RadioGroup
                    value={answers[questionIndex] || ''}
                    onChange={(e) => handleAnswerChange(questionIndex, e.target.value)}
                  >
                    {question.options.map((option, optionIndex) => (
                      <FormControlLabel
                        key={optionIndex}
                        value={option}
                        control={<Radio />}
                        label={option}
                        sx={{ mb: 1 }}
                      />
                    ))}
                  </RadioGroup>
                </FormControl>
              ))}

              <Box sx={{ mt: 4, display: 'flex', gap: 2 }}>
                <Button
                  type="submit"
                  variant="contained"
                  size="large"
                  disabled={submitting || !isAllQuestionsAnswered()}
                  sx={{ flexGrow: 1 }}
                >
                  {submitting ? (
                    <>
                      <CircularProgress size={20} sx={{ mr: 1 }} />
                      Submitting Vote...
                    </>
                  ) : (
                    'Submit Vote'
                  )}
                </Button>
                <Button
                  variant="outlined"
                  size="large"
                  onClick={() => navigate('/')}
                  disabled={submitting}
                >
                  Cancel
                </Button>
              </Box>

              {!isAllQuestionsAnswered() && (
                <Alert severity="info" sx={{ mt: 2 }}>
                  Please answer all questions before submitting your vote.
                </Alert>
              )}
            </Box>
          </CardContent>
        </Card>
      </Box>
    </Container>
  );
};

export default Vote;
