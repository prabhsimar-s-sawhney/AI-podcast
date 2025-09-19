import React, { useEffect, useState, useRef } from 'react';
import { incrementPodcastPlayCount, fetchTopPodcasts } from '../api/Podcast';
import { Card, CardContent, Typography, Stack, CircularProgress, Box, IconButton, Tabs, Tab, useMediaQuery, useTheme } from '@mui/material';
import ExpandMoreIcon from '@mui/icons-material/ExpandMore';

function PodcastHistory({ podcasts, setPodcasts, loading, playingId, setPlayingId, audioRefs, onPlay, onEnded }) {
  const [visibleCount, setVisibleCount] = useState(3);
  const [topVisibleCount, setTopVisibleCount] = useState(3);
  const [tabValue, setTabValue] = useState(0);
  const [topPodcasts, setTopPodcasts] = useState([]);
  const [topPodcastsLoading, setTopPodcastsLoading] = useState(false);

  // Responsive breakpoints
  const theme = useTheme();
  const isMobile = useMediaQuery(theme.breakpoints.down('md'));

  // Load top podcasts when component mounts or when top podcasts tab is selected
  useEffect(() => {
    if (tabValue === 1 && topPodcasts.length === 0) {
      setTopPodcastsLoading(true);
      fetchTopPodcasts()
        .then(setTopPodcasts)
        .catch(() => setTopPodcasts([]))
        .finally(() => setTopPodcastsLoading(false));
    }
  }, [tabValue, topPodcasts.length]);

  const handleTabChange = (event, newValue) => {
    setTabValue(newValue);
  };

  const handleTopPodcastEnded = async (podcastId) => {
    setPlayingId(null);
    try {
      if (podcastId) {
        await incrementPodcastPlayCount(podcastId);
        setTopPodcasts((prev) => prev.map((p) =>
          p.id === podcastId ? { ...p, play_count: (p.play_count || 0) + 1 } : p
        ));
      }
    } catch {}
  };

  const renderPodcastList = (podcastList, visibleCount, setVisibleCount, isLoading, isTopPodcasts = false) => {
    if (isLoading) return <Box sx={{ textAlign: 'center', my: 2 }}><CircularProgress className="futuristic-spinner" /></Box>;
    if (!podcastList.length) return <Typography className="futuristic-text-secondary" sx={{ my: 2 }}>No podcasts found.</Typography>;

    const visiblePodcasts = podcastList.slice(0, visibleCount);
    const hasMore = podcastList.length > visibleCount;

    return (
      <Stack spacing={2}>
        {visiblePodcasts.map((podcast) => (
          <Card key={podcast.id} className="futuristic-podcast-card">
            <CardContent sx={{ p: isMobile ? 2 : 3 }}>
              <Stack spacing={1}>
                <Typography 
                  variant={isMobile ? "body1" : "subtitle1"} 
                  fontWeight="bold" 
                  className="futuristic-text-primary"
                  sx={{ fontSize: isMobile ? '1rem' : '1.1rem' }}
                >
                  {podcast.title || 'Podcast'}
                </Typography>
                <Typography 
                  variant="body2" 
                  className="futuristic-text-secondary"
                  sx={{ 
                    fontSize: isMobile ? '0.875rem' : '0.875rem',
                    lineHeight: isMobile ? 1.4 : 1.5
                  }}
                >
                  {podcast.prompt}
                </Typography>
                <Typography 
                  variant="caption" 
                  className="futuristic-text-tertiary"
                  sx={{ fontSize: isMobile ? '0.75rem' : '0.75rem' }}
                >
                  Plays: {podcast.play_count || 0}
                </Typography>
                <audio
                  ref={el => { if (el) audioRefs.current[podcast.id] = el; }}
                  src={podcast.audio_url}
                  controls
                  preload="none"
                  onPlay={() => onPlay(podcast.id)}
                  onEnded={() => isTopPodcasts ? handleTopPodcastEnded(podcast.id) : onEnded(podcast.id)}
                  className="futuristic-audio"
                  style={{ width: '100%', height: isMobile ? '40px' : '54px' }}
                />
              </Stack>
            </CardContent>
          </Card>
        ))}
        {hasMore && (
          <Box sx={{ textAlign: 'center', mt: 2 }}>
            <IconButton 
              onClick={() => setVisibleCount(prev => prev + 3)} 
              className="futuristic-text-primary"
              size={isMobile ? "small" : "medium"}
            >
              <ExpandMoreIcon />
            </IconButton>
          </Box>
        )}
      </Stack>
    );
  };

  return (
    <Box sx={{ mt: isMobile ? 3 : 4 }}>
      <Box sx={{ borderBottom: 1, borderColor: 'divider', mb: 3 }}>
        <Tabs 
          value={tabValue} 
          onChange={handleTabChange}
          textColor="inherit"
          variant={isMobile ? "fullWidth" : "standard"}
          sx={{
            '& .MuiTab-root': {
              color: 'rgba(255, 255, 255, 0.7)',
              fontSize: isMobile ? '0.875rem' : '1rem',
              '&.Mui-selected': {
                color: '#7B68EE',
              }
            },
            '& .MuiTabs-indicator': {
              backgroundColor: '#7B68EE',
            }
          }}
        >
          <Tab label="My Podcasts" />
          <Tab label="Top Podcasts" />
        </Tabs>
      </Box>
      
      {tabValue === 0 && renderPodcastList(podcasts, visibleCount, setVisibleCount, loading, false)}
      {tabValue === 1 && renderPodcastList(topPodcasts, topVisibleCount, setTopVisibleCount, topPodcastsLoading, true)}
    </Box>
  );
}

export default PodcastHistory;
