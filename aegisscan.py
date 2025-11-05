import requests
import json
import time
import sys
import argparse
import random
import re
from urllib.parse import urlparse
from subprocess import Popen, PIPE, run, CalledProcessError
import getpass 

# --- Configuration and Constants ---
# ANSI color codes for terminal output
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

# Gemini API Configuration
API_KEY = ""
MODEL_NAME = "gemini-2.5-flash-preview-09-2025"
API_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL_NAME}:generateContent?key={API_KEY}"

# Define critical headers for security analysis
REQUIRED_HEADERS = {
    'Strict-Transport-Security': 'HSTS is critical for forcing HTTPS and preventing protocol downgrade attacks.',
    'X-Content-Type-Options': 'Prevents the browser from MIME-sniffing a response away from the declared content-type.',
    'X-Frame-Options': 'Prevents clickjacking attacks by controlling whether the page can be rendered in a frame.',
    'Content-Security-Policy': 'The most powerful defense against XSS, preventing resources from loading unless explicitly allowed.'
}

# Mock Proxy List for Simulation
MOCK_PROXIES = [
    {"ip_port": "104.28.2.1:8080", "country": "US", "type": "HTTP/S", "ping": 120},
    {"ip_port": "172.67.199.10:3128", "country": "CA", "type": "HTTP", "ping": 85},
    {"ip_port": "1.1.1.1:8888", "country": "DE", "type": "SOCKS5", "ping": 250},
    {"ip_port": "192.0.2.1:80", "country": "UK", "type": "HTTP/S", "ping": 55},
    {"ip_port": "203.0.113.1:9000", "country": "AU", "type": "HTTP", "ping": 310},
]

# --- Tool Functions (Dorking, Nmap Display) ---

def display_nmap_options():
    """Displays a list of common, useful Nmap flags for user selection."""
    print(f"\n{Colors.HEADER}{Colors.BOLD}--- Nmap Command Reference ---{Colors.ENDC}")
    print(f"{Colors.WARNING}Review these flags to customize your scan. Default is '-Pn -F' (Fast Scan).{Colors.ENDC}")
    
    options = [
        ("Discovery & Ping", "-Pn", "Skip host discovery (ping). Assume host is always up."),
        ("Discovery & Ping", "-sn", "Ping Scan - disables port scan, only checks if host is up."),
        
        ("Scan Type", "-sS", "SYN Scan (Stealth) - The default and fastest option."),
        ("Scan Type", "-sT", "Connect Scan (Full TCP handshake) - Slower, less stealthy."),
        ("Scan Type", "-sU", "UDP Scan - Finds open UDP ports (e.g., DNS, SNMP)."),
        ("Scan Type", "-sV", "Version Detection - Tries to determine service/version running on ports."),
        ("Scan Type", "-O", "OS Detection - Tries to fingerprint the operating system."),
        
        ("Port Specification", "-p 80,443", "Scan only ports 80 and 443."),
        ("Port Specification", "-p 1-65535", "Scan all ports."),
        ("Port Specification", "-F", "Fast Scan - Scans only the 100 most common ports."),
        
        ("Scripting Engine", "-sC", "Run default safe Nmap scripts."),
        ("Scripting Engine", "--script=vuln", "Run scripts related to vulnerability detection (Noisy)."),
        
        ("Timing & Performance", "-T4", "Faster scan (default) - T5 is most aggressive."),
        ("Timing & Performance", "-T2", "Slower scan - Used for stealth or unstable targets."),
    ]
    
    print("-" * 50)
    print(f"{Colors.BOLD}{'Category':<20}{'Flag':<15}{'Description'}{Colors.ENDC}")
    print("-" * 50)
    
    for category, flag, desc in options:
        print(f"{category:<20}{Colors.OKBLUE}{flag:<15}{Colors.ENDC}{desc}")
    
    print("-" * 50)


def google_dork_generator():
    """Takes a user-supplied keyword and generates common Google Dorks."""
    print(f"\n{Colors.HEADER}{Colors.BOLD}--- Google Dorking Generator ---{Colors.ENDC}")
    print(f"{Colors.WARNING}This tool generates powerful Google search queries for open-source intelligence (OSINT).{Colors.ENDC}")
    
    keyword = input(f"{Colors.BOLD}Enter the keyword or phrase to dork for (e.g., 'admin', 'password', 'phpinfo'): {Colors.ENDC}").strip()
    
    if not keyword:
        print(f"{Colors.FAIL}Keyword cannot be empty. Returning to main menu.{Colors.ENDC}")
        time.sleep(1)
        return

    # A list of dork patterns using the placeholder {KW}
    dork_patterns = [
        (f"{keyword} filetype:pdf", "Finds public PDF documents containing the keyword."),
        (f"intitle:index of {keyword}", "Searches for public directory listings."),
        (f"inurl:/{keyword}/admin login", "Finds login pages or admin panels using the keyword in the URL."),
        (f"intitle:{keyword} inurl:login", "Finds pages with 'login' in the URL and the keyword in the title."),
        (f'"{keyword}" "database backup"', "Finds exposed database backup files."),
        (f'site:targetdomain.com filetype:xls {keyword}', "Finds Excel files on a specific site (replace 'targetdomain.com')."),
        (f'intext:"{keyword}" "user:guest"', "Finds pages containing both the keyword and 'user:guest' in the body."),
        (f'intext:"{keyword}" "A project by"', "Finds code repositories or project sites with the keyword."),
        (f'allintitle:"{keyword}" "site maintenance"', "Finds pages mentioning the keyword and site maintenance (potential staging sites)."),
    ]
    
    print(f"\n{Colors.OKGREEN}{Colors.BOLD}Generated Dork Queries for '{keyword}':{Colors.ENDC}")
    
    for dork, description in dork_patterns:
        print(f"\n{Colors.OKBLUE}Dork:{Colors.ENDC} {dork}")
        print(f"  {Colors.WARNING}Desc:{Colors.ENDC} {description}")

    print("-" * 40)
    print(f"{Colors.OKGREEN}Copy these queries and paste them directly into Google or another search engine.{Colors.ENDC}")
    time.sleep(2)
    

# --- Utility Functions (Proxy, External Tools, etc.) ---

def fetch_and_validate_proxies():
    """Simulates fetching a list of free proxies and validating them."""
    print(f"{Colors.HEADER}{Colors.BOLD}--- Phase: Proxy Acquisition & Validation ---{Colors.ENDC}")
    print(f"{Colors.OKBLUE}Simulating fetching and validating 100+ free proxies...{Colors.ENDC}")
    time.sleep(2)
    
    working_proxies = []
    
    for i, p in enumerate(MOCK_PROXIES):
        if random.random() < 0.9: 
            working_proxies.append(p)
            print(f"  [{Colors.OKGREEN}VALID{Colors.ENDC}] Proxy {i+1}: {p['ip_port']} ({p['country']} / {p['ping']}ms)")
        else:
            print(f"  [{Colors.FAIL}FAIL{Colors.ENDC}] Proxy {i+1}: {p['ip_port']} (Connection timed out)")
            
    return working_proxies

