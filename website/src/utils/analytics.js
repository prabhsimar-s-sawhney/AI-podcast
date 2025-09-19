// Google Analytics event helper
export function trackEvent({ action, category, label, value }) {
  if (typeof window.gtag === 'function') {
    window.gtag('event', action, {
      event_category: category,
      event_label: label,
      value: value,
    });
  }
}

// Helper for specific events
export function trackLogin() {
  trackEvent({ action: 'login', category: 'auth', label: 'User Login' });
}
export function trackPromptSelect() {
  trackEvent({ action: 'prompt_select', category: 'user', label: 'Prompt Selected' });
}
export function trackGenerate() {
  trackEvent({ action: 'generate', category: 'podcast', label: 'Generate Podcast' });
}
export function trackCancel() {
  trackEvent({ action: 'cancel', category: 'podcast', label: 'Cancel Generation' });
}
export function trackApiChange(api) {
  trackEvent({ action: 'api_change', category: 'settings', label: api });
}
export function trackModelChange(model) {
  trackEvent({ action: 'model_change', category: 'settings', label: model });
}
export function trackSpeakerChange(speakers) {
  trackEvent({ action: 'speaker_change', category: 'settings', label: String(speakers) });
}
export function trackPlay() {
  trackEvent({ action: 'play', category: 'audio', label: 'Play Podcast' });
}
export function trackScriptView() {
  trackEvent({ action: 'script_view', category: 'script', label: 'View Script' });
}
