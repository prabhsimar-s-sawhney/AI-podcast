#!/bin/bash

echo "🔄 Rebuilding and deploying with email fixes..."

# Rebuild containers with no cache to ensure fresh dependencies
echo "📦 Rebuilding backend container..."
docker-compose build --no-cache backend

# Restart the services
echo "🚀 Restarting services..."
docker-compose up -d

# Wait a moment for services to start
echo "⏳ Waiting for services to start..."
sleep 10

# Check service status
echo "📊 Checking service status..."
docker-compose ps

echo ""
echo "✅ Deployment complete!"
echo ""
echo "🧪 To test email functionality:"
echo "1. Visit: https://test.nyze.live"
echo "2. Try signing up with a test email"
echo "3. Check the backend logs: docker-compose logs -f backend"
echo ""
echo "🔍 To debug email issues:"
echo "docker-compose exec backend python -c \"from app.services.email_service import email_service; print('SMTP Config:', email_service.smtp_server, email_service.username)\""
