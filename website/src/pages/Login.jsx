import { useState, useEffect, useRef } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { Container, Paper, TextField, Button, Typography, Box, Alert, Card, CardContent, Stack, CircularProgress, Accordion, AccordionSummary, AccordionDetails, Tab, Tabs, useMediaQuery, useTheme } from '@mui/material';
import ExpandMoreIcon from '@mui/icons-material/ExpandMore';
import { trackLogin } from '../utils/analytics';
import { fetchTopPodcasts, incrementPodcastPlayCount } from '../api/Podcast';
import ProductHuntBadge from '../components/ProductHuntBadge';
import '../styles/FuturisticBackground.css';

export default function Login() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [signupEmail, setSignupEmail] = useState('');
  const [error, setError] = useState('');
  const [signupError, setSignupError] = useState('');
  const [signupSuccess, setSignupSuccess] = useState('');
  const [signupLoading, setSignupLoading] = useState(false);
  const [tabValue, setTabValue] = useState(0);
  const { login } = useAuth();
  const navigate = useNavigate();

  // Responsive breakpoints
  const theme = useTheme();
  const isMobile = useMediaQuery(theme.breakpoints.down('md'));

  // Top podcasts state
  const [topPodcasts, setTopPodcasts] = useState([]);
  const [podcastsLoading, setPodcastsLoading] = useState(true);
  const audioRefs = useRef({});
  const [playingId, setPlayingId] = useState(null);

  // Load top podcasts on component mount
  useEffect(() => {
    console.log('Fetching top podcasts...');
    fetchTopPodcasts()
      .then((data) => {
        console.log('Top podcasts fetched:', data);
        setTopPodcasts(data);
      })
      .catch((error) => {
        console.error('Error fetching top podcasts:', error);
        setTopPodcasts([]);
      })
      .finally(() => setPodcastsLoading(false));
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    
    try {
      const success = await login(email, password);
      if (success) {
        trackLogin();
        navigate('/');
      }
    } catch (err) {
      if (err.message.includes('Invalid email or password') || err.message.includes('Invalid credentials')) {
        setError('Invalid email or password. Please check your credentials and try again.');
      } else if (err.message.includes('Failed to fetch')) {
        setError('Unable to connect to the server. Please check your internet connection.');
      } else {
        setError(err.message || 'An error occurred during login. Please try again.');
      }
    }
  };

  const handleSignup = async (e) => {
    e.preventDefault();
    setSignupError('');
    setSignupSuccess('');
    setSignupLoading(true);
    
    try {
      const response = await fetch('/api/auth/signup', {
        method: 'POST',
        headers: {
          'Accept': 'application/json',
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ email: signupEmail }),
      });

      const data = await response.json();

      if (!response.ok) {
        // Use the specific error message from the backend
        throw new Error(data.detail || 'Signup failed');
      }

      setSignupSuccess('Account created successfully! Check your email for your password.');
      setSignupEmail('');
      
      // Optionally switch to login tab after successful signup
      setTimeout(() => {
        setTabValue(0);
        setEmail(signupEmail);
      }, 2000);
      
    } catch (err) {
      if (err.message.includes('Email already registered')) {
        setSignupError('This email is already registered. Please login using the password sent to your email.');
      } else if (err.message.includes('Failed to fetch')) {
        setSignupError('Unable to connect to the server. Please check your internet connection.');
      } else {
        setSignupError(err.message || 'An error occurred during signup. Please try again.');
      }
    } finally {
      setSignupLoading(false);
    }
  };

  const handleTabChange = (event, newValue) => {
    setTabValue(newValue);
    setError('');
    setSignupError('');
    setSignupSuccess('');
  };

  const handlePlay = (podcastId) => {
    Object.entries(audioRefs.current).forEach(([id, audio]) => {
      if (audio && Number(id) !== podcastId) {
        audio.pause();
        audio.currentTime = 0;
      }
    });
    setPlayingId(podcastId);
  };

  const handleEnded = async (podcastId) => {
    setPlayingId(null);
    try {
      await incrementPodcastPlayCount(podcastId);
      setTopPodcasts((prev) => prev.map((p) =>
        p.id === podcastId ? { ...p, play_count: (p.play_count || 0) + 1 } : p
      ));
    } catch {}
  };

  return (
    <Box className="futuristic-background">
      <Container maxWidth="sm" sx={{ position: 'relative', zIndex: 1, px: isMobile ? 1 : 3 }}>
        <Box sx={{ pt: isMobile ? 4 : 8, pb: 4 }}>
          <Paper 
            elevation={24} 
            className="glass-card" 
            sx={{ 
              p: isMobile ? 2 : 4, 
              borderRadius: isMobile ? 2 : 3,
              minHeight: isMobile ? '100vh' : 'auto',
              mt: isMobile ? 0 : 'auto'
            }}
          >
            <Typography 
              variant={isMobile ? "h6" : "h5"} 
              component="h1" 
              gutterBottom 
              align="center" 
              className="futuristic-text-primary" 
              sx={{ mb: 1 }}
            >
              NYZE 🎧 Podcasts crafted uniquely for you!
            </Typography>
            <Typography 
              variant={isMobile ? "body2" : "subtitle1"} 
              align="center" 
              sx={{ color: 'rgba(255, 255, 255, 0.7)', mb: 3 }}
            >
              Ask, listen, & learn with your AI curator
            </Typography>
            
            {/* Tabs for Login/Signup */}
            <Box sx={{ borderBottom: 1, borderColor: 'divider', mb: 3 }}>
              <Tabs 
                value={tabValue} 
                onChange={handleTabChange} 
                centered
                textColor="inherit"
                sx={{
                  '& .MuiTab-root': {
                    color: 'rgba(255, 255, 255, 0.7)',
                    '&.Mui-selected': {
                      color: '#7B68EE',
                    }
                  },
                  '& .MuiTabs-indicator': {
                    backgroundColor: '#7B68EE',
                  }
                }}
              >
                <Tab label="Login" />
                <Tab label="Sign Up" />
              </Tabs>
            </Box>

            {/* Login Form */}
            {tabValue === 0 && (
              <form onSubmit={handleSubmit}>
                <TextField
                  fullWidth
                  label="Email"
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  margin="normal"
                  required
                  error={!!error}
                  className="futuristic-input"
                />
                <TextField
                  fullWidth
                  label="Password"
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  margin="normal"
                  required
                  error={!!error}
                  className="futuristic-input"
                />
                {error && (
                  <Alert 
                    severity="error" 
                    sx={{ 
                      mt: 2,
                      backgroundColor: 'rgba(244, 67, 54, 0.2)',
                      color: 'white',
                      border: '1px solid rgba(244, 67, 54, 0.5)',
                      '& .MuiAlert-icon': {
                        color: 'white !important'
                      }
                    }}
                  >
                    {error}
                  </Alert>
                )}
                <Button
                  type="submit"
                  variant="contained"
                  fullWidth
                  className="futuristic-button"
                  sx={{ mt: 3 }}
                >
                  Login
                </Button>
              </form>
            )}

            {/* Signup Form */}
            {tabValue === 1 && (
              <form onSubmit={handleSignup}>
                <TextField
                  fullWidth
                  label="Email Address"
                  type="email"
                  value={signupEmail}
                  onChange={(e) => setSignupEmail(e.target.value)}
                  margin="normal"
                  required
                  error={!!signupError}
                  className="futuristic-input"
                  helperText="We'll send your password to this email address"
                  sx={{
                    '& .MuiFormHelperText-root': {
                      color: 'rgba(255, 255, 255, 0.6)'
                    }
                  }}
                />
                {signupError && (
                  <Alert 
                    severity="error" 
                    sx={{ 
                      mt: 2,
                      backgroundColor: 'rgba(244, 67, 54, 0.2)',
                      color: 'white',
                      border: '1px solid rgba(244, 67, 54, 0.5)',
                      '& .MuiAlert-icon': {
                        color: 'white !important'
                      }
                    }}
                  >
                    {signupError}
                  </Alert>
                )}
                {signupSuccess && (
                  <Alert 
                    severity="success" 
                    sx={{ 
                      mt: 2,
                      backgroundColor: 'rgba(76, 175, 80, 0.2)',
                      color: 'white',
                      border: '1px solid rgba(76, 175, 80, 0.5)',
                      '& .MuiAlert-icon': {
                        color: 'white !important'
                      }
                    }}
                  >
                    {signupSuccess}
                  </Alert>
                )}
                <Button
                  type="submit"
                  variant="contained"
                  fullWidth
                  className="futuristic-button"
                  sx={{ mt: 3 }}
                  disabled={signupLoading}
                >
                  {signupLoading ? (
                    <>
                      <CircularProgress size={20} sx={{ mr: 1, color: 'white' }} />
                      Creating Account...
                    </>
                  ) : (
                    'Create Account'
                  )}
                </Button>
                <Typography variant="body2" className="futuristic-text-secondary" sx={{ mt: 2, textAlign: 'center' }}>
                  By signing up, you'll receive 30 minutes of free credits to try NYZE!
                </Typography>
              </form>
            )}

            {/* Legal Links and Product Hunt Badge */}
            <Box sx={{ mt: 3, textAlign: 'center' }}>
              {/* <ProductHuntBadge /> */}
              <Typography variant="body2" className="futuristic-text-secondary">
                By using NYZE, you agree to our{' '}
                <Link 
                  to="/terms-of-service" 
                  style={{ 
                    color: '#7B68EE', 
                    textDecoration: 'none',
                    '&:hover': { textDecoration: 'underline' }
                  }}
                >
                  Terms of Service
                </Link>
                {' '}and{' '}
                <Link 
                  to="/privacy-policy" 
                  style={{ 
                    color: '#7B68EE', 
                    textDecoration: 'none',
                    '&:hover': { textDecoration: 'underline' }
                  }}
                >
                  Privacy Policy
                </Link>
                .
              </Typography>
            </Box>

            {/* Top Podcasts Section - now as an accordion */}
            <Box sx={{ mt: 4 }}>
            <Accordion className="futuristic-accordion">
              <AccordionSummary
                expandIcon={<ExpandMoreIcon className="futuristic-text-primary" />}
                aria-controls="top-podcasts-content"
                id="top-podcasts-header"
                sx={{
                  '& .MuiAccordionSummary-content': {
                    margin: '12px 0',
                  }
                }}
              >
                <Typography variant="h6" className="futuristic-text-primary">
                  Top Podcasts
                </Typography>
              </AccordionSummary>
              <AccordionDetails sx={{ backgroundColor: 'transparent' }}>
                {podcastsLoading ? (
                  <Box sx={{ textAlign: 'center', my: 4 }}>
                    <CircularProgress className="futuristic-spinner" />
                  </Box>
                ) : !topPodcasts.length ? (
                  <Typography sx={{ my: 4, textAlign: 'center' }} className="futuristic-text-secondary">
                    No top podcasts found.
                  </Typography>
                ) : (
                  <Stack spacing={3} sx={{ mt: 3 }}>
                    {topPodcasts.map((podcast) => (
                      <Card 
                        key={podcast.id} 
                        variant="outlined"
                        className="futuristic-podcast-card"
                      >
                        <CardContent>
                          <Stack spacing={1}>
                            <Typography variant="h6" fontWeight="normal" className="futuristic-text-primary">
                              {podcast.title || 'Podcast'}
                            </Typography>
                            <Typography variant="body2" className="futuristic-text-tertiary">
                              {podcast.prompt}
                            </Typography>
                            <Typography variant="caption" className="futuristic-text-quaternary">
                              Plays: {podcast.play_count || 0}
                            </Typography>
                            <audio
                              ref={el => { if (el) audioRefs.current[podcast.id] = el; }}
                              src={podcast.audio_url}
                              controls
                              preload="none"
                              onPlay={() => handlePlay(podcast.id)}
                              onEnded={() => handleEnded(podcast.id)}
                              className="futuristic-audio"
                            />
                          </Stack>
                        </CardContent>
                      </Card>
                    ))}
                  </Stack>
                )}
              </AccordionDetails>
            </Accordion>
          </Box>
        </Paper>
      </Box>
    </Container>
  </Box>
  );
}