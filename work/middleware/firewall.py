import logging
import re
from django.http import JsonResponse

# Define security rules
BLOCKED_IPS = ["192.168.1.100", "45.33.21.23"]  # Example blocked IPs
BLOCKED_USER_AGENTS = ["BadBot", "ScraperBot"]  # Block bad bots

SQLI_PATTERNS = [
    r"(?i)(union(\s+all)?\s+select)",
    r"(?i)(select\s+\*\s+from)",
    r"(?i)(insert\s+into\s+\w+)",
    r"(?i)(update\s+\w+\s+set\s+\w+)",
    r"(?i)(delete\s+from\s+\w+)",
    r"(?i)(drop\s+table\s+\w+)",
    r"(?i)(--\s|\s--)"
]

XSS_PATTERNS = [
    r"(?i)(<script.*?>.*?</script>)",
    r"(?i)(javascript:)",
    r"(?i)(onload=)",
    r"(?i)(onerror=)"
]

logger = logging.getLogger("firewall")

class FirewallMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        ip = self.get_client_ip(request)
        user_agent = request.META.get("HTTP_USER_AGENT", "")
        request_data = request.GET.urlencode() + request.POST.urlencode()

        # Block bad IPs
        if ip in BLOCKED_IPS:
            logger.warning(f"Blocked IP: {ip}")
            return JsonResponse({"error": "Access denied"}, status=403)

        # Block bad bots
        if any(bot in user_agent for bot in BLOCKED_USER_AGENTS):
            logger.warning(f"Blocked Bot: {user_agent}")
            return JsonResponse({"error": "Bot access denied"}, status=403)

        # Block SQL Injection
        if any(re.search(pattern, request_data) for pattern in SQLI_PATTERNS):
            logger.warning(f"Blocked SQL Injection Attempt: {request_data}")
            return JsonResponse({"error": "Malicious activity detected"}, status=403)

        # Block XSS Attacks
        if any(re.search(pattern, request_data) for pattern in XSS_PATTERNS):
            logger.warning(f"Blocked XSS Attack: {request_data}")
            return JsonResponse({"error": "Malicious activity detected"}, status=403)

        return self.get_response(request)

    def get_client_ip(self, request):
        x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
        if x_forwarded_for:
            ip = x_forwarded_for.split(",")[0]
        else:
            ip = request.META.get("REMOTE_ADDR")
        return ip