def select_user_proxy(working_proxies):
    """Presents the user with validated proxies and allows them to select one."""
    if not working_proxies:
        print(f"{Colors.FAIL}No working proxies found. Scanning without proxy.{Colors.ENDC}")
        return None

    print(f"\n{Colors.WARNING}Validated Proxies Available ({len(working_proxies)}):{Colors.ENDC}")
    print("Select a proxy for anonymity based on speed (Ping) and location:")

    options = {}
    sorted_proxies = sorted(working_proxies, key=lambda x: x['ping'])
    
    for i, p in enumerate(sorted_proxies):
        options[i + 1] = p
        print(f"  {Colors.BOLD}{i + 1}.{Colors.ENDC} {p['ip_port']} | {p['country']} | Type: {p['type']} | Ping: {p['ping']}ms")

    while True:
        try:
            choice = input(f"{Colors.BOLD}Enter the number of the proxy to use (or '0' to scan directly): {Colors.ENDC}")
            choice = int(choice.strip())
            
            if choice == 0:
                return None
            
            if choice in options:
                selected_proxy = options[choice]
                
                # Convert the selected proxy info into the format required by requests
                proxy_url = f"{'socks5' if 'SOCKS' in selected_proxy['type'] else 'http'}://{selected_proxy['ip_port']}"
                proxy_settings = {
                    "http": proxy_url,
                    "https": proxy_url,
                }
                print(f"{Colors.OKGREEN}Proxy selected: {selected_proxy['ip_port']} ({selected_proxy['country']}). All HTTP traffic will be routed through it.{Colors.ENDC}\n")
                return proxy_settings
            else:
                print(f"{Colors.FAIL}Invalid choice. Please enter a number from 1 to {len(options)} or 0.{Colors.ENDC}")
                
        except ValueError:
            print(f"{Colors.FAIL}Invalid input. Please enter a number.{Colors.ENDC}")

def get_target_domain(url):
    """Extracts the base domain and IP address."""
    try:
        parsed_url = urlparse(url)
        domain = parsed_url.netloc
        if not domain:
            print(f"{Colors.FAIL}Error: Invalid URL format.{Colors.ENDC}")
            sys.exit(1)
        return domain, parsed_url
    except Exception as e:
        print(f"{Colors.FAIL}Error parsing URL: {e}{Colors.ENDC}")
        sys.exit(1)

def run_external_tool(command, tool_name, domain=None, nmap_flags="-Pn -F"):
    """
    Executes Nmap or simulates Nikto.
    Nmap is run externally and does not use the HTTP/SOCKS proxy.
    """
    if tool_name == "Nmap" and domain:
        print(f"{Colors.OKBLUE}Running Nmap (Real Execution) against {domain} with flags: {nmap_flags}...{Colors.ENDC}")
        flag_list = nmap_flags.split()
        nmap_command = ["nmap"] + flag_list + [domain]
        
        try:
            result = run(nmap_command, capture_output=True, text=True, check=True, timeout=60)
            return parse_nmap_output(result.stdout)
        except FileNotFoundError:
            print(f"{Colors.FAIL}Error: Nmap command not found. Please install Nmap or ensure it is in your PATH. Using simulated data.{Colors.ENDC}")
            return {
                "ports": "80/tcp (HTTP), 443/tcp (HTTPS), 22/tcp (SSH) (Simulated)",
                "os_guess": "Linux 4.x or 5.x (Simulated)",
                "services": "Nginx 1.20.1 on 443, OpenSSH 8.2 on 22 (Simulated)"
            }
        except CalledProcessError as e:
            print(f"{Colors.WARNING}Nmap exited with error: {e.stderr.strip()}. Returning limited data.{Colors.ENDC}")
            return {"ports": "Scan failed.", "os_guess": "Unknown.", "services": "Unknown."}
        except TimeoutError:
            print(f"{Colors.WARNING}Nmap scan timed out (60s). Returning limited data.{Colors.ENDC}")
            return {"ports": "Timeout.", "os_guess": "Unknown.", "services": "Unknown."}

    elif tool_name == "Nikto":
        # Nikto remains simulated
        print(f"{Colors.OKBLUE}Running Nikto (Simulated)...{Colors.ENDC}")
        time.sleep(1) 
        return [
            "Found outdated Apache 2.4.41 version.",
            "Potential vulnerability in /backup/admin.zip (World-Readable).",
            "CGI file /cgi-bin/test.cgi found, potential arbitrary file execution."
        ]
    return {}

def parse_nmap_output(output):
    """Parses standard Nmap output to extract structured data."""
    ports = []
    services_list = []
    port_service_regex = re.compile(r"(\d+)/tcp\s+open\s+(\S+)")
    os_guess = "Not detected (using fast scan)"
    
    for line in output.splitlines():
        match = port_service_regex.search(line)
        if match:
            port, service = match.groups()
            ports.append(f"{port}/tcp ({service.upper()})")
            services_list.append(f"{service.upper()} on {port}")
        
        if 'Linux' in line or 'Windows' in line or 'OS' in line:
            os_guess = line.strip()
            
    return {
        "ports": ", ".join(ports) if ports else "No common ports found.",
        "services": ", ".join(services_list) if services_list else "No common services found.",
        "os_guess": os_guess
    }

def process_nikto_output_for_ai(nikto_raw_output, target_url):
    """Converts simulated Nikto output strings into structured finding dictionaries for AI analysis."""
    findings = []
    for line in nikto_raw_output:
        vulnerability = "Application Footprinting / Misconfiguration"
        poc_text = line
        severity = "Low"
        url = target_url
        
        if "outdated Apache" in line:
            severity = "Medium"
            vulnerability = "Outdated Web Server Software"
        elif "World-Readable" in line or "admin.zip" in line:
            severity = "High"
            vulnerability = "Sensitive File Disclosure (Backup)"
        elif "CGI file" in line:
            severity = "Medium"
            vulnerability = "Legacy CGI Endpoint Found"
            
        findings.append({
            "vulnerability": vulnerability,
            "severity": severity,
            "poc": poc_text,
            "url": url,
            "mitigation_context": f"Finding derived from reconnaissance scan: {poc_text}"
        })
    return findings

