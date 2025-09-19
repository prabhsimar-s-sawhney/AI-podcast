import { TextField, Button, Stack, CircularProgress, Typography, Box, Alert } from '@mui/material';
import React from 'react';
import { trackGenerate, trackCancel } from '../utils/analytics';
import { useResponsive } from '../hooks/useResponsive';

const MAX_CHARACTERS = 900;

function PromptInput({ 
  value = '', 
  onChange, 
  onSubmit, 
  onCancel, 
  loading = false,
  duration = 5,
  onDurationChange 
}) {
  const { isMobile, isSmallMobile } = useResponsive();
  const characterCount = value.length;
  const isOverLimit = characterCount > MAX_CHARACTERS;
  
  const handleChange = (newValue) => {
    onChange(newValue);
  };
  
  return (
    <Stack spacing={2}>
      <TextField
        label="Enter your own prompt or select one below..."
        multiline
        minRows={2}
        maxRows={5}
        value={value}
        onChange={(e) => handleChange(e.target.value)}
        variant="outlined"
        fullWidth
        disabled={loading}
        className="futuristic-input"
        error={isOverLimit}
      />
      
      {isOverLimit && (
        <Alert 
          severity="error" 
          sx={{ 
            backgroundColor: 'rgba(244, 67, 54, 0.2)', 
            color: 'white', 
            border: '1px solid rgba(244, 67, 54, 0.5)' 
          }}
        >
          Your prompt exceeds the {MAX_CHARACTERS} character limit. Please shorten it by {characterCount - MAX_CHARACTERS} characters. Current: {characterCount}/{MAX_CHARACTERS}
        </Alert>
      )}
      {/* Reserve space for loader/message to prevent layout shift */}
      <Stack
        direction={isMobile ? "column" : "row"}
        spacing={2}
        alignItems={isMobile ? "stretch" : "center"}
        minHeight={isMobile ? 'auto' : 50}
        justifyContent="space-between"
        sx={{ mt: 2 }}
      >
        {/* Left: Loader/message */}
        <Stack 
          direction={isMobile ? "column" : "row"} 
          spacing={1} 
          alignItems={isMobile ? "center" : "center"} 
          sx={{ flex: 1, textAlign: isMobile ? 'center' : 'left' }}
        >
          {loading && (
            <>
              <CircularProgress size={24} className="futuristic-spinner" />
              <Typography 
                variant="body2" 
                className="futuristic-text-secondary"
                sx={{ textAlign: isMobile ? 'center' : 'left' }}
              >
                Generating your podcast. This may take a few minutes, please wait...
              </Typography>
            </>
          )}
        </Stack>
        {/* Right: Button */}
        <Box sx={{ flexShrink: 0, width: isMobile ? '100%' : 'auto' }}>
          {loading ? (
            <Button
              variant="contained"
              color="error"
              onClick={() => {
                trackCancel();
                onCancel();
              }}
              className="futuristic-button"
              fullWidth={isMobile}
              sx={{
                backgroundColor: '#ff4444 !important',
                '&:hover': {
                  backgroundColor: '#cc3333 !important',
                }
              }}
            >
              Cancel
            </Button>
          ) : (
            <Button
              variant="contained"
              color="primary"
              onClick={() => {
                trackGenerate();
                onSubmit();
              }}
              disabled={!value.trim() || isOverLimit}
              className="futuristic-button"
              fullWidth={isMobile}
            >
              Generate Podcast
            </Button>
          )}
        </Box>
      </Stack>
    </Stack>
  );
}

export default PromptInput;
