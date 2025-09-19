import { Typography } from '@mui/material';
import React from 'react';
import { trackPlay } from '../utils/analytics';

function AudioPlayer({ loading, audioUrl, onCancel, podcastId, playingId, setPlayingId, audioRefs, onPlay, onEnded }) {
  if (!audioUrl) {
    return null;
  }

  return (
    <>
      {loading && (
        <Typography
          variant="caption"
          className="futuristic-text-tertiary"
          align="center"
          sx={{ cursor: 'pointer', textDecoration: 'underline', mb: 2, display: 'block' }}
          onClick={onCancel}
        >
          Cancel generation
        </Typography>
      )}
      <div style={{ marginTop: '20px' }}>
        <audio
          ref={el => { if (el) audioRefs.current['main'] = el; }}
          controls
          autoPlay
          className="futuristic-audio"
          style={{ width: '100%' }}
          onPlay={() => { trackPlay(); if (podcastId) onPlay('main'); }}
          onEnded={() => { if (podcastId) onEnded(podcastId); }}
        >
          <source src={audioUrl} type="audio/mp3" />
          Your browser does not support the audio element.
        </audio>
      </div>
    </>
  );
}

export default AudioPlayer;