def check_for_known_files(target_url, proxy_settings=None):
    """Performs a real check for common sensitive files. Uses proxy."""
    print(f"{Colors.OKBLUE}Checking for Sensitive Files and Configuration Endpoints (Real Requests)...{Colors.ENDC}")
    findings = []
    sensitive_paths = [
        ("robots.txt", "Low", "Discloses disallowed paths to crawlers."),
        (".git/HEAD", "Medium", "Indicates a publicly accessible Git repository."),
        ("admin/config.php", "High", "Common configuration file path."),
        ("wp-config.php", "Critical", "WordPress database credentials file."),
        ("sitemap.xml", "Low", "Discloses application structure."),
    ]
    
    parsed_url = urlparse(target_url)

    for path, severity, description in sensitive_paths:
        full_url = parsed_url._replace(path=f"/{path}").geturl()
        try:
            response = requests.get(full_url, timeout=5, allow_redirects=False, proxies=proxy_settings)
            
            if response.status_code == 200:
                poc = f"File found: HTTP Status {response.status_code} returned content. Response size: {len(response.content)} bytes."
                findings.append({
                    "vulnerability": f"Sensitive File Disclosure: /{path}",
                    "severity": severity,
                    "poc": poc,
                    "url": full_url,
                    "mitigation_context": f"The file /{path} is publicly accessible. This file should be restricted. Context: {description}"
                })
            elif response.status_code == 403 and path not in ['robots.txt', 'sitemap.xml']:
                 poc = f"File existence confirmed: HTTP Status {response.status_code} (Forbidden)."
                 findings.append({
                    "vulnerability": f"Restricted File Existence Confirmed: /{path}",
                    "severity": "Medium",
                    "poc": poc,
                    "url": full_url,
                    "mitigation_context": f"The file /{path} exists but is forbidden. Ensure permissions are set correctly and it's not unintentionally exposing structure."
                })
                
        except requests.exceptions.RequestException:
            continue 
            
    return findings

def simulate_directory_bruteforce(target_url, proxy_settings=None):
    """Simulates directory brute-forcing for common paths and returns findings. Uses proxy info for reporting."""
    print(f"{Colors.OKBLUE}Simulating Directory Brute-Forcing...{Colors.ENDC}")
    time.sleep(1) 
    
    wordlist = ["admin", "login", "api", "backup", "test", "assets", "config", "uploads"]
    findings = []

    for path in random.sample(wordlist, k=3):
        full_path = f"{target_url.rstrip('/')}/{path}"
        origin = f"(Simulated HTTP 200 OK via Proxy: {list(proxy_settings.values())[0]})" if proxy_settings else "(Simulated HTTP 200 OK)"
        
        if path == "admin":
            findings.append({
                "vulnerability": "Exposed Administrative Interface",
                "severity": "High",
                "poc": f"Directory found: {full_path}/ {origin}",
                "url": full_path,
                "mitigation_context": "An administrative interface was found at a common, easily guessable path."
            })
        elif path == "backup":
            findings.append({
                "vulnerability": "Exposed Backup Directory",
                "severity": "Medium",
                "poc": f"Directory found: {full_path}/ {origin}",
                "url": full_path,
                "mitigation_context": "A backup directory was found, risking source code or sensitive data disclosure."
            })
        else:
            findings.append({
                "vulnerability": "Exposed Directory: /{path}/",
                "severity": "Low",
                "poc": f"Directory found: {full_path}/ {origin}",
                "url": full_path,
                "mitigation_context": f"A publicly accessible directory /{path}/ was discovered during enumeration."
            })

    return findings

def check_security_headers(target_url, proxy_settings=None):
    """Checks for missing or weak HTTP security headers using requests. Uses proxy."""
    print(f"{Colors.OKBLUE}Checking Security Headers...{Colors.ENDC}")
    findings = []
    
    try:
        response = requests.get(target_url, timeout=10, allow_redirects=True, proxies=proxy_settings)
        headers = {k.lower(): v for k, v in response.headers.items()}
        
        for header, description in REQUIRED_HEADERS.items():
            if header.lower() not in headers:
                findings.append({
                    "vulnerability": f"Missing Security Header: {header}",
                    "severity": "Medium",
                    "poc": "Header not found in HTTP response.",
                    "url": target_url,
                    "mitigation_context": f"Header is missing. {description}"
                })
        
        if 'content-security-policy' in headers and "unsafe-inline" in headers['content-security-policy'].lower():
            findings.append({
                "vulnerability": "Weak CSP Configuration",
                "severity": "Medium",
                "poc": f"CSP value: {headers['content-security-policy']}",
                "url": target_url,
                "mitigation_context": "The CSP header is too permissive, allowing 'unsafe-inline' which bypasses XSS protection."
            })

    except requests.exceptions.RequestException as e:
        proxy_info = f" (via Proxy: {list(proxy_settings.values())[0]})" if proxy_settings else ""
        print(f"{Colors.FAIL}Error accessing {target_url}{proxy_info}: {e}{Colors.ENDC}")
        findings.append({"vulnerability": "Connection Error", "severity": "Critical", "poc": str(e) + proxy_info, "url": target_url, "mitigation_context": "Could not connect to the target URL."})
    
    return findings

def simulate_deep_vulnerability_scan(target_url, proxy_settings=None):
    """Simulates deep web application scanning (XSS, SQLi, etc.) - only for full 'scan' mode."""
    print(f"{Colors.OKBLUE}Simulating Deep Web Scan (XSS, SQLi, etc.)...{Colors.ENDC}")
    time.sleep(1) 
    
    mock_findings = [
        {
            "vulnerability": "Reflected Cross-Site Scripting (XSS)",
            "severity": "High",
            "poc": f"Payload: `<script>alert('XSS-AegisScan')</script>` injected into 'search' GET parameter was reflected in the page body.",
            "url": target_url + "/search?q=test<script>alert('XSS-AegisScan')</script>",
            "mitigation_context": "User input in the 'search' parameter is not being sanitized or encoded before being rendered in the HTML body."
        },
        {
            "vulnerability": "SQL Injection - Time-Based Blind",
            "severity": "Critical",
            "poc": "Payload: `id=1' AND (SELECT 5132 FROM (SELECT(SLEEP(5)))PkbG)` caused a 5-second delay in response time.",
            "url": target_url + "/user?id=1",
            "mitigation_context": "The 'id' parameter is directly concatenated into the SQL query without using prepared statements, allowing attackers to introduce database commands."
        }
    ]
    
    return mock_findings

def simulate_input_fuzzing(target_url, proxy_settings=None):
    """
    Simulates testing an endpoint (e.g., image loading URL) for SSRF and Command Injection.
    Uses proxy for simulation clarity.
    """
    print(f"{Colors.OKBLUE}Simulating Input Fuzzing (SSRF/Cmd Injection)...{Colors.ENDC}")
    findings = []
    
    # Simulate a POST request to a common endpoint like /api/v1/image
    fuzz_endpoint = f"{target_url.rstrip('/')}/api/v1/image"
    
    # 1. SSRF Payload Simulation
    ssrf_payload = {"image_url": "http://169.254.169.254/latest/meta-data/"}
    if random.choice([True, False]): # 50% chance of being vulnerable
        findings.append({
            "vulnerability": "Server-Side Request Forgery (SSRF) - Metadata Exposure",
            "severity": "Critical",
            "poc": f"Simulated POST to {fuzz_endpoint} with data: {ssrf_payload}. Response indicated access to cloud metadata endpoint (169.254.169.254).",
            "url": fuzz_endpoint,
            "mitigation_context": "The application blindly processes user-supplied URLs without proper validation, allowing requests to internal resources."
        })
    else:
        print(f"  [{Colors.OKGREEN}CLEAN{Colors.ENDC}] SSRF check against cloud metadata failed.")

    # 2. Command Injection Payload Simulation
    cmd_payload = {"command": "; cat /etc/passwd"}
    if random.choice([True, False]): # 50% chance of being vulnerable
        findings.append({
            "vulnerability": "Command Injection - Shell Command Execution",
            "severity": "Critical",
            "poc": f"Simulated POST to {fuzz_endpoint} with data: {cmd_payload}. Response contained contents similar to '/etc/passwd'.",
            "url": fuzz_endpoint,
            "mitigation_context": "Input is being passed directly to a system command execution function (like `system()` or `exec()`) without proper sanitization or context separation."
        })
    else:
        print(f"  [{Colors.OKGREEN}CLEAN{Colors.ENDC}] Command Injection check failed.")
        
    time.sleep(1)
    return findings

