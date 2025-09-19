const wsProtocol = window.location.protocol === "https:" ? "wss" : "ws";

export async function submitPromptAndGetAudio({ prompt, duration, api, model, speakers, style, setLoading, setAudioUrl, setScript, wsRef, onSuccess, setMainPodcastId, setTitle, onError }) {
    if (!prompt) return;
    setLoading(true);
    setAudioUrl(null);
    setScript(null);
    if (setTitle) setTitle(null);
  
    try {
      const res = await fetch(`/api/podcast`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify({ prompt, duration, api, model, speakers, style }),
      });

      if (res.status === 401) {
        // Redirect to login if unauthorized
        window.location.href = '/login';
        return;
      }

      if (!res.ok) {
        const errorData = await res.json().catch(() => ({}));
        if (res.status === 402) {
          // Payment required - insufficient credits
          throw new Error(errorData.detail || 'Insufficient credits');
        }
        if (res.status === 400 && errorData.error_type === 'safety_violation') {
          // Safety violation - show the specific safety message
          throw new Error(errorData.detail || 'The provided content violates our safety guidelines. Please modify your request and try again.');
        }
        // For any other errors, use a generic message to avoid exposing backend details
        throw new Error('Failed to create podcast. Please try again.');
      }

      const { file_name, podcast_id } = await res.json();
      if (setMainPodcastId && podcast_id) setMainPodcastId(podcast_id);
      const audioPath = `/audio/${file_name}`;

      // Close existing WebSocket if any
      if (wsRef.current) {
        wsRef.current.close();
        wsRef.current = null;
      }

      // Create new WebSocket with retry logic
      let retryCount = 0;
      const maxRetries = 3;
      const connectWebSocket = () => {
        const ws = new WebSocket(`${wsProtocol}://${window.location.host}/ws/notify`);
        window.activeWebSocket = ws;
        ws.onopen = () => {
          ws.send(JSON.stringify({ file_name }));
        };
        ws.onmessage = (event) => {
          try {
            const data = JSON.parse(event.data);
            if (data.status === "ready" && data.file_name === file_name) {
              setAudioUrl(data.audio_url || audioPath);
              setScript(data.script || null);
              if (setTitle && data.title) setTitle(data.title);
              setLoading(false);
              if (onSuccess) onSuccess();
              ws.close();
              wsRef.current = null;
              window.activeWebSocket = null;
            } else if (data.status === "error" && data.file_name === file_name) {
              setLoading(false);
              const errorMessage = 'Podcast generation failed. Please try again.';
              if (onError) {
                onError(errorMessage);
              } else {
                alert(errorMessage);
              }
              ws.close();
              wsRef.current = null;
              window.activeWebSocket = null;
            }
          } catch (error) {
            console.error('Error parsing WebSocket message:', error);
          }
        };
        ws.onerror = (error) => {
          console.error('WebSocket error:', error);
          if (retryCount < maxRetries) {
            retryCount++;
            setTimeout(connectWebSocket, 1000 * retryCount);
          } else {
            setLoading(false);
            const errorMessage = 'Connection error during podcast generation. Please try again.';
            if (onError) {
              onError(errorMessage);
            } else {
              alert(errorMessage);
            }
            pollForAudio(audioPath);
          }
          wsRef.current = null;
          window.activeWebSocket = null;
        };
        ws.onclose = (event) => {
          if (retryCount < maxRetries && event.code !== 1000) {
            retryCount++;
            setTimeout(connectWebSocket, 1000 * retryCount);
          } else {
            pollForAudio(audioPath);
          }
          wsRef.current = null;
          window.activeWebSocket = null;
        };
        wsRef.current = ws;
      };
      connectWebSocket();
      pollForAudio(audioPath);
      function pollForAudio(audioPath) {
        const pollInterval = 5000;
        const maxRetries = 240;
        let retries = 0;
        const checkFileReady = async () => {
          try {
            const response = await fetch(audioPath, { 
              method: 'HEAD',
              credentials: 'include'
            });
            if (response.ok) {
              try {
                const scriptResponse = await fetch(`/api/podcast/${file_name}/script`, {
                  credentials: 'include'
                });
                if (scriptResponse.ok) {
                  const scriptData = await scriptResponse.json();
                  setScript(scriptData.script);
                  if (setTitle && scriptData.title) setTitle(scriptData.title);
                }
              } catch (error) {
                console.error('Error fetching script:', error);
              }
              setAudioUrl(audioPath);
              setLoading(false);
              if (onSuccess) onSuccess();
            } else if (retries < maxRetries) {
              retries++;
              setTimeout(checkFileReady, pollInterval);
            } else {
              setLoading(false);
              const errorMessage = 'Audio generation timed out. Please try again.';
              if (onError) {
                onError(errorMessage);
              } else {
                alert(errorMessage);
              }
            }
          } catch (error) {
            if (retries < maxRetries) {
              retries++;
              setTimeout(checkFileReady, pollInterval);
            } else {
              setLoading(false);
              const errorMessage = 'Audio generation timed out. Please try again.';
              if (onError) {
                onError(errorMessage);
              } else {
                alert(errorMessage);
              }
            }
          }
        };
        checkFileReady();
      }
    } catch (error) {
      setLoading(false);
      // Use the specific error message if available, otherwise use generic message
      const errorMessage = error.message || 'Failed to create podcast. Please try again.';
      if (onError) {
        onError(errorMessage);
      } else {
        alert(errorMessage);
      }
    }
  }

export async function fetchUserPodcasts() {
  try {
    const res = await fetch('/api/podcast/mine', {
      credentials: 'include',
    });
    if (!res.ok) {
      throw new Error('Failed to fetch podcasts. Please try again.');
    }
    return await res.json();
  } catch (error) {
    // Log error for debugging but throw a generic message
    console.error('Error fetching user podcasts:', error);
    throw new Error('Unable to load your podcasts. Please try again.');
  }
}

export async function incrementPodcastPlayCount(podcastId) {
  try {
    const res = await fetch(`/api/podcast/${podcastId}/play`, {
      method: 'POST',
      credentials: 'include',
    });
    if (!res.ok) {
      throw new Error('Failed to increment play count');
    }
    return await res.json();
  } catch (error) {
    // Log error for debugging but don't expose details
    console.error('Error incrementing play count:', error);
    // Silently fail for play count as it's not critical to user experience
    return { play_count: 0 };
  }
}

export async function fetchTopPodcasts() {
  try {
    const res = await fetch('/api/podcast/top', {
      credentials: 'include',
    });
    if (!res.ok) {
      throw new Error('Failed to fetch top podcasts');
    }
    return await res.json();
  } catch (error) {
    // Log error for debugging but throw a generic message
    console.error('Error fetching top podcasts:', error);
    throw new Error('Unable to load top podcasts. Please try again.');
  }
}
