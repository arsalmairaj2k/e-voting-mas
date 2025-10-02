import React from 'react';
import {
  Container,
  Typography,
  Box,
  Card,
  CardContent,
  Grid,
  Button,
  Paper,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
} from '@mui/material';
import {
  HowToVote,
  PersonAdd,
  AdminPanelSettings,
  BarChart,
  Security,
  Speed,
  CheckCircle,
} from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';

const Home = () => {
  const navigate = useNavigate();

  const features = [
    {
      icon: <Security />,
      title: 'Secure Voting',
      description: 'Advanced encryption and AI-powered fraud detection ensure vote integrity.',
    },
    {
      icon: <Speed />,
      title: 'Real-time Results',
      description: 'Instant result calculation with beautiful visualizations and charts.',
    },
    {
      icon: <CheckCircle />,
      title: 'Verified Process',
      description: 'Complete audit trail and duplicate vote prevention for transparency.',
    },
  ];

  const steps = [
    'Register as a voter with AI validation',
    'Receive your unique ballot via email',
    'Cast your vote securely online',
    'View real-time results and statistics',
  ];

  return (
    <Container maxWidth="lg">
      {/* Hero Section */}
      <Box
        sx={{
          textAlign: 'center',
          py: 8,
          background: 'linear-gradient(135deg, #1976d2 0%, #42a5f5 100%)',
          borderRadius: 3,
          color: 'white',
          mb: 6,
        }}
      >
        <HowToVote sx={{ fontSize: 80, mb: 2 }} />
        <Typography variant="h2" component="h1" gutterBottom>
          Secure E-Voting System
        </Typography>
        <Typography variant="h5" sx={{ mb: 4, opacity: 0.9 }}>
          Modern, secure, and transparent electronic voting powered by AI
        </Typography>
        <Box sx={{ display: 'flex', gap: 2, justifyContent: 'center', flexWrap: 'wrap' }}>
          <Button
            variant="contained"
            size="large"
            onClick={() => navigate('/register')}
            sx={{
              backgroundColor: 'white',
              color: '#1976d2',
              '&:hover': { backgroundColor: '#f5f5f5' },
            }}
          >
            Register to Vote
          </Button>
          <Button
            variant="outlined"
            size="large"
            onClick={() => navigate('/admin')}
            sx={{
              borderColor: 'white',
              color: 'white',
              '&:hover': { borderColor: 'white', backgroundColor: 'rgba(255,255,255,0.1)' },
            }}
          >
            Dashboard
          </Button>
        </Box>
      </Box>

      {/* Features Section */}
      <Typography variant="h3" component="h2" textAlign="center" gutterBottom sx={{ mb: 4 }}>
        Why Choose Our E-Voting System?
      </Typography>
      <Grid container spacing={2} sx={{ mb: 6, justifyContent: 'center' }}>
        {features.map((feature, index) => (
          <Grid item xs={12} sm={6} md={4} key={index} sx={{ minWidth: '300px', maxWidth: '350px' }}>
            <Card sx={{ height: '100%', textAlign: 'center' }}>
              <CardContent sx={{ p: 3 }}>
                <Box sx={{ color: 'primary.main', mb: 2 }}>
                  {React.cloneElement(feature.icon, { sx: { fontSize: 48 } })}
                </Box>
                <Typography variant="h5" component="h3" gutterBottom>
                  {feature.title}
                </Typography>
                <Typography variant="body1" color="text.secondary">
                  {feature.description}
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>

      {/* How It Works Section */}
      <Grid container spacing={4} sx={{ justifyContent: 'center' }}>
        <Grid item xs={12} md={5}>
          <Paper sx={{ p: 4, height: '100%' }}>
            <Typography variant="h4" component="h3" gutterBottom textAlign="center">
              How It Works
            </Typography>
            <List>
              {steps.map((step, index) => (
                <ListItem key={index} sx={{ px: 0 }}>
                  <ListItemIcon>
                    <Box
                      sx={{
                        width: 32,
                        height: 32,
                        borderRadius: '50%',
                        backgroundColor: 'primary.main',
                        color: 'white',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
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

        <Grid item xs={12} md={5}>
          <Paper sx={{ p: 4, height: '100%' }}>
            <Typography variant="h4" component="h3" gutterBottom textAlign="center">
              System Statistics
            </Typography>
            <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
              <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
                <Typography variant="body1">Registered Voters:</Typography>
                <Typography variant="h6" color="primary">5</Typography>
              </Box>
              <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
                <Typography variant="body1">Active Elections:</Typography>
                <Typography variant="h6" color="primary">5</Typography>
              </Box>
              <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
                <Typography variant="body1">Votes Cast:</Typography>
                <Typography variant="h6" color="primary">5</Typography>
              </Box>
              <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
                <Typography variant="body1">Results Published:</Typography>
                <Typography variant="h6" color="primary">3</Typography>
              </Box>
            </Box>
            <Button
              variant="contained"
              fullWidth
              sx={{ mt: 3 }}
              onClick={() => navigate('/admin')}
              startIcon={<BarChart />}
            >
              View Detailed Statistics
            </Button>
          </Paper>
        </Grid>
      </Grid>

      {/* Call to Action */}
      <Box sx={{ textAlign: 'center', mt: 6, py: 4 }}>
        <Typography variant="h4" component="h3" gutterBottom>
          Ready to Participate?
        </Typography>
        <Typography variant="body1" color="text.secondary" sx={{ mb: 3 }}>
          Join our secure voting system and make your voice heard
        </Typography>
        <Button
          variant="contained"
          size="large"
          onClick={() => navigate('/register')}
          startIcon={<PersonAdd />}
        >
          Register Now
        </Button>
      </Box>
    </Container>
  );
};

export default Home;