def simulate_login_bruteforce(target_url, proxy_settings=None):
    """
    Simulates a fast, repeated login attempt to check for rate limiting/account lockout policies.
    Uses proxy for simulation clarity.
    """
    print(f"{Colors.OKBLUE}Simulating Login Brute-Force Check...{Colors.ENDC}")
    findings = []
    login_endpoint = f"{target_url.rstrip('/')}/login"
    
    # Simulate 5 attempts in under 1 second (very fast)
    attempts = 5
    successful_failures = 0
    
    for i in range(attempts):
        mock_data = {"username": "admin", "password": f"pass_{i}"}
        # A real request would be made here, but we simulate a constant speed
        time.sleep(0.1) 
        successful_failures += 1 # Assume response is instant and shows "Invalid Credentials"
        
    if successful_failures == attempts:
        # If all 5 attempts were processed quickly without slowing down or blocking
        findings.append({
            "vulnerability": "Missing or Ineffective Rate Limiting",
            "severity": "High",
            "poc": f"Successfully performed {attempts} login attempts in 0.5s without delay or account lockout. All returned 'Invalid Credentials'.",
            "url": login_endpoint,
            "mitigation_context": "The login endpoint does not enforce a rate limit, allowing for brute-force attacks against user passwords or enumeration."
        })
    
    time.sleep(1)
    return findings

def simulate_passive_subdomain_enum(domain, proxy_settings=None):
    """
    Simulates checking public DNS and CT logs for related subdomains.
    Uses proxy for simulation clarity.
    Returns a list of discovered subdomains.
    """
    print(f"{Colors.OKBLUE}Simulating Passive Subdomain Enumeration...{Colors.ENDC}")
    time.sleep(1)
    
    # Mock data based on common subdomains
    mock_subdomains = [
        f"dev.{domain}",
        f"api.{domain}",
        f"staging.{domain}",
        f"mail.{domain}",
    ]
    
    discovered_subdomains = []
    
    # Simulate discovering a few random subdomains from the list
    for sub in random.sample(mock_subdomains, k=random.randint(1, len(mock_subdomains))):
        discovered_subdomains.append(sub)
        print(f"  [{Colors.OKGREEN}FOUND{Colors.ENDC}] {sub}")
        
    if not discovered_subdomains:
         print(f"  [{Colors.WARNING}NONE{Colors.ENDC}] No common subdomains found.")
         
    time.sleep(1)
    return discovered_subdomains

# --- AI Analysis Functions (MOCK or REAL) ---

def get_simulated_ai_response(findings):
    """
    Generates the hardcoded data to simulate a successful API call,
    including mitigation logic for all findings.
    """
    simulated_response = []
    
    for finding in findings:
        v = finding['vulnerability']
        mitigation = ""
        severity_ai = finding['severity']
        
        # --- Handle NEW findings ---
        if "Server-Side Request Forgery" in v:
            severity_ai = "Critical"
            mitigation = "Mitigation: Implement a strict IP address allow-list (whitelist) that only permits requests to known external services. Use a URL parsing library to block private, loopback, and cloud metadata IPs (169.254.169.254) before processing the request."
        elif "Command Injection" in v:
            severity_ai = "Critical"
            mitigation = "Mitigation: NEVER pass user input directly to shell execution functions. If external commands are required, use safe execution methods that treat input as data, not code (e.g., `subprocess.run` with `shell=False` in Python), and validate/sanitize input strictly."
        elif "Missing or Ineffective Rate Limiting" in v:
            severity_ai = "High"
            mitigation = "Mitigation: Implement account-based rate limiting (e.g., maximum 5 failed login attempts per minute per user ID). Also, implement IP-based rate limiting on the login endpoint to prevent enumeration attacks."
            
        # --- Handle Existing findings ---
        elif "Outdated Web Server" in v:
            severity_ai = "Medium"
            mitigation = "Mitigation: Immediately upgrade the Apache web server to the latest stable version to address known vulnerabilities and security patches."
        elif "Sensitive File Disclosure" in v and "Backup" in v:
            severity_ai = "High"
            mitigation = "Mitigation: Remove the backup file (admin.zip) from the public web root. Configure web server rules to explicitly deny access to sensitive file types."
        elif "Sensitive File Disclosure" in v or "File Existence Confirmed" in v:
            severity_ai = finding.get('severity', "Medium")
            mitigation = "Mitigation: Implement access control (e.g., IP restriction, authentication, or server-side denial) for the sensitive path, or remove the file/folder if not necessary for production access. Check the contents of the file to confirm its sensitivity."
        elif "CGI Endpoint" in v:
            severity_ai = "Low"
            mitigation = "Mitigation: If not in use, disable the CGI module on the web server. If in use, ensure all CGI scripts are securely written and use strict input validation."
        elif "Exposed Administrative Interface" in v:
            severity_ai = "High"
            mitigation = "Mitigation: Implement access control, such as IP whitelisting or strong two-factor authentication, to restrict access to the administrative path. Rename the path from a common name like '/admin' to a unique, non-guessable URL."
        elif "Exposed Backup Directory" in v:
            severity_ai = "Medium"
            mitigation = "Mitigation: Immediately secure the directory by restricting public access using web server configuration. If backups must be accessed, require authentication."
        elif "Exposed Directory" in v:
            severity_ai = "Low"
            mitigation = "Mitigation: If this directory contains non-critical assets, ensure directory listing is disabled to prevent unnecessary information disclosure. If it contains sensitive files, restrict access."
        elif "XSS" in v:
            severity_ai = "High"
            mitigation = "Mitigation: Implement context-aware output encoding on all user-controlled variables. Specifically, encode the 'search' parameter value using the target language's built-in HTML encoding function before rendering it in the HTML body."
        elif "SQL Injection" in v:
            severity_ai = "Critical"
            mitigation = "Mitigation: **CRITICAL FIX**: Rewrite the database query to use **Prepared Statements** (Parameterized Queries). NEVER concatenate user input directly into SQL queries. Ensure the 'id' parameter is cast to an integer before use."
        elif "Missing Security Header" in v or "Weak CSP Configuration" in v:
            severity_ai = "Medium"
            header = v.split(': ')[1] if 'Missing Security Header' in v else 'Content-Security-Policy'
            mitigation = f"Mitigation: Configure the web server to include or harden the `{header}` header. For CSP, refactor inline scripts/styles and remove 'unsafe-inline'."
        elif "Connection Error" in v:
            severity_ai = "Critical"
            mitigation = "Mitigation: This is a system-level failure. Check firewall rules, network connectivity, and ensure the target service is running on the expected port."
        
        simulated_response.append({
            "vulnerability": finding['vulnerability'],
            "url": finding['url'],
            "severity": severity_ai,
            "technical_poc": finding['poc'],
            "ai_mitigation": mitigation
        })
    return simulated_response

