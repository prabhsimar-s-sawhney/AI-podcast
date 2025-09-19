import { Box, FormControl, InputLabel, MenuItem, Select, Slider, Stack, Typography } from '@mui/material';
import React, { useCallback, useEffect, useRef } from 'react';
import { trackSpeakerChange } from '../utils/analytics';
import { useResponsive } from '../hooks/useResponsive';

const styleOptions = [
  { value: 'conversation', label: 'Conversation' },
  { value: 'expert discussion', label: 'Expert Discussion' },
  { value: 'debate', label: 'Debate' },
  { value: 'interview', label: 'Interview' },
  { value: 'documentary', label: 'Documentary' },
  { value: 'narrative', label: 'Narrative' },
  { value: 'academic', label: 'Academic' },
];

function ApiControls({ 
  speakers = 1, 
  onSpeakersChange = () => {}, 
  duration = 5, 
  onDurationChange = () => {}, 
  style = 'conversation',
  onStyleChange = () => {},
}) {
  const { isMobile, isSmallMobile } = useResponsive();
  const sliderRef = useRef(null);
  
  // Enhanced touch handling for mobile devices
  useEffect(() => {
    if (!isMobile || !sliderRef.current) return;
    
    const slider = sliderRef.current;
    
    const handleTouchStart = (e) => {
      // Only prevent default for multi-touch gestures (pinch zoom)
      if (e.touches.length > 1) {
        e.preventDefault();
      }
    };
    
    const handleTouchMove = (e) => {
      // Only prevent scrolling if we're interacting with the slider thumb
      const target = e.target;
      const isSliderThumb = target.classList.contains('MuiSlider-thumb') || 
                           target.closest('.MuiSlider-thumb');
      
      if (isSliderThumb) {
        // Prevent page scrolling while dragging the slider thumb
        e.preventDefault();
      } else if (e.touches.length > 1) {
        // Prevent multi-touch gestures (pinch zoom)
        e.preventDefault();
      }
    };
    
    const handleTouchEnd = (e) => {
      // Only prevent default for multi-touch scenarios
      if (e.changedTouches.length > 1) {
        e.preventDefault();
      }
    };
    
    // Add touch event listeners with passive: false to allow selective preventDefault
    slider.addEventListener('touchstart', handleTouchStart, { passive: false });
    slider.addEventListener('touchmove', handleTouchMove, { passive: false });
    slider.addEventListener('touchend', handleTouchEnd, { passive: false });
    
    return () => {
      slider.removeEventListener('touchstart', handleTouchStart);
      slider.removeEventListener('touchmove', handleTouchMove);
      slider.removeEventListener('touchend', handleTouchEnd);
    };
  }, [isMobile]);
  
  // Stable duration change handler to prevent re-renders during drag
  const handleDurationChange = useCallback((_, value) => {
    onDurationChange(value);
  }, [onDurationChange]);
  
  return (
    <Stack spacing={2}>
      <Box>
        <Typography gutterBottom className="futuristic-text-primary">
          Duration: {duration} min
        </Typography>
        <Slider
          ref={sliderRef}
          value={duration}
          min={4}
          max={20}
          step={1}
          onChange={handleDurationChange}
          valueLabelDisplay="auto"
          sx={{
            color: '#7B68EE',
            touchAction: 'pan-y', // Allow vertical scrolling but prevent horizontal pan
            userSelect: 'none', // Prevent text selection during drag
            '& .MuiSlider-root': {
              touchAction: 'pan-y',
            },
            '& .MuiSlider-thumb': {
              backgroundColor: '#7B68EE',
              touchAction: 'none', // Only the thumb should be non-pannable
              userSelect: 'none',
              cursor: 'grab',
              '&:active': {
                cursor: 'grabbing',
              },
              '&:focus': {
                boxShadow: '0 0 0 8px rgba(123, 104, 238, 0.16)',
              },
              '&:hover': {
                boxShadow: '0 0 0 8px rgba(123, 104, 238, 0.16)',
              },
              '&.Mui-active': {
                boxShadow: '0 0 0 14px rgba(123, 104, 238, 0.16)',
              },
            },
            '& .MuiSlider-track': {
              backgroundColor: '#7B68EE',
              touchAction: 'pan-y',
            },
            '& .MuiSlider-rail': {
              backgroundColor: 'rgba(255, 255, 255, 0.3)',
              touchAction: 'pan-y',
            },
            '& .MuiSlider-markLabel': {
              color: 'rgba(255, 255, 255, 0.7)',
              userSelect: 'none',
            },
          }}
          marks={[
            { value: 4, label: '4' },
            { value: 12, label: '12' },
            { value: 20, label: '20' }
          ]}
        />
      </Box>
      <Box sx={{ 
        display: 'flex', 
        alignItems: 'center', 
        justifyContent: isMobile ? 'space-between' : 'center', 
        gap: 2, 
        width: '100%',
        flexDirection: isMobile ? 'column' : 'row'
      }}>
        <Box sx={{ 
          display: 'flex', 
          alignItems: 'center', 
          gap: 2, 
          justifyContent: 'center',
          width: isMobile ? '100%' : 'auto'
        }}>
          <InputLabel shrink className="futuristic-text-primary" sx={{ mr: 1, minWidth: 70 }}>
            Speakers
          </InputLabel>
          {[1, 2, 3].map(n => (
            <Box
              key={n}
              onClick={() => {
                trackSpeakerChange(n);
                onSpeakersChange(n);
              }}
              sx={{
                width: 36,
                height: 36,
                borderRadius: '50%',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                cursor: 'pointer',
                border: n === speakers ? '2px solid #7B68EE' : '2px solid rgba(255, 255, 255, 0.3)',
                backgroundColor: n === speakers ? '#7B68EE' : 'rgba(0, 0, 0, 0.4)',
                color: n === speakers ? '#fff' : 'rgba(255, 255, 255, 0.8)',
                fontWeight: 'bold',
                fontSize: 18,
                transition: 'all 0.2s'
              }}
            >
              {n}
            </Box>
          ))}
        </Box>
        <FormControl 
          className="futuristic-input" 
          sx={{ 
            minWidth: isMobile ? '100%' : 180, 
            ml: isMobile ? 0 : 3 
          }}
        >
          <InputLabel id="style-select-label">Style</InputLabel>
          <Select
            labelId="style-select-label"
            value={style}
            label="Style"
            onChange={e => onStyleChange(e.target.value)}
            size="small"
          >
            {styleOptions.map(opt => (
              <MenuItem key={opt.value} value={opt.value}>
                {opt.label}
              </MenuItem>
            ))}
          </Select>
        </FormControl>
      </Box>
    </Stack>
  );
}

export default ApiControls;
