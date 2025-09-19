import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// Base configuration for proxies
const getProxyConfig = (path) => ({
  target: 'http://localhost:8002',  // Updated to use port 8002
  changeOrigin: true,
  secure: false,  // Internal communication is HTTP
  ...(path === '/ws' ? { ws: true } : {}),
  ...(path === '/api' ? { rewrite: (path) => path.replace(/^\/api/, '') } : {})
});

export default defineConfig({
  plugins: [react()],
  build: {
    outDir: 'dist'
  },
  server: {
    host: '0.0.0.0',  // Allow external access
    proxy: {
      '/api': getProxyConfig('/api'),
      '/ws': getProxyConfig('/ws'),
      '/audio': getProxyConfig('/audio')
    }
  }
});
