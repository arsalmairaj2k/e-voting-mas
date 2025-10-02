import React, { useState } from 'react';
import {
  Container,
  Typography,
  Box,
  Card,
  CardContent,
  TextField,
  Button,
  Alert,
  CircularProgress,
  Grid,
  Paper,
} from '@mui/material';
import {
  PersonAdd,
  CheckCircle,
  Error,
} from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';
import { apiService } from '../services/api';

const VoterRegistration = () => {
  const navigate = useNavigate();
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    id_number: '',
    phone: '',
    address: '',
    date_of_birth: '',
  });
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState({ type: '', text: '' });

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setMessage({ type: '', text: '' });

    try {
      console.log('Sending registration data:', formData);
      const result = await apiService.registerVoter(formData);
      console.log('Registration result:', result);
      
      if (result.success) {
        setMessage({
          type: 'success',
          text: `Registration successful! Your voter ID is: ${result.voter_id}`,
        });
        
        // Reset form
        setFormData({
          name: '',
          email: '',
          id_number: '',
          phone: '',
          address: '',
          date_of_birth: '',
        });

        // Redirect to home after 3 seconds
        setTimeout(() => {
          navigate('/');
        }, 3000);
      } else {
        console.log('Registration failed:', result.message);
        setMessage({
          type: 'error',
          text: result.message || 'Registration failed. Please try again.',
        });
      }
    } catch (error) {
      console.error('Registration error:', error);
      setMessage({
        type: 'error',
        text: 'Registration failed. Please check your information and try again.',
      });
    } finally {
      setLoading(false);
    }
  };

  return (
    <Container maxWidth="md">
      <Box sx={{ py: 4 }}>
        <Typography variant="h3" component="h1" textAlign="center" gutterBottom>
          Voter Registration
        </Typography>
        <Typography variant="h6" textAlign="center" color="text.secondary" sx={{ mb: 4 }}>
          Register to participate in our secure E-Voting system
        </Typography>

        <Grid container spacing={4} sx={{ justifyContent: 'center' }}>
          <Grid item xs={12} md={8}>
            <Card>
              <CardContent sx={{ p: 4 }}>
                <Box sx={{ display: 'flex', alignItems: 'center', mb: 3 }}>
                  <PersonAdd sx={{ mr: 2, color: 'primary.main' }} />
                  <Typography variant="h5" component="h2">
                    Registration Form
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

                <Box component="form" onSubmit={handleSubmit}>
                  <Grid container spacing={3}>
                    <Grid item xs={12} sm={6}>
                      <TextField
                        fullWidth
                        label="Full Name"
                        name="name"
                        value={formData.name}
                        onChange={handleChange}
                        required
                        disabled={loading}
                        helperText="Enter your full legal name"
                      />
                    </Grid>
                    <Grid item xs={12} sm={6}>
                      <TextField
                        fullWidth
                        label="Email Address"
                        name="email"
                        type="email"
                        value={formData.email}
                        onChange={handleChange}
                        required
                        disabled={loading}
                        helperText="We'll send your ballot to this email"
                      />
                    </Grid>
                    <Grid item xs={12} sm={6}>
                      <TextField
                        fullWidth
                        label="ID Number"
                        name="id_number"
                        value={formData.id_number}
                        onChange={handleChange}
                        required
                        disabled={loading}
                        helperText="Your unique identification number"
                      />
                    </Grid>
                    <Grid item xs={12} sm={6}>
                      <TextField
                        fullWidth
                        label="Date of Birth"
                        name="date_of_birth"
                        type="date"
                        value={formData.date_of_birth}
                        onChange={handleChange}
                        required
                        disabled={loading}
                        InputLabelProps={{
                          shrink: true,
                        }}
                        helperText="Your date of birth (MM/DD/YYYY)"
                      />
                    </Grid>
                    <Grid item xs={12} sm={6}>
                      <TextField
                        fullWidth
                        label="Phone Number"
                        name="phone"
                        value={formData.phone}
                        onChange={handleChange}
                        required
                        disabled={loading}
                        helperText="Format: +1-XXX-XXX-XXXX"
                      />
                    </Grid>
                    <Grid item xs={12}>
                      <TextField
                        fullWidth
                        label="Address"
                        name="address"
                        value={formData.address}
                        onChange={handleChange}
                        required
                        multiline
                        rows={3}
                        disabled={loading}
                        helperText="Your complete residential address"
                      />
                    </Grid>
                  </Grid>

                  <Box sx={{ mt: 4, display: 'flex', gap: 2 }}>
                    <Button
                      type="submit"
                      variant="contained"
                      size="large"
                      disabled={loading}
                      sx={{ flexGrow: 1 }}
                    >
                      {loading ? (
                        <>
                          <CircularProgress size={20} sx={{ mr: 1 }} />
                          Registering...
                        </>
                      ) : (
                        'Register to Vote'
                      )}
                    </Button>
                    <Button
                      variant="outlined"
                      size="large"
                      onClick={() => navigate('/')}
                      disabled={loading}
                    >
                      Cancel
                    </Button>
                  </Box>
                </Box>
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} md={4}>
            <Grid container spacing={2}>
              <Grid item xs={12}>
                <Paper sx={{ p: 3, height: 'fit-content' }}>
                  <Typography variant="h6" gutterBottom>
                    Registration Requirements
                  </Typography>
                  <Box component="ul" sx={{ pl: 2, m: 0 }}>
                    <Typography component="li" variant="body2" sx={{ mb: 1 }}>
                      Valid email address
                    </Typography>
                    <Typography component="li" variant="body2" sx={{ mb: 1 }}>
                      Unique identification number
                    </Typography>
                    <Typography component="li" variant="body2" sx={{ mb: 1 }}>
                      Complete contact information
                    </Typography>
                    <Typography component="li" variant="body2" sx={{ mb: 1 }}>
                      Real residential address
                    </Typography>
                  </Box>
                </Paper>
              </Grid>

              <Grid item xs={12}>
                <Paper sx={{ p: 3, height: 'fit-content' }}>
                  <Typography variant="h6" gutterBottom>
                    What Happens Next?
                  </Typography>
                  <Box component="ol" sx={{ pl: 2, m: 0 }}>
                    <Typography component="li" variant="body2" sx={{ mb: 1 }}>
                      AI validation of your information
                    </Typography>
                    <Typography component="li" variant="body2" sx={{ mb: 1 }}>
                      Confirmation email sent
                    </Typography>
                    <Typography component="li" variant="body2" sx={{ mb: 1 }}>
                      Ballot sent when elections are active
                    </Typography>
                    <Typography component="li" variant="body2" sx={{ mb: 1 }}>
                      Secure voting through unique links
                    </Typography>
                  </Box>
                </Paper>
              </Grid>
            </Grid>
          </Grid>
        </Grid>
      </Box>
    </Container>
  );
};

export default VoterRegistration;
