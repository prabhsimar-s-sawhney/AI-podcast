import { Accordion, AccordionSummary, AccordionDetails, Typography } from '@mui/material';
import ExpandMoreIcon from '@mui/icons-material/ExpandMore';
import React from 'react';
import { trackScriptView } from '../utils/analytics';

function ScriptAccordion({ script = '' }) {
  // Don't render if no script
  if (!script) {
    return null;
  }

  return (
    <Accordion className="futuristic-accordion" sx={{ mb: 2 }}>
      <AccordionSummary expandIcon={<ExpandMoreIcon />} onClick={trackScriptView}>
        <Typography fontWeight="bold" className="futuristic-text-primary">Show Podcast Script</Typography>
      </AccordionSummary>
      <AccordionDetails>
        <Typography
          component="pre"
          className="futuristic-text-secondary"
          sx={{
            whiteSpace: 'pre-wrap',
            fontFamily: 'monospace',
            fontSize: 14,
          }}
        >
          {script}
        </Typography>
      </AccordionDetails>
    </Accordion>
  );
}

export default ScriptAccordion;
