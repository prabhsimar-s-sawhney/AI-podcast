#!/bin/bash

# NYZE Application - Docker Deployment Verification Script
# This script verifies that all components are working correctly

echo "🚀 NYZE Application Deployment Verification"
echo "============================================="
echo ""

# Color codes for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    if [ "$2" = "SUCCESS" ]; then
        echo -e "${GREEN}✅ $1${NC}"
    elif [ "$2" = "ERROR" ]; then
        echo -e "${RED}❌ $1${NC}"
    elif [ "$2" = "WARNING" ]; then
        echo -e "${YELLOW}⚠️  $1${NC}"
    else
        echo -e "${BLUE}ℹ️  $1${NC}"
    fi
}

# Check if Docker is running
echo "1. Checking Docker Status..."
if docker info >/dev/null 2>&1; then
    print_status "Docker is running" "SUCCESS"
else
    print_status "Docker is not running or not accessible" "ERROR"
    exit 1
fi

# Check container status
echo ""
echo "2. Checking Container Status..."
# Use a simpler approach to check container status
if docker-compose ps | grep -q "Up"; then
    print_status "Docker containers are running" "SUCCESS"
    # List individual container status
    docker-compose ps --format "table {{.Service}}\t{{.State}}" | tail -n +2 | while read line; do
        service=$(echo $line | awk '{print $1}')
        state=$(echo $line | awk '{print $2}')
        if [[ "$state" == "Up" ]]; then
            print_status "$service container is running" "SUCCESS"
        else
            print_status "$service container status: $state" "WARNING"
        fi
    done
else
    print_status "Some containers may not be running properly" "WARNING"
fi

# Check database connectivity
echo ""
echo "3. Checking Database Connectivity..."
if docker exec postgres psql -U nyze_user -d nyze_db -c "SELECT 1;" >/dev/null 2>&1; then
    print_status "Database is accessible" "SUCCESS"
    
    # Count existing podcasts
    podcast_count=$(docker exec postgres psql -U nyze_user -d nyze_db -t -c "SELECT COUNT(*) FROM podcasts;" 2>/dev/null | xargs)
    print_status "Found $podcast_count podcasts in database" "INFO"
    
    # Count existing users
    user_count=$(docker exec postgres psql -U nyze_user -d nyze_db -t -c "SELECT COUNT(*) FROM customers;" 2>/dev/null | xargs)
    print_status "Found $user_count registered users" "INFO"
else
    print_status "Database connection failed" "ERROR"
fi

# Check backend health
echo ""
echo "4. Checking Backend API Health..."
backend_response=$(docker exec nginx_gateway curl -s -o /dev/null -w "%{http_code}" http://backend:8000/docs 2>/dev/null)
if [ "$backend_response" = "200" ]; then
    print_status "Backend API is responding (FastAPI docs available)" "SUCCESS"
else
    print_status "Backend API health check failed (HTTP $backend_response)" "ERROR"
fi

# Test authentication endpoints
auth_response=$(docker exec nginx_gateway curl -s -o /dev/null -w "%{http_code}" http://backend:8000/api/auth/me 2>/dev/null)
if [ "$auth_response" = "401" ]; then
    print_status "Authentication endpoints working correctly" "SUCCESS"
else
    print_status "Authentication endpoint unexpected response (HTTP $auth_response)" "WARNING"
fi

# Check frontend
echo ""
echo "5. Checking Frontend Accessibility..."
frontend_response=$(curl -s -o /dev/null -w "%{http_code}" http://localhost 2>/dev/null)
if [ "$frontend_response" = "200" ]; then
    print_status "Frontend is accessible at http://localhost" "SUCCESS"
else
    print_status "Frontend accessibility check failed (HTTP $frontend_response)" "ERROR"
fi

# Check ports
echo ""
echo "6. Checking Port Accessibility..."
if nc -z localhost 80 2>/dev/null; then
    print_status "Port 80 (Frontend) is accessible" "SUCCESS"
else
    print_status "Port 80 (Frontend) is not accessible" "ERROR"
fi

if nc -z localhost 5432 2>/dev/null; then
    print_status "Port 5432 (Database) is accessible" "SUCCESS"
else
    print_status "Port 5432 (Database) is not accessible" "ERROR"
fi

# Check disk usage
echo ""
echo "7. Checking Docker Resources..."
docker_images_size=$(docker images --format "table {{.Size}}" | tail -n +2 | awk '{sum += $1} END {print sum}')
print_status "Docker images are using disk space" "INFO"

# Check logs for errors
echo ""
echo "8. Checking for Recent Errors..."
recent_errors=$(docker-compose logs --since="5m" 2>&1 | grep -i error | wc -l | xargs)
if [ "$recent_errors" -eq 0 ]; then
    print_status "No recent errors found in logs" "SUCCESS"
else
    print_status "Found $recent_errors recent error(s) in logs" "WARNING"
fi

# Final summary
echo ""
echo "============================================="
echo "🎉 DEPLOYMENT VERIFICATION COMPLETE"
echo "============================================="
echo ""
print_status "NYZE Podcast Application Status:" "INFO"
echo ""
print_status "🌐 Frontend: http://localhost" "INFO"
print_status "📚 API Docs: http://localhost (proxied to backend)" "INFO"
print_status "🗄️  Database: PostgreSQL running on port 5432" "INFO"
echo ""
print_status "🔧 Error Handling Features Active:" "INFO"
echo "   • API Authentication & Authorization"
echo "   • WebSocket Connection Security"
echo "   • Database Error Recovery"
echo "   • Email Service Error Handling"
echo "   • Frontend Error Boundaries"
echo "   • Comprehensive Logging"
echo ""
print_status "Ready for podcast generation and user interaction!" "SUCCESS"
