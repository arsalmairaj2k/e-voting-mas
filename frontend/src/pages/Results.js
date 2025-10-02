import React, { useState, useEffect } from 'react';
import {
  Container,
  Typography,
  Box,
  Card,
  CardContent,
  Grid,
  Paper,
  CircularProgress,
  Alert,
  Chip,
  List,
  ListItem,
  ListItemText,
  Divider,
  Button,
} from '@mui/material';
import {
  BarChart,
  PieChart,
  Bar,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts';
import { useParams } from 'react-router-dom';
import { apiService } from '../services/api';

const Results = () => {
  const { electionId } = useParams();
  const [results, setResults] = useState(null);
  const [election, setElection] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042', '#8884D8'];

  useEffect(() => {
    loadResults();
  }, [electionId]);

  const loadResults = async () => {
    try {
      console.log('Loading results for election ID:', electionId);
      
      // First, try to get the election data
      const electionData = await apiService.getElection(electionId);
      console.log('Election data:', electionData);
      setElection(electionData);
      
      // Then try to get results
      try {
        const resultsData = await apiService.getResults(electionId);
        console.log('Results data:', resultsData);
        setResults(resultsData);
      } catch (resultsError) {
        console.log('No results found yet, need to calculate results first');
        // Results don't exist yet - this is normal for new elections
        setResults(null);
      }
    } catch (error) {
      console.error('Error loading election:', error);
      setError('Election not found. Please check the election ID.');
    } finally {
      setLoading(false);
    }
  };

  const calculateResults = async () => {
    try {
      setLoading(true);
      console.log('Calculating results for election:', electionId);
      await apiService.calculateResults(electionId);
      // Reload results after calculation
      await loadResults();
    } catch (error) {
      console.error('Error calculating results:', error);
      setError('Failed to calculate results. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const formatChartData = (question) => {
    return question.options.map((option, index) => ({
      name: option.option,
      votes: option.votes,
      percentage: option.percentage,
      fill: COLORS[index % COLORS.length],
    }));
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

  if (error) {
    return (
      <Container maxWidth="lg">
        <Box sx={{ py: 4 }}>
          <Alert severity="error">{error}</Alert>
        </Box>
      </Container>
    );
  }

  if (!results && election) {
    return (
      <Container maxWidth="lg">
        <Box sx={{ py: 4 }}>
          <Box sx={{ textAlign: 'center', mb: 4 }}>
            <BarChart sx={{ fontSize: 60, color: 'primary.main', mb: 2 }} />
            <Typography variant="h3" component="h1" gutterBottom>
              Election Results
            </Typography>
            <Typography variant="h5" color="text.secondary" gutterBottom>
              {election.title}
            </Typography>
          </Box>
          
          <Alert severity="info" sx={{ mb: 3 }}>
            Results have not been calculated for this election yet.
          </Alert>
          
          <Box sx={{ textAlign: 'center' }}>
            <Button
              variant="contained"
              size="large"
              onClick={calculateResults}
              disabled={loading}
              startIcon={loading ? <CircularProgress size={20} /> : <BarChart />}
            >
              {loading ? 'Calculating Results...' : 'Calculate Results'}
            </Button>
          </Box>
        </Box>
      </Container>
    );
  }

  if (!election) {
    return (
      <Container maxWidth="lg">
        <Box sx={{ py: 4 }}>
          <Alert severity="error">
            Election not found.
          </Alert>
        </Box>
      </Container>
    );
  }

  return (
    <Container maxWidth="lg">
      <Box sx={{ py: 4 }}>
        <Box sx={{ textAlign: 'center', mb: 4 }}>
          <BarChart sx={{ fontSize: 60, color: 'primary.main', mb: 2 }} />
          <Typography variant="h3" component="h1" gutterBottom>
            Election Results
          </Typography>
          <Typography variant="h5" color="text.secondary">
            {election.title}
          </Typography>
        </Box>

        {/* Summary Statistics */}
        <Grid container spacing={3} sx={{ mb: 4 }}>
          <Grid item xs={12} sm={6} md={3}>
            <Card>
              <CardContent sx={{ textAlign: 'center' }}>
                <Typography variant="h4" component="div" color="primary">
                  {results.total_votes}
                </Typography>
                <Typography color="text.secondary">
                  Total Votes
                </Typography>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <Card>
              <CardContent sx={{ textAlign: 'center' }}>
                <Typography variant="h4" component="div" color="success.main">
                  {results.voting_statistics?.voting_rate || 0}%
                </Typography>
                <Typography color="text.secondary">
                  Participation Rate
                </Typography>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <Card>
              <CardContent sx={{ textAlign: 'center' }}>
                <Typography variant="h4" component="div" color="info.main">
                  {results.voting_statistics?.total_ballots_sent || 0}
                </Typography>
                <Typography color="text.secondary">
                  Ballots Sent
                </Typography>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <Card>
              <CardContent sx={{ textAlign: 'center' }}>
                <Typography variant="h4" component="div" color="warning.main">
                  {results.questions?.length || 0}
                </Typography>
                <Typography color="text.secondary">
                  Questions
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        </Grid>

        {/* Question Results */}
        {results.questions?.map((question, index) => (
          <Card key={index} sx={{ mb: 4 }}>
            <CardContent>
              <Typography variant="h5" component="h3" gutterBottom>
                Question {index + 1}: {question.question_text}
              </Typography>
              
              <Grid container spacing={3}>
                {/* Bar Chart */}
                <Grid item xs={12} md={8}>
                  <Typography variant="h6" gutterBottom>
                    Vote Distribution
                  </Typography>
                  <ResponsiveContainer width="100%" height={300}>
                    <BarChart data={formatChartData(question)}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="name" />
                      <YAxis />
                      <Tooltip />
                      <Bar dataKey="votes" />
                    </BarChart>
                  </ResponsiveContainer>
                </Grid>

                {/* Pie Chart */}
                <Grid item xs={12} md={4}>
                  <Typography variant="h6" gutterBottom>
                    Percentage Breakdown
                  </Typography>
                  <ResponsiveContainer width="100%" height={300}>
                    <PieChart>
                      <Pie
                        data={formatChartData(question)}
                        cx="50%"
                        cy="50%"
                        labelLine={false}
                        label={({ name, percentage }) => `${name}: ${percentage}%`}
                        outerRadius={80}
                        fill="#8884d8"
                        dataKey="votes"
                      >
                        {formatChartData(question).map((entry, index) => (
                          <Cell key={`cell-${index}`} fill={entry.fill} />
                        ))}
                      </Pie>
                      <Tooltip />
                    </PieChart>
                  </ResponsiveContainer>
                </Grid>
              </Grid>

              {/* Detailed Results */}
              <Box sx={{ mt: 3 }}>
                <Typography variant="h6" gutterBottom>
                  Detailed Results
                </Typography>
                <List>
                  {question.options.map((option, optionIndex) => (
                    <React.Fragment key={optionIndex}>
                      <ListItem>
                        <ListItemText
                          primary={option.option}
                          secondary={`${option.votes} votes (${option.percentage}%)`}
                        />
                        {option.votes === question.winner?.votes && (
                          <Chip label="Winner" color="success" size="small" />
                        )}
                      </ListItem>
                      {optionIndex < question.options.length - 1 && <Divider />}
                    </React.Fragment>
                  ))}
                </List>
              </Box>

              {/* Winner Announcement */}
              {question.winner && (
                <Alert severity="success" sx={{ mt: 2 }}>
                  <Typography variant="h6">
                    Winner: {question.winner.option}
                  </Typography>
                  <Typography variant="body2">
                    {question.winner.votes} votes ({question.winner.percentage}%)
                  </Typography>
                </Alert>
              )}
            </CardContent>
          </Card>
        ))}

        {/* Voting Timeline */}
        {results.voting_statistics && (
          <Card>
            <CardContent>
              <Typography variant="h5" component="h3" gutterBottom>
                Voting Statistics
              </Typography>
              <Grid container spacing={2}>
                <Grid item xs={12} sm={6}>
                  <Typography variant="body1">
                    <strong>First Vote:</strong> {new Date(results.voting_statistics.first_vote).toLocaleString()}
                  </Typography>
                </Grid>
                <Grid item xs={12} sm={6}>
                  <Typography variant="body1">
                    <strong>Last Vote:</strong> {new Date(results.voting_statistics.last_vote).toLocaleString()}
                  </Typography>
                </Grid>
                <Grid item xs={12} sm={6}>
                  <Typography variant="body1">
                    <strong>Voting Duration:</strong> {results.voting_statistics.voting_duration_hours} hours
                  </Typography>
                </Grid>
                <Grid item xs={12} sm={6}>
                  <Typography variant="body1">
                    <strong>Results Calculated:</strong> {new Date(results.calculated_at).toLocaleString()}
                  </Typography>
                </Grid>
              </Grid>
            </CardContent>
          </Card>
        )}
      </Box>
    </Container>
  );
};

export default Results;
