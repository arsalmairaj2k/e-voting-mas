import React, { useState, useEffect } from 'react';
import {
  Container,
  Typography,
  Box,
  Card,
  CardContent,
  Button,
  Grid,
  Paper,
  List,
  ListItem,
  ListItemText,
  ListItemSecondaryAction,
  IconButton,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Chip,
  Alert,
  CircularProgress,
} from '@mui/material';
import {
  Add,
  BarChart,
  Email,
  HowToVote,
  People,
  Delete,
  Visibility,
  PlayArrow,
  Stop,
  Refresh,
} from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';
import { apiService } from '../services/api';

const AdminDashboard = () => {
  const navigate = useNavigate();
  const [elections, setElections] = useState([]);
  const [stats, setStats] = useState({});
  const [loading, setLoading] = useState(true);
  const [createDialogOpen, setCreateDialogOpen] = useState(false);
  const [processingElection, setProcessingElection] = useState(null);
  const [message, setMessage] = useState({ type: '', text: '' });
  const [newElection, setNewElection] = useState({
    title: '',
    description: '',
    questions: [{ question: '', options: ['', '', '', ''] }],
  });

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [electionsData, statsData] = await Promise.all([
        apiService.getElections(),
        apiService.getSystemStats(),
      ]);
      setElections(electionsData);
      setStats(statsData);
    } catch (error) {
      console.error('Error loading data:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleCreateElection = async () => {
    try {
      const electionData = {
        ...newElection,
        start_time: new Date(),
        end_time: new Date(Date.now() + 24 * 60 * 60 * 1000), // 24 hours from now
        eligible_voters: [],
      };

      const result = await apiService.createElection(electionData);
      if (result.success) {
        setCreateDialogOpen(false);
        setNewElection({
          title: '',
          description: '',
          questions: [{ question: '', options: ['', '', '', ''] }],
        });
        loadData();
      }
    } catch (error) {
      console.error('Error creating election:', error);
    }
  };

  const handleDistributeBallots = async (electionId) => {
    try {
      setProcessingElection(electionId);
      setMessage({ type: '', text: '' });
      
      console.log('Distributing ballots for election:', electionId);
      const result = await apiService.distributeBallots(electionId);
      console.log('Distribution result:', result);
      
      setMessage({ 
        type: 'success', 
        text: `Ballots distributed successfully! ${result.ballots_sent || 0} ballots sent.` 
      });
      
      // Immediately update the election status in local state
      setElections(prevElections => 
        prevElections.map(election => 
          election.election_id === electionId 
            ? { ...election, status: 'active', ballots_sent: result.ballots_sent || election.ballots_sent }
            : election
        )
      );
      
      // Clear success message after 5 seconds
      setTimeout(() => setMessage({ type: '', text: '' }), 5000);
      
      // Also reload data to ensure consistency
      setTimeout(async () => {
        await loadData();
      }, 1000);
    } catch (error) {
      console.error('Error distributing ballots:', error);
      setMessage({ 
        type: 'error', 
        text: `Failed to distribute ballots: ${error.response?.data?.detail || error.message}` 
      });
    } finally {
      setProcessingElection(null);
    }
  };

  const handleCalculateResults = async (electionId) => {
    try {
      setProcessingElection(electionId);
      setMessage({ type: '', text: '' });
      
      console.log('Calculating results for election:', electionId);
      const result = await apiService.calculateResults(electionId);
      console.log('Calculation result:', result);
      
      setMessage({ 
        type: 'success', 
        text: 'Results calculated successfully! Election completed.' 
      });
      
      // Immediately update the election status in local state
      setElections(prevElections => 
        prevElections.map(election => 
          election.election_id === electionId 
            ? { ...election, status: 'completed' }
            : election
        )
      );
      
      // Clear success message after 5 seconds
      setTimeout(() => setMessage({ type: '', text: '' }), 5000);
      
      // Reload data after a longer delay to ensure backend update completed
      setTimeout(async () => {
        console.log('Reloading data after status update...');
        await loadData();
      }, 3000);
    } catch (error) {
      console.error('Error calculating results:', error);
      setMessage({ 
        type: 'error', 
        text: `Failed to calculate results: ${error.response?.data?.detail || error.message}` 
      });
    } finally {
      setProcessingElection(null);
    }
  };

  const handleDeleteElection = async (electionId, electionTitle) => {
    // Confirm deletion
    if (!window.confirm(`Are you sure you want to delete the election "${electionTitle}"? This action cannot be undone and will delete all related ballots, votes, and results.`)) {
      return;
    }

    try {
      setProcessingElection(electionId);
      setMessage({ type: '', text: '' });
      
      console.log('Deleting election:', electionId);
      const result = await apiService.deleteElection(electionId);
      console.log('Delete result:', result);
      
      setMessage({ 
        type: 'success', 
        text: `Election "${electionTitle}" deleted successfully!` 
      });
      
      // Immediately remove the election from local state
      setElections(prevElections => 
        prevElections.filter(election => election.election_id !== electionId)
      );
      
      // Clear success message after 5 seconds
      setTimeout(() => setMessage({ type: '', text: '' }), 5000);
      
      // Also reload data to ensure consistency
      setTimeout(async () => {
        await loadData();
      }, 1000);
    } catch (error) {
      console.error('Error deleting election:', error);
      setMessage({ 
        type: 'error', 
        text: `Failed to delete election: ${error.response?.data?.detail || error.message}` 
      });
    } finally {
      setProcessingElection(null);
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'created': return 'default';
      case 'active': return 'success';
      case 'completed': return 'primary';
      default: return 'default';
    }
  };

  if (loading) {
    return (
      <Container maxWidth="lg">
        <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: '50vh' }}>
          <CircularProgress size={60} />
        </Box>
      </Container>
    );
  }

  return (
    <Container maxWidth="lg">
      <Box sx={{ py: 4 }}>
        <Typography variant="h3" component="h1" gutterBottom>
          Admin Dashboard
        </Typography>
        <Typography variant="h6" color="text.secondary" sx={{ mb: 4 }}>
          Manage elections, view statistics, and monitor the voting system
        </Typography>

        {/* Statistics Cards */}
        <Grid container spacing={3} sx={{ mb: 4 }}>
          <Grid item xs={12} sm={6} md={3}>
            <Card>
              <CardContent sx={{ textAlign: 'center' }}>
                <People sx={{ fontSize: 40, color: 'primary.main', mb: 1 }} />
                <Typography variant="h4" component="div">
                  {stats.total_voters || 0}
                </Typography>
                <Typography color="text.secondary">
                  Registered Voters
                </Typography>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <Card>
              <CardContent sx={{ textAlign: 'center' }}>
                <HowToVote sx={{ fontSize: 40, color: 'success.main', mb: 1 }} />
                <Typography variant="h4" component="div">
                  {stats.total_elections || 0}
                </Typography>
                <Typography color="text.secondary">
                  Total Elections
                </Typography>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <Card>
              <CardContent sx={{ textAlign: 'center' }}>
                <BarChart sx={{ fontSize: 40, color: 'warning.main', mb: 1 }} />
                <Typography variant="h4" component="div">
                  {stats.total_votes || 0}
                </Typography>
                <Typography color="text.secondary">
                  Votes Cast
                </Typography>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <Card>
              <CardContent sx={{ textAlign: 'center' }}>
                <Email sx={{ fontSize: 40, color: 'info.main', mb: 1 }} />
                <Typography variant="h4" component="div">
                  {stats.total_results || 0}
                </Typography>
                <Typography color="text.secondary">
                  Results Published
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        </Grid>

        {/* Elections Management */}
        <Card>
          <CardContent>
            <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
              <Typography variant="h5" component="h2">
                Elections Management
              </Typography>
              <Box sx={{ display: 'flex', gap: 1 }}>
                <Button
                  variant="outlined"
                  startIcon={<Refresh />}
                  onClick={loadData}
                  disabled={loading}
                >
                  Refresh
                </Button>
                <Button
                  variant="contained"
                  startIcon={<Add />}
                  onClick={() => setCreateDialogOpen(true)}
                >
                  Create Election
                </Button>
              </Box>
            </Box>

            {/* Message Display */}
            {message.text && (
              <Alert severity={message.type} sx={{ mb: 3 }}>
                {message.text}
              </Alert>
            )}

            {elections.length === 0 ? (
              <Alert severity="info">
                No elections found. Create your first election to get started.
              </Alert>
            ) : (
              <List>
                {elections.map((election) => (
                  <ListItem key={election.election_id} divider>
                    <ListItemText
                      primary={election.title}
                      secondary={
                        <Box>
                          <Typography variant="body2" color="text.secondary">
                            {election.description}
                          </Typography>
                          <Box sx={{ mt: 1, display: 'flex', gap: 1, flexWrap: 'wrap' }}>
                            <Chip
                              label={election.status}
                              color={getStatusColor(election.status)}
                              size="small"
                            />
                            <Chip
                              label={`${election.ballots_sent || 0} ballots sent`}
                              variant="outlined"
                              size="small"
                            />
                            <Chip
                              label={`${election.votes_cast || 0} votes cast`}
                              variant="outlined"
                              size="small"
                            />
                          </Box>
                        </Box>
                      }
                    />
                    <ListItemSecondaryAction>
                      <Box sx={{ display: 'flex', gap: 1 }}>
                        <IconButton
                          onClick={() => navigate(`/results/${election.election_id}`)}
                          color="primary"
                        >
                          <Visibility />
                        </IconButton>
                        {election.status === 'created' && (
                          <>
                            <IconButton
                              onClick={() => handleDistributeBallots(election.election_id)}
                              color="success"
                              disabled={processingElection === election.election_id}
                            >
                              {processingElection === election.election_id ? (
                                <CircularProgress size={20} />
                              ) : (
                                <PlayArrow />
                              )}
                            </IconButton>
                            <IconButton
                              onClick={() => handleDeleteElection(election.election_id, election.title)}
                              color="error"
                              disabled={processingElection === election.election_id}
                            >
                              {processingElection === election.election_id ? (
                                <CircularProgress size={20} />
                              ) : (
                                <Delete />
                              )}
                            </IconButton>
                          </>
                        )}
                        {election.status === 'active' && (
                          <IconButton
                            onClick={() => handleCalculateResults(election.election_id)}
                            color="warning"
                            disabled={processingElection === election.election_id}
                          >
                            {processingElection === election.election_id ? (
                              <CircularProgress size={20} />
                            ) : (
                              <Stop />
                            )}
                          </IconButton>
                        )}
                      </Box>
                    </ListItemSecondaryAction>
                  </ListItem>
                ))}
              </List>
            )}
          </CardContent>
        </Card>

        {/* Create Election Dialog */}
        <Dialog open={createDialogOpen} onClose={() => setCreateDialogOpen(false)} maxWidth="md" fullWidth>
          <DialogTitle>Create New Election</DialogTitle>
          <DialogContent>
            <Box sx={{ pt: 2 }}>
              <TextField
                fullWidth
                label="Election Title"
                value={newElection.title}
                onChange={(e) => setNewElection({ ...newElection, title: e.target.value })}
                sx={{ mb: 2 }}
              />
              <TextField
                fullWidth
                label="Description"
                multiline
                rows={3}
                value={newElection.description}
                onChange={(e) => setNewElection({ ...newElection, description: e.target.value })}
                sx={{ mb: 2 }}
              />
              <Typography variant="h6" gutterBottom>
                Questions
              </Typography>
              {newElection.questions.map((question, qIndex) => (
                <Paper key={qIndex} sx={{ p: 2, mb: 2 }}>
                  <TextField
                    fullWidth
                    label={`Question ${qIndex + 1}`}
                    value={question.question}
                    onChange={(e) => {
                      const newQuestions = [...newElection.questions];
                      newQuestions[qIndex].question = e.target.value;
                      setNewElection({ ...newElection, questions: newQuestions });
                    }}
                    sx={{ mb: 2 }}
                  />
                  <Grid container spacing={2}>
                    {question.options.map((option, oIndex) => (
                      <Grid item xs={6} key={oIndex}>
                        <TextField
                          fullWidth
                          label={`Option ${oIndex + 1}`}
                          value={option}
                          onChange={(e) => {
                            const newQuestions = [...newElection.questions];
                            newQuestions[qIndex].options[oIndex] = e.target.value;
                            setNewElection({ ...newElection, questions: newQuestions });
                          }}
                        />
                      </Grid>
                    ))}
                  </Grid>
                </Paper>
              ))}
            </Box>
          </DialogContent>
          <DialogActions>
            <Button onClick={() => setCreateDialogOpen(false)}>Cancel</Button>
            <Button onClick={handleCreateElection} variant="contained">
              Create Election
            </Button>
          </DialogActions>
        </Dialog>
      </Box>
    </Container>
  );
};

export default AdminDashboard;