def call_gemini_api(findings, proxy_settings=None, retries=3):
    """
    Implements the real structure for calling the Gemini API with structured output and backoff.
    Uses proxy for the API call.
    """
    if not API_KEY:
        print(f"{Colors.WARNING}API Key is empty. Using simulated AI response.{Colors.ENDC}")
        time.sleep(1)
        return get_simulated_ai_response(findings)
    
    response_schema = {
        "type": "ARRAY",
        "items": {
            "type": "OBJECT",
            "properties": {
                "vulnerability": {"type": "STRING", "description": "The exact name of the vulnerability."},
                "url": {"type": "STRING", "description": "The affected URL."},
                "severity": {"type": "STRING", "description": "The final, analyzed severity (Critical, High, Medium, Low)."},
                "technical_poc": {"type": "STRING", "description": "The technical proof-of-concept string."},
                "ai_mitigation": {"type": "STRING", "description": "Specific, actionable, language-agnostic code-level mitigation recommendation."}
            },
            "required": ["vulnerability", "url", "severity", "technical_poc", "ai_mitigation"]
        }
    }
    
    system_prompt = (
        "Act as a Certified Ethical Hacker and developer consultant. Analyze the provided raw technical vulnerability report (JSON format). "
        "For each finding, you must assign a finalized severity and generate a specific, actionable, language-agnostic "
        "code-level mitigation recommendation for the developer. STRICTLY provide the output as a JSON array matching the required schema."
    )
    user_query = f"Analyze the following raw technical vulnerability data for mitigation and severity refinement:\n\n{json.dumps(findings, indent=2)}"
    
    payload = {
        "contents": [{"parts": [{"text": user_query}]}],
        "systemInstruction": {"parts": [{"text": system_prompt}]},
        "generationConfig": {
            "responseMimeType": "application/json",
            "responseSchema": response_schema
        }
    }
    
    headers = {'Content-Type': 'application/json'}
    
    for attempt in range(retries):
        try:
            print(f"{Colors.OKBLUE}Attempt {attempt + 1}: Calling Gemini API for contextual remediation advice...{Colors.ENDC}")
            response = requests.post(API_URL, headers=headers, json=payload, timeout=30, proxies=proxy_settings)
            response.raise_for_status()

            result = response.json()
            
            json_text = result['candidates'][0]['content']['parts'][0]['text']
            final_findings = json.loads(json_text)
            
            print(f"{Colors.OKGREEN}AI Analysis successful. Received {len(final_findings)} structured findings.{Colors.ENDC}")
            return final_findings

        except requests.exceptions.RequestException as e:
            wait_time = (2 ** attempt) + random.uniform(0, 1)
            # Suppress logging of retries as errors in the console per instructions
            time.sleep(wait_time)
        except (KeyError, json.JSONDecodeError):
            wait_time = (2 ** attempt) + random.uniform(0, 1)
            time.sleep(wait_time)
    
    print(f"{Colors.FAIL}Failed to get AI analysis after {retries} attempts. Returning raw findings.{Colors.ENDC}")
    return findings

def get_ai_mitigation_and_score(findings, proxy_settings=None):
    """Orchestrates the AI call and processes the results."""
    print(f"{Colors.HEADER}{Colors.BOLD}--- Phase: AI Analysis (Structured Gemini API) ---{Colors.ENDC}")
    
    if not findings:
        return []

    final_findings = call_gemini_api(findings, proxy_settings=proxy_settings)
        
    return final_findings

def calculate_summary_stats(final_findings):
    """Calculates summary statistics for the report."""
    summary = {
        'Critical': 0,
        'High': 0,
        'Medium': 0,
        'Low': 0,
        'Total_Findings': len(final_findings),
        'Overall_Risk': 'Low'
    }
    
    for finding in final_findings:
        sev = finding['severity']
        if sev in summary:
            summary[sev] += 1
            
    if summary['Critical'] > 0:
        summary['Overall_Risk'] = 'CRITICAL'
    elif summary['High'] > 0:
        summary['Overall_Risk'] = 'HIGH'
    elif summary['Medium'] > 0:
        summary['Overall_Risk'] = 'MEDIUM'
    
    return summary

