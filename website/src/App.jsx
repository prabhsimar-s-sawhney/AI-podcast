import React, { useState, useRef } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate, Link } from 'react-router-dom';
import { Container, Paper, Stack, Typography, Button, Alert } from '@mui/material';
import AssistantIcon from '@mui/icons-material/Assistant';
import LogoutIcon from '@mui/icons-material/Logout';

import './styles/FuturisticBackground.css';

import { AuthProvider, useAuth } from './contexts/AuthContext';
import { useResponsive } from './hooks/useResponsive';
import Login from './pages/Login';
import TermsOfService from './pages/TermsOfService';
import PrivacyPolicy from './pages/PrivacyPolicy';
import PromptInput from './components/PromptInput';
import ApiControls from './components/ApiControls';
import SuggestedPrompts from './components/SuggestedPrompts';
import AudioPlayer from './components/AudioPlayer';
import ScriptAccordion from './components/ScriptAccordion';
import PodcastHistory from './components/PodcastHistory';
import ProductHuntBadge from './components/ProductHuntBadge';

import { submitPromptAndGetAudio, fetchUserPodcasts } from './api/Podcast';
import { apiOptions, modelOptions } from './utils/constants';

function PrivateRoute({ children }) {
  const { customer, loading } = useAuth();
  
  if (loading) {
    return (
      <div className="futuristic-background" style={{ minHeight: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <div className="loading-text">Loading...</div>
      </div>
    );
  }
  
  return customer ? children : <Navigate to="/login" replace />;
}

function MainApp() {
  const [prompt, setPrompt] = useState('');
  const [audioUrl, setAudioUrl] = useState(null);
  const [loading, setLoading] = useState(false);
  const [duration, setDuration] = useState(5);
  const [script, setScript] = useState(null);
  const [api, setApi] = useState('perplexity');
  const [model, setModel] = useState('sonar-pro');
  const [speakers, setSpeakers] = useState(2);
  const [style, setStyle] = useState('conversation');
  const [error, setError] = useState(null);
  const [podcasts, setPodcasts] = useState([]);
  const [podcastLoading, setPodcastLoading] = useState(true);
  const [playingId, setPlayingId] = useState(null);
  const [title, setTitle] = useState(null); // <-- Add podcast title state
  const audioRefs = useRef({});
  const wsRef = useRef(null);
  const { customer, updateCustomerCredits, logout } = useAuth();
  const [mainPodcastId, setMainPodcastId] = useState(null);
  
  // Add responsive breakpoints using custom hook
  const { isMobile, isTablet, isSmallMobile } = useResponsive();

  React.useEffect(() => {
    async function load() {
      setPodcastLoading(true);
      try {
        const data = await fetchUserPodcasts();
        setPodcasts(data);
      } catch (e) {
        setPodcasts([]);
      }
      setPodcastLoading(false);
    }
    load();
  }, []);

  const handleSubmit = async () => {
    if (!prompt) return;
    
    // Check character limit
    if (prompt.length > 900) {
      setError(`Your prompt is too long (${prompt.length} characters). Please keep it under 900 characters.`);
      return;
    }
    
    if (customer.credit_balance < duration) {
      setError(`Sorry, you don't have enough credits. You need ${duration} credits for a ${duration}-minute podcast. Your current balance is ${customer.credit_balance} credits.`);
      return;
    }
    setError(null);
    setLoading(true);
    setAudioUrl(null);
    setScript(null);
    setTitle(null); // Reset title on new submit
    try {
      await submitPromptAndGetAudio({
        prompt,
        duration,
        api,
        model,
        speakers,
        style,
        setLoading,
        setAudioUrl,
        setScript,
        wsRef,
        setMainPodcastId,
        setTitle, // Pass setTitle to API
        onError: (errorMessage) => {
          setError(errorMessage);
        },
        onSuccess: async () => {
          // Clear the prompt to signal completion and ready for new input
          setPrompt('');
          
          try {
            const response = await fetch('/api/auth/me', { credentials: 'include' });
            if (response.ok) {
              const updatedCustomer = await response.json();
              updateCustomerCredits(updatedCustomer.credit_balance);
            }
          } catch (error) {
            console.error('Error refreshing customer data:', error);
          }
          try {
            const latest = await fetchUserPodcasts();
            if (latest && latest.length > 0) {
              setPodcasts(latest);
            }
          } catch (e) {}
        }
      });
    } catch (error) {
      setError(error.message || 'Failed to generate podcast. Please try again.');
      setLoading(false);
    }
  };

  const handleCancel = () => {
    if (wsRef.current) {
      wsRef.current.close();
      wsRef.current = null;
    }
    setLoading(false);
    setAudioUrl(null);
    setScript(null);
  };

  // Helper to get the main audio's podcastId (if any)
  const actualMainPodcastId = podcasts.find(p => p.audio_url === audioUrl)?.id;

  // Handler for when any audio starts playing
  const handlePlay = (audioKey) => {
    Object.entries(audioRefs.current).forEach(([key, audio]) => {
      if (audio && key !== String(audioKey)) {
        audio.pause();
        audio.currentTime = 0;
      }
    });
    setPlayingId(audioKey === 'main' ? mainPodcastId : audioKey);
  };

  // Handler for when any audio ends
  const handleEnded = async (podcastId) => {
    setPlayingId(null);
    try {
      // Only increment if podcastId is valid
      if (podcastId) {
        const { incrementPodcastPlayCount } = await import('./api/Podcast');
        await incrementPodcastPlayCount(podcastId);
        setPodcasts((prev) => prev.map((p) =>
          p.id === podcastId ? { ...p, play_count: (p.play_count || 0) + 1 } : p
        ));
      }
    } catch {}
  };

  return (
    <div className="futuristic-background">
      <Container maxWidth={false} sx={{ py: isMobile ? 2 : 4, px: isMobile ? 1 : 2 }}>
        <Paper className="glass-card" sx={{ p: isMobile ? 2 : 3, maxWidth: 1400, mx: 'auto' }}>
          <Stack 
            direction={isMobile ? "column" : "row"} 
            spacing={isMobile ? 3 : 4} 
            alignItems="flex-start" 
            sx={{ minHeight: isMobile ? 'auto' : 600 }}
          >
            {/* Left: Main controls */}
            <Stack spacing={2} flex={isMobile ? 1 : 2} minWidth={0} sx={{ width: '100%' }}>
              <Stack 
                direction={isMobile ? "column" : "row"} 
                spacing={isMobile ? 2 : 0}
                justifyContent="space-between" 
                alignItems={isMobile ? "flex-start" : "center"}
              >
                <Stack>
                  <Typography 
                    variant={isMobile ? "h5" : "h4"} 
                    component="h1" 
                    gutterBottom 
                    className="futuristic-text-primary"
                    sx={{ textAlign: isMobile ? 'center' : 'left' }}
                  >
                    NYZE 🎧 Podcasts crafted uniquely for you!
                  </Typography>
                  <Typography 
                    variant="subtitle1" 
                    sx={{ 
                      color: 'rgba(255, 255, 255, 0.7)', 
                      mt: -1, 
                      mb: 2,
                      textAlign: isMobile ? 'center' : 'left'
                    }}
                  >
                    Ask, listen, & learn with your AI curator
                  </Typography>
                </Stack>
                <Stack 
                  direction="row" 
                  spacing={2} 
                  sx={{ 
                    alignSelf: isMobile ? 'flex-end' : 'auto',
                    mt: isMobile ? -4 : 0  // Pull the button up in mobile view
                  }}
                >
                  <Button
                    variant="outlined"
                    startIcon={<LogoutIcon sx={{ fontSize: isMobile ? 16 : 24 }} />}
                    onClick={logout}
                    size={isMobile ? "small" : "medium"}
                    sx={{
                      minWidth: isMobile ? 'auto' : '100px',
                      px: isMobile ? 1 : 2,
                      py: isMobile ? 0.5 : 1,
                      '& .MuiButton-startIcon': {
                        margin: isMobile ? 0 : undefined
                      },
                      borderColor: 'rgba(255, 255, 255, 0.2)',
                      '&:hover': {
                        borderColor: 'rgba(255, 255, 255, 0.4)',
                        backgroundColor: 'rgba(255, 255, 255, 0.05)'
                      },
                      color: 'rgba(255, 255, 255, 0.7)'
                    }}
                  >
                    {isMobile ? '' : 'Logout'}
                  </Button>
                </Stack>
              </Stack>
              <Alert severity="info" sx={{ mb: 2, backgroundColor: 'rgba(123, 104, 238, 0.2)', color: 'white', border: '1px solid rgba(123, 104, 238, 0.5)' }}>
                Available Credits: {customer?.credit_balance || 0} minutes
              </Alert>
              {error && (
                <Alert severity="error" onClose={() => setError(null)} sx={{ backgroundColor: 'rgba(244, 67, 54, 0.2)', color: 'white', border: '1px solid rgba(244, 67, 54, 0.5)' }}>
                  {error}
                </Alert>
              )}
              <PromptInput
                value={prompt}
                onChange={setPrompt}
                onSubmit={handleSubmit}
                onCancel={handleCancel}
                loading={loading}
                duration={duration}
                onDurationChange={setDuration}
              />
              <ApiControls
                speakers={speakers}
                onSpeakersChange={setSpeakers}
                duration={duration}
                onDurationChange={setDuration}
                style={style}
                onStyleChange={setStyle}
              />
              {audioUrl && title && (
                <Paper 
                  elevation={3}
                  sx={{ 
                    p: isMobile ? 2 : 3,
                    mb: 3,
                    background: 'linear-gradient(135deg, rgba(0, 229, 255, 0.1) 0%, rgba(123, 104, 238, 0.1) 100%)',
                    backdropFilter: 'blur(10px)',
                    border: '1px solid rgba(0, 229, 255, 0.3)',
                    borderRadius: 2,
                    position: 'relative',
                    overflow: 'hidden',
                    '&::before': {
                      content: '""',
                      position: 'absolute',
                      top: 0,
                      left: '-100%',
                      width: '100%',
                      height: '100%',
                      background: 'linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.1), transparent)',
                      animation: 'shimmer 2s infinite',
                    },
                    '@keyframes shimmer': {
                      '0%': { left: '-100%' },
                      '100%': { left: '100%' }
                    }
                  }}
                >
                  <Stack direction="row" alignItems="center" spacing={isMobile ? 1 : 2}>
                    <AssistantIcon 
                      sx={{ 
                        color: '#00e5ff', 
                        fontSize: isMobile ? 24 : 32,
                        animation: 'pulse 2s infinite',
                        '@keyframes pulse': {
                          '0%, 100%': { opacity: 1 },
                          '50%': { opacity: 0.6 }
                        }
                      }} 
                    />
                    <Typography 
                      variant={isMobile ? "h6" : "h5"} 
                      component="h2" 
                      className="futuristic-text-secondary"
                      sx={{ 
                        flex: 1,
                        fontWeight: 'bold',
                        color: '#00e5ff',
                        textShadow: '0 0 10px rgba(0, 229, 255, 0.5)',
                        lineHeight: 1.3,
                        wordBreak: 'break-word',
                        display: '-webkit-box',
                        WebkitLineClamp: isMobile ? 2 : 3,
                        WebkitBoxOrient: 'vertical',
                        overflow: 'hidden',
                        fontSize: isMobile ? '1.1rem' : '1.5rem'
                      }}
                    >
                      {title}
                    </Typography>
                  </Stack>
                </Paper>
              )}
              <AudioPlayer
                audioUrl={audioUrl}
                loading={loading}
                onCancel={handleCancel}
                podcastId={mainPodcastId}
                playingId={playingId}
                setPlayingId={setPlayingId}
                audioRefs={audioRefs}
                onPlay={handlePlay}
                onEnded={handleEnded}
              />
              {script && <ScriptAccordion script={script} />}
              <SuggestedPrompts onSelect={setPrompt} />
            </Stack>
            {/* Right: Podcast history */}
            <Stack 
              flex={isMobile ? 1 : 1} 
              minWidth={isMobile ? 0 : 360} 
              maxWidth={isMobile ? 'none' : 420} 
              sx={{ width: isMobile ? '100%' : 400 }}
            >
              <PodcastHistory
                podcasts={podcasts}
                setPodcasts={setPodcasts}
                loading={podcastLoading}
                playingId={playingId}
                setPlayingId={setPlayingId}
                audioRefs={audioRefs}
                onPlay={handlePlay}
                onEnded={handleEnded}
              />
            </Stack>
          </Stack>
          
          {/* Footer with legal links and Product Hunt badge */}
          <Stack 
            direction="column" 
            spacing={2} 
            alignItems="center" 
            sx={{ 
              mt: 4, 
              pt: 3, 
              borderTop: '1px solid rgba(255, 255, 255, 0.1)' 
            }}
          >
            {/* <ProductHuntBadge /> */}
            <Stack 
              direction="row" 
              spacing={3} 
              justifyContent="center"
            >
              <Link 
                to="/terms-of-service" 
                style={{ 
                  color: 'rgba(255, 255, 255, 0.6)', 
                  textDecoration: 'none',
                  fontSize: '0.875rem',
                  transition: 'color 0.2s'
                }}
                onMouseEnter={(e) => e.target.style.color = '#7B68EE'}
                onMouseLeave={(e) => e.target.style.color = 'rgba(255, 255, 255, 0.6)'}
              >
                Terms of Service
              </Link>
              <Link 
                to="/privacy-policy" 
                style={{ 
                  color: 'rgba(255, 255, 255, 0.6)', 
                  textDecoration: 'none',
                  fontSize: '0.875rem',
                  transition: 'color 0.2s'
                }}
                onMouseEnter={(e) => e.target.style.color = '#7B68EE'}
                onMouseLeave={(e) => e.target.style.color = 'rgba(255, 255, 255, 0.6)'}
              >
                Privacy Policy
              </Link>
            </Stack>
          </Stack>
        </Paper>
      </Container>
    </div>
  );
}

function AppRoutes() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/terms-of-service" element={<TermsOfService />} />
      <Route path="/privacy-policy" element={<PrivacyPolicy />} />
      <Route
        path="/"
        element={
          <PrivateRoute>
            <MainApp />
          </PrivateRoute>
        }
      />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}

function App() {
  return (
    <Router>
      <AuthProvider>
        <AppRoutes />
      </AuthProvider>
    </Router>
  );
}

export default App;