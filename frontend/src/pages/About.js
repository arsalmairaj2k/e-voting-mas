import React from 'react';
import {
  Container,
  Typography,
  Box,
  Card,
  CardContent,
  Grid,
  Paper,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  Chip,
} from '@mui/material';
import {
  Security,
  Speed,
  CheckCircle,
  HowToVote,
  AdminPanelSettings,
  BarChart,
  Email,
  Psychology,
} from '@mui/icons-material';

const About = () => {
  const features = [
    {
      icon: <Psychology />,
      title: 'AI-Powered Validation',
      description: 'Advanced AI validation using Google Gemini to detect and prevent fraudulent registrations.',
    },
    {
      icon: <Security />,
      title: 'Secure Voting',
      description: 'End-to-end encryption, unique ballot tokens, and vote integrity verification.',
    },
    {
      icon: <Speed />,
      title: 'Real-time Results',
      description: 'Instant result calculation with beautiful visualizations and interactive charts.',
    },
    {
      icon: <CheckCircle />,
      title: 'Audit Trail',
      description: 'Complete voting history, duplicate prevention, and transparent audit logs.',
    },
  ];

  const technologies = [
    { name: 'React', category: 'Frontend' },
    { name: 'Material-UI', category: 'Frontend' },
    { name: 'Recharts', category: 'Frontend' },
    { name: 'Python', category: 'Backend' },
    { name: 'CrewAI', category: 'Backend' },
    { name: 'Google Gemini AI', category: 'AI' },
    { name: 'Firebase', category: 'Database' },
    { name: 'SendGrid', category: 'Email' },
  ];

  const workflow = [
    'Voter registers with AI validation',
    'Admin creates election with questions',
    'Unique ballots distributed via email',
    'Voters cast votes securely online',
    'Results calculated and visualized',
    'Results announced to all participants',
  ];

  return (
    <Container maxWidth="lg">
      <Box sx={{ py: 4 }}>
        <Typography variant="h3" component="h1" textAlign="center" gutterBottom>
          About E-Voting System
        </Typography>
        <Typography variant="h6" textAlign="center" color="text.secondary" sx={{ mb: 6 }}>
          A modern, secure, and transparent electronic voting platform
        </Typography>

        {/* Overview */}
        <Card sx={{ mb: 4 }}>
          <CardContent>
            <Typography variant="h4" component="h2" gutterBottom>
              System Overview
            </Typography>
            <Typography variant="body1" paragraph>
              The E-Voting System is a comprehensive electronic voting platform designed for secure, 
              transparent, and efficient democratic processes. Built with modern technologies and 
              AI-powered validation, it ensures the integrity of every vote while providing a 
              user-friendly experience for both voters and administrators.
            </Typography>
            <Typography variant="body1" paragraph>
              Our system uses a multi-agent architecture powered by CrewAI, where specialized 
              agents handle different aspects of the voting process: voter registration, ballot 
              distribution, vote collection, and result announcement. Each agent operates 
              autonomously while maintaining coordination through secure APIs.
            </Typography>
          </CardContent>
        </Card>

        {/* Features */}
        <Typography variant="h4" component="h2" textAlign="center" gutterBottom sx={{ mb: 4 }}>
          Key Features
        </Typography>
        <Grid container spacing={3} sx={{ mb: 6 }}>
          {features.map((feature, index) => (
            <Grid item xs={12} md={6} key={index}>
              <Card sx={{ height: '100%' }}>
                <CardContent>
                  <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                    <Box sx={{ color: 'primary.main', mr: 2 }}>
                      {feature.icon}
                    </Box>
                    <Typography variant="h6" component="h3">
                      {feature.title}
                    </Typography>
                  </Box>
                  <Typography variant="body2" color="text.secondary">
                    {feature.description}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
          ))}
        </Grid>

        {/* Technology Stack */}
        <Grid container spacing={4} sx={{ mb: 6 }}>
          <Grid item xs={12} md={6}>
            <Paper sx={{ p: 3 }}>
              <Typography variant="h5" component="h3" gutterBottom>
                Technology Stack
              </Typography>
              <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1 }}>
                {technologies.map((tech, index) => (
                  <Chip
                    key={index}
                    label={tech.name}
                    color={tech.category === 'Frontend' ? 'primary' : 
                           tech.category === 'Backend' ? 'secondary' : 'success'}
                    variant="outlined"
                  />
                ))}
              </Box>
            </Paper>
          </Grid>

          <Grid item xs={12} md={6}>
            <Paper sx={{ p: 3 }}>
              <Typography variant="h5" component="h3" gutterBottom>
                Voting Workflow
              </Typography>
              <List dense>
                {workflow.map((step, index) => (
                  <ListItem key={index}>
                    <ListItemIcon>
                      <Box
                        sx={{
                          width: 24,
                          height: 24,
                          borderRadius: '50%',
                          backgroundColor: 'primary.main',
                          color: 'white',
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'center',
                          fontSize: '0.875rem',
                          fontWeight: 'bold',
                        }}
                      >
                        {index + 1}
                      </Box>
                    </ListItemIcon>
                    <ListItemText primary={step} />
                  </ListItem>
                ))}
              </List>
            </Paper>
          </Grid>
        </Grid>

        {/* System Architecture */}
        <Card sx={{ mb: 4 }}>
          <CardContent>
            <Typography variant="h4" component="h2" gutterBottom>
              System Architecture
            </Typography>
            <Grid container spacing={3}>
              <Grid item xs={12} md={6}>
                <Typography variant="h6" gutterBottom>
                  Multi-Agent System
                </Typography>
                <List dense>
                  <ListItem>
                    <ListItemIcon><HowToVote /></ListItemIcon>
                    <ListItemText primary="Voter Registration Agent" secondary="AI validation and voter management" />
                  </ListItem>
                  <ListItem>
                    <ListItemIcon><Email /></ListItemIcon>
                    <ListItemText primary="Ballot Distributor Agent" secondary="Election creation and ballot distribution" />
                  </ListItem>
                  <ListItem>
                    <ListItemIcon><CheckCircle /></ListItemIcon>
                    <ListItemText primary="Vote Collector Agent" secondary="Secure vote collection and validation" />
                  </ListItem>
                  <ListItem>
                    <ListItemIcon><BarChart /></ListItemIcon>
                    <ListItemText primary="Result Announcer Agent" secondary="Result calculation and announcement" />
                  </ListItem>
                </List>
              </Grid>
              <Grid item xs={12} md={6}>
                <Typography variant="h6" gutterBottom>
                  Security Features
                </Typography>
                <List dense>
                  <ListItem>
                    <ListItemIcon><Security /></ListItemIcon>
                    <ListItemText primary="Unique Ballot Tokens" secondary="One-time use voting links" />
                  </ListItem>
                  <ListItem>
                    <ListItemIcon><Psychology /></ListItemIcon>
                    <ListItemText primary="AI Fraud Detection" secondary="Smart validation of voter data" />
                  </ListItem>
                  <ListItem>
                    <ListItemIcon><CheckCircle /></ListItemIcon>
                    <ListItemText primary="Vote Integrity" secondary="Hash-based verification" />
                  </ListItem>
                  <ListItem>
                    <ListItemIcon><AdminPanelSettings /></ListItemIcon>
                    <ListItemText primary="Audit Trail" secondary="Complete voting history" />
                  </ListItem>
                </List>
              </Grid>
            </Grid>
          </CardContent>
        </Card>

        {/* Statistics */}
        <Card>
          <CardContent>
            <Typography variant="h4" component="h2" gutterBottom>
              Current System Statistics
            </Typography>
            <Grid container spacing={3}>
              <Grid item xs={6} md={3}>
                <Box sx={{ textAlign: 'center' }}>
                  <Typography variant="h3" color="primary">5</Typography>
                  <Typography variant="body2">Registered Voters</Typography>
                </Box>
              </Grid>
              <Grid item xs={6} md={3}>
                <Box sx={{ textAlign: 'center' }}>
                  <Typography variant="h3" color="success.main">5</Typography>
                  <Typography variant="body2">Active Elections</Typography>
                </Box>
              </Grid>
              <Grid item xs={6} md={3}>
                <Box sx={{ textAlign: 'center' }}>
                  <Typography variant="h3" color="warning.main">5</Typography>
                  <Typography variant="body2">Votes Cast</Typography>
                </Box>
              </Grid>
              <Grid item xs={6} md={3}>
                <Box sx={{ textAlign: 'center' }}>
                  <Typography variant="h3" color="info.main">3</Typography>
                  <Typography variant="body2">Results Published</Typography>
                </Box>
              </Grid>
            </Grid>
          </CardContent>
        </Card>
      </Box>
    </Container>
  );
};

export default About;