def generate_report_html(target_url, domain, recon_data, final_findings, scan_mode, proxy_settings=None):
    """Generates the final structured HTML report with Chart.js visualization."""
    filename = f"aegisscan_report_{urlparse(target_url).netloc.replace('.', '_')}_{scan_mode}.html"
    
    current_time = time.strftime('%Y-%m-%d %H:%M:%S UTC')
    summary_stats = calculate_summary_stats(final_findings)
    
    # 1. Prepare Chart Data (JSON for JavaScript)
    chart_data = json.dumps([
        summary_stats['Critical'],
        summary_stats['High'],
        summary_stats['Medium'],
        summary_stats['Low']
    ])

    # 2. Prepare Findings HTML
    findings_html = []
    if final_findings and scan_mode != 'network':
        sorted_findings = sorted(final_findings, key=lambda x: {'Critical': 4, 'High': 3, 'Medium': 2, 'Low': 1}.get(x['severity'], 0), reverse=True)

        for i, finding in enumerate(sorted_findings, 1):
            severity_class = finding['severity'].lower()
            findings_html.append(f"""
                <div class="finding-card {severity_class}">
                    <h3 class="finding-title">
                        {i}. <span class="severity-badge {severity_class}">[{finding['severity']}]</span> {finding['vulnerability']}
                    </h3>
                    <p><strong>Affected URL:</strong> <code>{finding['url']}</code></p>
                    
                    <h4>Technical Proof-of-Concept (PoC):</h4>
                    <pre class="poc-code">{finding['technical_poc']}</pre>
                    
                    <h4>AI-Generated Mitigation Recommendation:</h4>
                    <pre class="mitigation-code">{finding['ai_mitigation']}</pre>
                </div>
            """)

    # 3. Prepare Reconnaissance HTML
    recon_html = ""
    if 'nmap' in recon_data or 'nikto' in recon_data or 'subdomains' in recon_data:
        recon_html += "<h2>1. External Tool Output & Target Discovery</h2>"

        if 'nmap' in recon_data:
             recon_html += f"""
                <h3>Network Scanner (Nmap) Summary</h3>
                <ul>
                    <li><strong>Domain:</strong> {domain}</li>
                    <li><strong>Network Ports:</strong> {recon_data['nmap'].get('ports', 'N/A')}</li>
                    <li><strong>Observed Services:</strong> {recon_data['nmap'].get('services', 'N/A')}</li>
                    <li><strong>OS/Server Guess:</strong> {recon_data['nmap'].get('os_guess', 'N/A')}</li>
                </ul>
             """
        
        if 'subdomains' in recon_data and recon_data['subdomains']:
            recon_html += "<h3>Passive Subdomain Enumeration</h3>"
            recon_html += f"<p>The following {len(recon_data['subdomains'])} related subdomains were discovered:</p>"
            recon_html += "<pre class='recon-code'>"
            recon_html += "\n".join(recon_data['subdomains'])
            recon_html += "</pre>"

        if 'nikto' in recon_data and recon_data['nikto']:
            recon_html += "<h3>Footprinting (Nikto/Configuration Scan) (Simulated)</h3>"
            recon_html += "<pre class='recon-code'>"
            recon_html += "\n".join(recon_data['nikto'])
            recon_html += "</pre>"
    
    # 4. Construct the full HTML document
    html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AegisScan Security Report - {domain}</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.2/dist/chart.umd.min.js"></script>
    <style>
        body {{
            font-family: Arial, sans-serif;
            margin: 0;
            padding: 30px;
            color: #333;
            background-color: #f7f7f7;
            line-height: 1.6;
        }}
        .report-container {{
            max-width: 1000px;
            margin: auto;
            background: #fff;
            padding: 40px;
            box-shadow: 0 4px 8px rgba(0,0,0,0.1);
        }}
        h1, h2, h3, h4 {{ color: #2c3e50; border-bottom: 2px solid #eee; padding-bottom: 5px; margin-top: 20px; }}
        h1 {{ border-bottom: 4px solid #3498db; }}
        .header-section {{ margin-bottom: 30px; }}
        .header-section p {{ margin: 5px 0; }}

        .summary-box {{
            display: flex;
            justify-content: space-between;
            gap: 20px;
            margin-top: 20px;
        }}
        .risk-level {{
            padding: 15px 25px;
            border-radius: 8px;
            color: white;
            font-size: 1.2em;
            font-weight: bold;
            text-align: center;
            flex-grow: 1;
        }}
        .risk-critical {{ background-color: #e74c3c; }}
        .risk-high {{ background-color: #e67e22; }}
        .risk-medium {{ background-color: #f1c40f; }}
        .risk-low {{ background-color: #2ecc71; }}

        .chart-container {{
            width: 300px;
            height: 300px;
            margin: 20px auto;
            background: #fff;
            padding: 20px;
            border: 1px solid #ddd;
            border-radius: 8px;
        }}
        
        table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 15px;
        }}
        th, td {{ border: 1px solid #ddd; padding: 10px; text-align: left; }}
        th {{ background-color: #3498db; color: white; }}
        tr:nth-child(even) {{ background-color: #f2f2f2; }}
        
        .finding-card {{
            border: 1px solid #ddd;
            padding: 15px;
            margin-bottom: 20px;
            border-radius: 6px;
        }}
        .finding-card.critical {{ border-left: 5px solid #e74c3c; }}
        .finding-card.high {{ border-left: 5px solid #e67e22; }}
        .finding-card.medium {{ border-left: 5px solid #f1c40f; }}
        .finding-card.low {{ border-left: 5px solid #2ecc71; }}

        .severity-badge {{
            padding: 2px 8px;
            border-radius: 4px;
            color: white;
            font-size: 0.8em;
            font-weight: normal;
            margin-left: 10px;
        }}
        .severity-badge.critical {{ background-color: #e74c3c; }}
        .severity-badge.high {{ background-color: #e67e22; }}
        .severity-badge.medium {{ background-color: #f1c40f; color: #333; }}
        .severity-badge.low {{ background-color: #2ecc71; }}

        pre {{
            background: #ecf0f1;
            padding: 10px;
            border-radius: 4px;
            overflow-x: auto;
            font-size: 0.9em;
            white-space: pre-wrap;
            word-wrap: break-word;
        }}
        
        /* Print Styles for PDF conversion */
        @media print {{
            body {{ background-color: #fff; padding: 0; }}
            .report-container {{ box-shadow: none; padding: 0; }}
            .summary-box {{ flex-direction: column; }}
            .chart-container {{ page-break-before: always; }}
        }}
    </style>
</head>
<body>
    <div class="report-container">
        <!-- REPORT HEADER -->
        <div class="header-section">
            <h1 style="color: #3498db; text-align: center;">***AegisScan*** Security Analysis Report</h1>
            <p><strong>Date Generated:</strong> {current_time}</p>
            <p><strong>Target URL:</strong> {target_url}</p>
            <p><strong>Scan Mode:</strong> {scan_mode.upper()}</p>
            <p><strong>Proxy Status:</strong> {'Active - ' + list(proxy_settings.values())[0] if proxy_settings else 'Inactive (Direct Connection)'}</p>
        </div>

        <!-- EXECUTIVE SUMMARY -->
        <h2>0. Executive Summary & Risk Analysis</h2>
        <div class="summary-box">
            <div class="risk-level risk-{summary_stats['Overall_Risk'].lower()}">
                Overall Risk Level: {summary_stats['Overall_Risk']}
            </div>
            <table style="width: 50%;">
                <thead>
                    <tr><th>Severity</th><th>Count</th></tr>
                </thead>
                <tbody>
                    <tr><td><strong>CRITICAL</strong></td><td>{summary_stats['Critical']}</td></tr>
                    <tr><td><strong>HIGH</strong></td><td>{summary_stats['High']}</td></tr>
                    <tr><td><strong>MEDIUM</strong></td><td>{summary_stats['Medium']}</td></tr>
                    <tr><td><strong>LOW</strong></td><td>{summary_stats['Low']}</td></tr>
                    <tr><td><strong>TOTAL FINDINGS</strong></td><td><strong>{summary_stats['Total_Findings']}</strong></td></tr>
                </tbody>
            </table>
        </div>
        
        <!-- VISUALIZATION -->
        <h3>Vulnerability Score Distribution</h3>
        <div class="chart-container">
            <canvas id="severityChart"></canvas>
        </div>

        <!-- RECONNAISSANCE -->
        {recon_html}

        <!-- FINDINGS -->
        <h2>2. AI-Prioritized Vulnerability Findings ({summary_stats['Total_Findings']} Total)</h2>
        {''.join(findings_html)}
        
        <!-- DISCLAIMER -->
        <hr style="margin-top: 50px;">
        <h4 style="color: #e74c3c;">***CRITICAL DISCLAIMER***</h4>
        <p style="font-size: 0.9em; color: #e74c3c; font-weight: bold;">
        This tool is for **educational and authorized ethical hacking purposes only**. 
        You MUST have explicit, written permission from the asset owner before scanning any target. 
        Unauthorized scanning is illegal and unethical. Use this report responsibly.
        </p>

    </div>
    <script>
        const ctx = document.getElementById('severityChart');
        const data = {chart_data};

        new Chart(ctx, {{
            type: 'pie',
            data: {{
                labels: ['Critical', 'High', 'Medium', 'Low'],
                datasets: [{{
                    label: '# of Findings',
                    data: data,
                    backgroundColor: [
                        '#e74c3c', // Critical
                        '#e67e22', // High
                        '#f1c40f', // Medium
                        '#2ecc71'  // Low
                    ],
                    hoverOffset: 4
                }}]
            }},
            options: {{
                responsive: true,
                plugins: {{
                    legend: {{
                        position: 'top',
                    }},
                    title: {{
                        display: false,
                        text: 'Vulnerability Severity Distribution'
                    }}
                }}
            }}
        }});
    </script>
</body>
</html>
"""
    
    with open(filename, "w") as f:
        f.write(html_content)
        
    return html_content, filename

def run_scan(target_url, scan_mode, use_proxy, nmap_flags):
    """The main logic for running the security scan, separated from the CLI interaction."""
    
    if not target_url.startswith(('http://', 'https://')):
        print(f"{Colors.FAIL}Error: Target URL must include the scheme (http:// or https://).{Colors.ENDC}")
        return

    print(f"{Colors.HEADER}{Colors.BOLD}--- ***AegisScan*** Start ---{Colors.ENDC}")
    print(f"{Colors.FAIL}{Colors.BOLD}***WARNING: EDUCATIONAL USE ONLY. Unauthorized scanning is illegal.***{Colors.ENDC}")
    print(f"Target: {target_url} | Mode: {scan_mode.upper()} | Proxy Enabled: {'Yes' if use_proxy else 'No'}")
    
    proxy_settings = None
    if use_proxy:
        working_proxies = fetch_and_validate_proxies()
        proxy_settings = select_user_proxy(working_proxies)
        
    print("-" * 40)
    
    domain, parsed_url = get_target_domain(target_url)
    all_findings = []
    recon_data = {}
    final_findings_with_ai = []

    # --- Conditional Execution based on Scan Mode ---
    
    # Discovery Phase
    if scan_mode in ["recon", "scan", "network"]:
        # Network Scanning (Nmap part)
        print(f"{Colors.HEADER}{Colors.BOLD}--- Phase: Network Scanner (Nmap) ---{Colors.ENDC}")
        # Note: run_external_tool is responsible for handling missing Nmap installation
        recon_data['nmap'] = run_external_tool(['nmap', domain], "Nmap", domain=domain, nmap_flags=nmap_flags) 
        
    if scan_mode in ["recon", "scan"]:
        # Passive Subdomain Enumeration (New)
        print(f"\n{Colors.HEADER}{Colors.BOLD}--- Phase: External Discovery & Footprinting ---{Colors.ENDC}")
        recon_data['subdomains'] = simulate_passive_subdomain_enum(domain, proxy_settings=proxy_settings)
        
        # Simulated Nikto
        recon_data['nikto'] = run_external_tool(['nikto', '-h', domain], "Nikto")
        if recon_data['nikto']:
            nikto_findings = process_nikto_output_for_ai(recon_data['nikto'], target_url)
            all_findings.extend(nikto_findings)

    # Web Application Scanning Phase (Includes Proxy Usage)
    if scan_mode in ["recon", "scan"]:
        print(f"\n{Colors.HEADER}{Colors.BOLD}--- Phase: HTTP/S Web Application Checks ---{Colors.ENDC}")
        
        # Real HTTP Header Check (Uses Proxy)
        all_findings.extend(check_security_headers(target_url, proxy_settings=proxy_settings))
        
        # Real Sensitive File Check (Uses Proxy)
        all_findings.extend(check_for_known_files(target_url, proxy_settings=proxy_settings))
        
        # Simulated Directory Brute-Forcing (Uses Proxy info for reporting)
        all_findings.extend(simulate_directory_bruteforce(target_url, proxy_settings=proxy_settings))
        
    # Deep Application Vulnerability Simulation Phase (New/Updated for full 'scan' mode)
    if scan_mode == "scan":
        print(f"\n{Colors.HEADER}{Colors.BOLD}--- Phase: Deep Vulnerability Simulation & Fuzzing ---{Colors.ENDC}")
        
        # Simulated Deep Web Scan (XSS, SQLi)
        all_findings.extend(simulate_deep_vulnerability_scan(target_url, proxy_settings=proxy_settings))
        
        # Simulated Input Fuzzing (New - Uses Proxy)
        all_findings.extend(simulate_input_fuzzing(target_url, proxy_settings=proxy_settings))
        
        # Simulated Login Bruteforce (New - Uses Proxy)
        all_findings.extend(simulate_login_bruteforce(target_url, proxy_settings=proxy_settings))
        
        print(f"{Colors.OKGREEN}Found {len(all_findings)} raw issues.{Colors.ENDC}")
        
        # AI Analysis (Phase 3) - Uses Proxy for API call
        final_findings_with_ai = get_ai_mitigation_and_score(all_findings, proxy_settings=proxy_settings)
    else:
        # For 'recon' and 'network' modes, report on all raw findings collected
        final_findings_with_ai = all_findings

    # --- Final Reporting Prompt ---
    print("-" * 40)
    
    if final_findings_with_ai or recon_data:
        print(f"{Colors.OKGREEN}Scan complete. Findings were collected (Total: {len(final_findings_with_ai)}).{Colors.ENDC}")
        
        while True:
            save_choice = input(f"{Colors.BOLD}Do you want to generate and save the HTML report now (for PDF conversion)? (Y/n): {Colors.ENDC}").strip().lower()
            if save_choice in ['y', 'yes', '']:
                print(f"{Colors.OKBLUE}Generating professional HTML report (including Chart.js visualization)...{Colors.ENDC}")
                try:
                    # Generate the HTML report
                    html_report, filename = generate_report_html(target_url, domain, recon_data, final_findings_with_ai, scan_mode, proxy_settings=proxy_settings)
                    print(f"{Colors.OKGREEN}{Colors.BOLD}Report saved successfully to {filename}. Open it in a browser and use 'Print to PDF' to create a final document.{Colors.ENDC}")
                except Exception as e:
                    print(f"{Colors.FAIL}Error during HTML report generation: {e}{Colors.ENDC}")
                break
            elif save_choice in ['n', 'no']:
                print(f"{Colors.WARNING}Report generation skipped. Data will not be saved.{Colors.ENDC}")
                break
            else:
                print(f"{Colors.FAIL}Invalid choice. Please enter 'y' or 'n'.{Colors.ENDC}")
    else:
        print(f"{Colors.WARNING}Scan mode '{scan_mode}' executed but yielded no findings or data to report. Skipping report generation.{Colors.ENDC}")
    print("-" * 40)


def interactive_cli():
    """Provides an interactive menu for the user if no arguments are passed."""
    
    while True:
        # Launch Screen and Main Menu
        print(f"\n{Colors.HEADER}{Colors.BOLD}--- ***AegisScan*** Main Menu ---{Colors.ENDC}")
        print(f"{Colors.FAIL}{Colors.BOLD}***WARNING: This tool is for EDUCATIONAL USE ONLY. Unauthorized scanning is illegal.***{Colors.ENDC}")
        print(f"{Colors.WARNING}Note: Nmap must be installed and in your PATH for network scanning.{Colors.ENDC}")
        print("\nSelect an option:")
        print(f"  {Colors.BOLD}1. Security Scan{Colors.ENDC} (Run full or reconnaissance scans against a target URL)")
        print(f"  {Colors.BOLD}2. Google Dork Generator{Colors.ENDC} (Generate OSINT queries from a keyword)")
        print(f"  {Colors.BOLD}3. Exit{Colors.ENDC}")

        main_choice = input(f"{Colors.BOLD}Enter choice (1-3): {Colors.ENDC}").strip()

        if main_choice == '3':
            print(f"{Colors.OKBLUE}Exiting AegisScan. Use responsibly.{Colors.ENDC}")
            break
        
        elif main_choice == '2':
            google_dork_generator()
            continue

        elif main_choice == '1':
            # --- START SCAN SETUP ---

            # 1. Get Target URL
            target_url = ""
            while not target_url.startswith(('http://', 'https://')):
                target_url = input(f"{Colors.BOLD}Enter Target URL (e.g., https://example.com): {Colors.ENDC}").strip()
                if not target_url.startswith(('http://', 'https://')):
                    print(f"{Colors.FAIL}URL must start with http:// or https://.{Colors.ENDC}")

            # 2. Get Scan Mode
            scan_mode = ""
            valid_modes = {'1': 'scan', '2': 'recon', '3': 'network'}
            while scan_mode not in valid_modes.values():
                print("\nSelect Scan Mode:")
                print(f"  {Colors.BOLD}1. scan{Colors.ENDC} (Full Web App, Fuzzing, Nmap, AI Analysis - Recommended)")
                print(f"  {Colors.BOLD}2. recon{Colors.ENDC} (Footprinting, Headers, Sensitive Files, Nmap - Faster)")
                print(f"  {Colors.BOLD}3. network{Colors.ENDC} (Nmap Ports/Services only - Fastest)")
                mode_choice = input(f"{Colors.BOLD}Enter choice (1-3): {Colors.ENDC}").strip()
                scan_mode = valid_modes.get(mode_choice, "")
                if not scan_mode:
                    print(f"{Colors.FAIL}Invalid choice. Please enter 1, 2, or 3.{Colors.ENDC}")

            # 3. Get Proxy Setting
            use_proxy = False
            proxy_choice = input(f"\n{Colors.BOLD}Do you want to use a proxy for anonymity? (y/N): {Colors.ENDC}").strip().lower()
            if proxy_choice == 'y':
                use_proxy = True
            
            # 4. Get Nmap Flags (Display Options first)
            display_nmap_options()
            default_nmap_flags = "-Pn -F"
            nmap_flags = input(f"\n{Colors.BOLD}Enter Nmap Flags (Default: '{default_nmap_flags}'): {Colors.ENDC}")
            if not nmap_flags:
                nmap_flags = default_nmap_flags
            
            print("-" * 40)
            
            # Run the core logic
            run_scan(target_url, scan_mode, use_proxy, nmap_flags)
        
        else:
            print(f"{Colors.FAIL}Invalid choice. Please enter 1, 2, or 3.{Colors.ENDC}")


def main():
    # Check if we are running in interactive mode (no arguments provided besides the script name)
    if len(sys.argv) == 1:
        interactive_cli()
        return

    # Launch Screen in CLI Mode
    print(f"\n{Colors.HEADER}{Colors.BOLD}--- ***AegisScan*** CLI Launch ---{Colors.ENDC}")
    print(f"{Colors.FAIL}{Colors.BOLD}***WARNING: This tool is for EDUCATIONAL USE ONLY. Unauthorized scanning is illegal.***{Colors.ENDC}")
    print("-" * 40)

    # If arguments are provided, use the old command-line parsing method for compatibility
    parser = argparse.ArgumentParser(description=f"{Colors.BOLD}AegisScan: Advanced Open Source Web Security Scanner (Command Line Mode){Colors.ENDC}")
    parser.add_argument("target", nargs='?', help="The full URL to scan (e.g., http://example.com or https://example.com). Required for scan/recon/network modes.")
    parser.add_argument("--mode", default="scan", choices=["scan", "recon", "network", "dork"], 
                        help="Specify the operation mode: 'scan' (full), 'recon' (fast footprinting), 'network' (ports/services only), or 'dork' (Google Dorking Generator).")
    parser.add_argument("--dork-keyword", help="Keyword to use when --mode is 'dork'.")
    parser.add_argument("--nmap-flags", default="-Pn -F",
                        help="Optional flags to pass to Nmap (e.g., '-sV' for version detection). Default: '-Pn -F' (Fast Scan)")
    parser.add_argument("--use-proxy", action="store_true", 
                        help="Enable proxy selection for HTTP anonymity.")
    args = parser.parse_args()
    
    if args.mode == "dork":
        if args.dork_keyword:
            google_dork_generator_cli(args.dork_keyword)
        else:
            print(f"{Colors.FAIL}Error: --dork-keyword is required when --mode is 'dork'.{Colors.ENDC}")
            parser.print_help()
    elif args.target:
        # For non-dorking modes, run the scan logic
        run_scan(args.target, args.mode, args.use_proxy, args.nmap_flags)
    else:
        print(f"{Colors.FAIL}Error: Target URL is required for modes 'scan', 'recon', and 'network'.{Colors.ENDC}")
        parser.print_help()

def google_dork_generator_cli(keyword):
    """Generates dorks from CLI argument."""
    print(f"\n{Colors.OKGREEN}{Colors.BOLD}Generated Dork Queries for '{keyword}':{Colors.ENDC}")
    dork_patterns = [
        (f"{keyword} filetype:pdf", "Finds public PDF documents containing the keyword."),
        (f"intitle:index of {keyword}", "Searches for public directory listings."),
        (f"inurl:/{keyword}/admin login", "Finds login pages or admin panels using the keyword in the URL."),
        (f'"{keyword}" "database backup"', "Finds exposed database backup files."),
    ]
    for dork, description in dork_patterns:
        print(f"\n{Colors.OKBLUE}Dork:{Colors.ENDC} {dork}")
        print(f"  {Colors.WARNING}Desc:{Colors.ENDC} {description}")
    print("-" * 40)


if __name__ == "__main__":
    main()
