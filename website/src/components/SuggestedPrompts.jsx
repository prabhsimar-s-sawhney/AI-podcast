import { Paper, Stack, Typography, Button } from '@mui/material';
import { trackPromptSelect } from '../utils/analytics';
import { useResponsive } from '../hooks/useResponsive';

const DEFAULT_PROMPTS = [
  "Breaking down this week's headlines",
  "Tech industry latest developments", 
  "Startup founder success stories",
  "AI consciousness ethics",
  "Rise and fall of cryptocurrency",
  "Psychology of viral trends",
  "Remote work culture evolution",
  "Climate change policy updates",
  "Mental health in tech careers",
  "Future of social media platforms",
  "Space exploration news roundup",
  "Personal finance for gen z",
  "Career pivoting strategies",
  "Gaming industry disruptions",
  "Healthcare breakthrough stories",
  "Digital nomad lifestyle guide",
  "Building personal brand online",
  "Work-life balance in startups"
];

function SuggestedPrompts({ onSelect }) {
  const { isMobile, isSmallMobile } = useResponsive();
  
  // Validate props
  if (!onSelect || typeof onSelect !== 'function') {
    console.error('SuggestedPrompts: onSelect prop is required and must be a function');
    return null;
  }

  // Ensure we have valid prompts
  const prompts = Array.isArray(DEFAULT_PROMPTS) ? DEFAULT_PROMPTS : [];
  
  // If no prompts, don't render anything
  if (!prompts || prompts.length === 0) {
    return null;
  }

  return (
    <Paper className="glass-card" sx={{ p: 2 }}>
      <Typography 
        variant="h6" 
        gutterBottom 
        className="futuristic-text-primary"
        sx={{ textAlign: isMobile ? 'center' : 'left' }}
      >
        Suggested Prompts
      </Typography>
      <Stack 
        direction="row" 
        spacing={1} 
        flexWrap="wrap" 
        useFlexGap
        sx={{ justifyContent: isMobile ? 'center' : 'flex-start' }}
      >
        {prompts.map((prompt, index) => {
          // Skip invalid prompts
          if (!prompt || typeof prompt !== 'string') {
            return null;
          }
          
          return (
            <Button
              key={`prompt-${index}`}
              variant="outlined"
              size={isMobile ? "small" : "small"}
              onClick={() => {
                trackPromptSelect();
                onSelect(prompt);
              }}
              sx={{ 
                mb: 1,
                borderColor: 'rgba(255, 255, 255, 0.3)',
                color: 'rgba(255, 255, 255, 0.8)',
                fontSize: isMobile ? '0.75rem' : '0.875rem',
                '&:hover': {
                  borderColor: '#7B68EE',
                  backgroundColor: 'rgba(123, 104, 238, 0.1)',
                  color: 'white',
                }
              }}
            >
              {prompt}
            </Button>
          );
        })}
      </Stack>
    </Paper>
  );
}

export default SuggestedPrompts;
