import React, { useState, useEffect } from 'react';
import {
  Container,
  Typography,
  Box,
  Card,
  CardContent,
  Grid,
  Button,
  Alert,
  CircularProgress,
  Chip,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
  Divider,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
} from '@mui/material';
import {
  Psychology,
  Groups,
  AdminPanelSettings,
  BarChart,
  PlayArrow,
  Stop,
  Refresh,
  SmartToy,
  AccountTree,
  Timeline,
} from '@mui/icons-material';
import { apiService } from '../services/api';

const CrewAIDashboard = () => {
  const [crewStatus, setCrewStatus] = useState(null);
  const [loading, setLoading] = useState(true);
  const [workflowRunning, setWorkflowRunning] = useState(false);
  const [message, setMessage] = useState({ type: '', text: '' });
  const [workflowDialogOpen, setWorkflowDialogOpen] = useState(false);
  const [selectedWorkflow, setSelectedWorkflow] = useState('');
  const [workflowResult, setWorkflowResult] = useState(null);

  useEffect(() => {
    loadCrewStatus();
  }, []);

  const loadCrewStatus = async () => {
    try {
      const status = await apiService.getCrewAIStatus();
      setCrewStatus(status);
    } catch (error) {
      console.error('Error loading CrewAI status:', error);
      setMessage({
        type: 'error',
        text: 'Failed to load CrewAI status. Make sure the backend is running.',
      });
    } finally {
      setLoading(false);
    }
  };

  const runCompleteElectionWorkflow = async () => {
    setWorkflowRunning(true);
    setMessage({ type: '', text: '' });

    const electionData = {
      title: 'CrewAI Automated Election 2024',
      description: 'Fully automated election managed by AI agents working together',
      questions: [
        {
          question: 'Which AI agent performed best in this demonstration?',
          options: ['Voter Registrar', 'Election Admin', 'Vote Supervisor', 'Results Analyst']
        },
        {
          question: 'What should be the next CrewAI feature to implement?',
          options: ['Advanced Analytics', 'Real-time Monitoring', 'Fraud Detection', 'Voter Engagement']
        }
      ]
    };

    try {
      const result = await apiService.runCompleteElectionWorkflow(electionData);
      setWorkflowResult(result);
      setMessage({
        type: 'success',
        text: 'CrewAI complete election workflow executed successfully!',
      });
    } catch (error) {
      console.error('Error running workflow:', error);
      setMessage({
        type: 'error',
        text: `Workflow failed: ${error.response?.data?.detail || error.message}`,
      });
    } finally {
      setWorkflowRunning(false);
    }
  };

  const runElectionMonitoring = async () => {
    // This would monitor an existing election
    setMessage({
      type: 'info',
      text: 'Election monitoring workflow would track an active election in real-time.',
    });
  };

  const getAgentStatusColor = (status) => {
    switch (status) {
      case 'ready': return 'success';
      case 'busy': return 'warning';
      case 'error': return 'error';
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
        {/* Header */}
        <Box sx={{ textAlign: 'center', mb: 4 }}>
          <SmartToy sx={{ fontSize: 60, color: 'primary.main', mb: 2 }} />
          <Typography variant="h3" component="h1" gutterBottom>
            CrewAI Orchestration Dashboard
          </Typography>
          <Typography variant="h6" color="text.secondary">
            Multi-Agent AI System for Autonomous Election Management
          </Typography>
        </Box>

        {/* Message Display */}
        {message.text && (
          <Alert severity={message.type} sx={{ mb: 3 }}>
            {message.text}
          </Alert>
        )}

        {/* System Status */}
        <Grid container spacing={3} sx={{ mb: 4 }}>
          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                  <AccountTree sx={{ mr: 1, color: 'primary.main' }} />
                  <Typography variant="h6">System Status</Typography>
                </Box>
                <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                  <Chip 
                    label={crewStatus?.status || 'Unknown'} 
                    color={crewStatus?.status === 'active' ? 'success' : 'default'}
                    sx={{ mr: 1 }}
                  />
                  <Button
                    variant="outlined"
                    size="small"
                    startIcon={<Refresh />}
                    onClick={loadCrewStatus}
                  >
                    Refresh
                  </Button>
                </Box>
                <Typography variant="body2" color="text.secondary">
                  CrewAI orchestration system is {crewStatus?.status || 'unknown'}
                </Typography>
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                  <Timeline sx={{ mr: 1, color: 'primary.main' }} />
                  <Typography variant="h6">Available Workflows</Typography>
                </Box>
                <List dense>
                  {crewStatus?.workflows_available?.map((workflow, index) => (
                    <ListItem key={index}>
                      <ListItemIcon>
                        <PlayArrow color="success" />
                      </ListItemIcon>
                      <ListItemText 
                        primary={workflow.replace('_', ' ').toUpperCase()}
                        secondary="Ready to execute"
                      />
                    </ListItem>
                  ))}
                </List>
              </CardContent>
            </Card>
          </Grid>
        </Grid>

        {/* AI Agents Status */}
        <Card sx={{ mb: 4 }}>
          <CardContent>
            <Typography variant="h6" gutterBottom>
              AI Agents Status
            </Typography>
            <Grid container spacing={2}>
              {crewStatus?.agents && Object.entries(crewStatus.agents).map(([agentName, status]) => (
                <Grid item xs={12} sm={6} md={3} key={agentName}>
                  <Card variant="outlined">
                    <CardContent sx={{ textAlign: 'center', py: 2 }}>
                      <Psychology sx={{ fontSize: 40, color: 'primary.main', mb: 1 }} />
                      <Typography variant="subtitle1" gutterBottom>
                        {agentName.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase())}
                      </Typography>
                      <Chip 
                        label={status} 
                        color={getAgentStatusColor(status)}
                        size="small"
                      />
                    </CardContent>
                  </Card>
                </Grid>
              ))}
            </Grid>
          </CardContent>
        </Card>

        {/* Workflow Controls */}
        <Card>
          <CardContent>
            <Typography variant="h6" gutterBottom>
              CrewAI Workflows
            </Typography>
            <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
              Execute multi-agent workflows where AI agents collaborate autonomously
            </Typography>

            <Grid container spacing={2}>
              <Grid item xs={12} md={4}>
                <Card variant="outlined">
                  <CardContent>
                    <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                      <AdminPanelSettings sx={{ mr: 1, color: 'primary.main' }} />
                      <Typography variant="h6">Complete Election</Typography>
                    </Box>
                    <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                      Agents collaborate to create, manage, and complete an entire election workflow autonomously.
                    </Typography>
                    <Button
                      variant="contained"
                      fullWidth
                      startIcon={workflowRunning ? <CircularProgress size={20} /> : <PlayArrow />}
                      onClick={runCompleteElectionWorkflow}
                      disabled={workflowRunning}
                    >
                      {workflowRunning ? 'Running Workflow...' : 'Run Complete Election'}
                    </Button>
                  </CardContent>
                </Card>
              </Grid>

              <Grid item xs={12} md={4}>
                <Card variant="outlined">
                  <CardContent>
                    <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                      <Groups sx={{ mr: 1, color: 'primary.main' }} />
                      <Typography variant="h6">Voter Registration</Typography>
                    </Box>
                    <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                      AI agents work together to process multiple voter registrations with validation and verification.
                    </Typography>
                    <Button
                      variant="outlined"
                      fullWidth
                      startIcon={<PlayArrow />}
                      onClick={() => setMessage({ type: 'info', text: 'Voter registration workflow ready for batch processing.' })}
                    >
                      Run Voter Registration
                    </Button>
                  </CardContent>
                </Card>
              </Grid>

              <Grid item xs={12} md={4}>
                <Card variant="outlined">
                  <CardContent>
                    <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                      <BarChart sx={{ mr: 1, color: 'primary.main' }} />
                      <Typography variant="h6">Election Monitoring</Typography>
                    </Box>
                    <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                      Continuous monitoring and analysis of ongoing elections with real-time insights and security checks.
                    </Typography>
                    <Button
                      variant="outlined"
                      fullWidth
                      startIcon={<PlayArrow />}
                      onClick={runElectionMonitoring}
                    >
                      Run Monitoring
                    </Button>
                  </CardContent>
                </Card>
              </Grid>
            </Grid>
          </CardContent>
        </Card>

        {/* Workflow Result Display */}
        {workflowResult && (
          <Card sx={{ mt: 3 }}>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Workflow Result
              </Typography>
              <Box sx={{ bgcolor: 'grey.100', p: 2, borderRadius: 1 }}>
                <pre style={{ margin: 0, fontSize: '0.875rem', whiteSpace: 'pre-wrap' }}>
                  {JSON.stringify(workflowResult, null, 2)}
                </pre>
              </Box>
            </CardContent>
          </Card>
        )}
      </Box>
    </Container>
  );
};

export default CrewAIDashboard;
