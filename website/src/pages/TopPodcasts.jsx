import React, { useEffect, useState, useRef } from 'react';
import { fetchTopPodcasts, incrementPodcastPlayCount } from '../api/Podcast';
import { Card, CardContent, Typography, Stack, CircularProgress, Box } from '@mui/material';
import '../styles/FuturisticBackground.css';

function TopPodcasts() {
  const [podcasts, setPodcasts] = useState([]);
  const [loading, setLoading] = useState(true);
  const audioRefs = useRef({});
  const [playingId, setPlayingId] = useState(null);

  useEffect(() => {
    fetchTopPodcasts()
      .then(setPodcasts)
      .catch(() => setPodcasts([]))
      .finally(() => setLoading(false));
  }, []);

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
      setPodcasts((prev) => prev.map((p) =>
        p.id === podcastId ? { ...p, play_count: (p.play_count || 0) + 1 } : p
      ));
    } catch {}
  };

  if (loading) return (
    <Box className="futuristic-background" sx={{ minHeight: '100vh', py: 4 }}>
      <Box sx={{ textAlign: 'center', my: 4 }}>
        <CircularProgress className="futuristic-spinner" />
      </Box>
    </Box>
  );
  
  if (!podcasts.length) return (
    <Box className="futuristic-background" sx={{ minHeight: '100vh', py: 4 }}>
      <Typography sx={{ my: 4, textAlign: 'center' }} className="futuristic-text-primary">
        No top podcasts found.
      </Typography>
    </Box>
  );

  return (
    <Box className="futuristic-background" sx={{ minHeight: '100vh', py: 4 }}>
      <Box sx={{ maxWidth: 600, mx: 'auto', mt: 6 }}>
        <Typography variant="h4" gutterBottom align="center" className="futuristic-text-primary">
          Top Podcasts
        </Typography>
        <Stack spacing={3}>
          {podcasts.map((podcast) => (
            <Card key={podcast.id} className="futuristic-podcast-card">
              <CardContent>
                <Stack spacing={1}>
                  <Typography variant="h6" fontWeight="bold" className="futuristic-text-primary">
                    {podcast.title || 'Untitled Podcast'}
                  </Typography>
                  <Typography variant="body2" className="futuristic-text-secondary">
                    {podcast.prompt}
                  </Typography>
                  <Typography variant="caption" className="futuristic-text-tertiary">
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
                    style={{ width: '100%' }}
                  />
                </Stack>
              </CardContent>
            </Card>
          ))}
        </Stack>
      </Box>
    </Box>
  );
}

export default TopPodcasts;
