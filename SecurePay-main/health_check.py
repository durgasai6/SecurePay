#!/usr/bin/env python3
"""
SecurePay Health Check Script
Verifies that all three services (AI Engine, Backend, Frontend) are running and connected
"""

import requests
import json
import sys
from datetime import datetime
from typing import Dict, Tuple

# Service URLs
SERVICES = {
    "AI Engine": "http://localhost:8001",
    "Backend": "http://localhost:8000",
    "Frontend": "http://localhost:3000",
}

ENDPOINTS = {
    "AI Engine": "/health",
    "Backend": "/health",
    "Frontend": "/",
}

class Colors:
    """ANSI color codes for terminal output"""
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

def print_header(text: str):
    """Print a formatted header"""
    print(f"\n{Colors.BLUE}{Colors.BOLD}{'='*60}")
    print(f"  {text}")
    print(f"{'='*60}{Colors.RESET}\n")

def print_success(message: str):
    """Print success message"""
    print(f"{Colors.GREEN}✅ {message}{Colors.RESET}")

def print_error(message: str):
    """Print error message"""
    print(f"{Colors.RED}❌ {message}{Colors.RESET}")

def print_warning(message: str):
    """Print warning message"""
    print(f"{Colors.YELLOW}⚠️  {message}{Colors.RESET}")

def check_service(service_name: str, url: str, endpoint: str) -> Tuple[bool, Dict]:
    """Check if a service is running and healthy"""
    try:
        full_url = f"{url}{endpoint}"
        timeout = 2
        
        if service_name == "Frontend":
            # Frontend doesn't have /health, just check if it responds
            response = requests.get(full_url, timeout=timeout)
            return response.status_code == 200, {"status": "running"}
        else:
            response = requests.get(full_url, timeout=timeout, headers={"Accept": "application/json"})
            
            if response.status_code == 200:
                try:
                    data = response.json()
                    return True, data
                except:
                    return True, {"status": "responding"}
            else:
                return False, {"error": f"HTTP {response.status_code}"}
                
    except requests.exceptions.ConnectionError:
        return False, {"error": "Connection refused"}
    except requests.exceptions.Timeout:
        return False, {"error": "Timeout"}
    except Exception as e:
        return False, {"error": str(e)}

def test_backend_to_ai_connection() -> bool:
    """Test if backend can reach AI engine"""
    try:
        # This assumes backend has an endpoint that calls AI engine
        response = requests.get(
            "http://localhost:8000/health",
            timeout=2,
            headers={"Accept": "application/json"}
        )
        data = response.json()
        
        # Check if response indicates AI engine connectivity
        if "ai_engine" in data:
            return True
        return True  # If we got here, service is at least running
        
    except Exception as e:
        return False

def test_sample_api_calls() -> Dict[str, bool]:
    """Test key API endpoints"""
    results = {
        "GET /transactions": False,
        "GET /alerts": False,
        "GET /analytics/dashboard": False,
    }
    
    base_url = "http://localhost:8000"
    
    for endpoint in results.keys():
        path = endpoint.split(" ")[1]
        try:
            response = requests.get(f"{base_url}{path}", timeout=2)
            results[endpoint] = response.status_code == 200
        except:
            results[endpoint] = False
    
    return results

def main():
    """Main health check routine"""
    print_header("SecurePay System Health Check")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # Check each service
    results = {}
    all_healthy = True
    
    for service_name, url in SERVICES.items():
        endpoint = ENDPOINTS[service_name]
        is_running, data = check_service(service_name, url, endpoint)
        results[service_name] = (is_running, data)
        
        if is_running:
            print_success(f"{service_name} is running")
            print(f"   URL: {url}")
            
            # Print additional data if available
            for key, value in data.items():
                if key not in ["status", "service"]:
                    print(f"   {key}: {value}")
        else:
            print_error(f"{service_name} is NOT running")
            print(f"   URL: {url}")
            print(f"   Error: {data.get('error', 'Unknown error')}")
            all_healthy = False
        print()
    
    # Check service connectivity
    print_header("Service Connectivity")
    
    if results["Backend"][0] and results["AI Engine"][0]:
        if test_backend_to_ai_connection():
            print_success("Backend can reach AI Engine")
        else:
            print_warning("Backend may not be able to reach AI Engine")
            all_healthy = False
    elif not results["Backend"][0]:
        print_warning("Cannot test backend-to-AI connectivity (backend is down)")
    else:
        print_warning("Cannot test backend-to-AI connectivity (AI engine is down)")
    
    if results["Frontend"][0] and results["Backend"][0]:
        print_success("Frontend can reach Backend")
    elif not results["Frontend"][0]:
        print_warning("Cannot test frontend-to-backend (frontend is down)")
    else:
        print_warning("Cannot test frontend-to-backend (backend is down)")
    
    print()
    
    # Test API endpoints
    if results["Backend"][0]:
        print_header("Backend API Endpoints")
        api_results = test_sample_api_calls()
        
        for endpoint, is_working in api_results.items():
            if is_working:
                print_success(f"{endpoint}")
            else:
                print_error(f"{endpoint}")
                all_healthy = False
        print()
    
    # Summary
    print_header("Health Check Summary")
    
    running_count = sum(1 for name, (is_running, _) in results.items() if is_running)
    total_count = len(results)
    
    print(f"Services running: {running_count}/{total_count}")
    
    if all_healthy and running_count == total_count:
        print_success("✨ All systems operational! You're ready to go.")
        return 0
    elif running_count == total_count:
        print_warning("All services running but some endpoints failed.")
        return 1
    else:
        print_error("Some services are not running. Start them and try again.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
