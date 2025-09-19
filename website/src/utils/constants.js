export const suggestedPrompts = [
  "The future of artificial intelligence in healthcare",
  "How to build a successful startup in 2025",
  "The impact of climate change on global economies",
  "The rise of remote work and its effects on society",
  "Understanding cryptocurrency and blockchain technology",
  "The evolution of social media and its impact on mental health",
  "Sustainable living: practical tips for everyday life",
  "The future of renewable energy",
  "Digital privacy in the age of big data",
  "The role of technology in modern education"
];

export const apiOptions = [
  { value: 'openai', label: 'OpenAI' },
  { value: 'perplexity', label: 'Perplexity' }
];

export const modelOptions = {
  openai: [
    { value: 'gpt-4.1-nano', label: 'GPT 4.1 Nano' },
    { value: 'o4-mini', label: 'o4 Mini' },
    { value: 'gpt-4.1', label: 'GPT 4.1' }
  ],
  perplexity: [
    { value: 'sonar-pro', label: 'Sonar Pro' },
    { value: 'sonar-deep-research', label: 'Sonar Deep Research' },
    { value: 'sonar-reasoning', label: 'Sonar Reasoning' }
  ]
};