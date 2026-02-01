import re
from urllib.parse import urlparse


def is_valid_url(url: str) -> bool:
    """
    Validate if the provided string is a valid URL.
    
    Args:
        url (str): The URL to validate
        
    Returns:
        bool: True if valid URL, False otherwise
    """
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except Exception:
        return False


def get_domain(url: str) -> str:
    """
    Extract domain from URL.
    
    Args:
        url (str): The URL to extract domain from
        
    Returns:
        str: Domain portion of the URL
    """
    try:
        parsed_url = urlparse(url)
        return parsed_url.netloc
    except Exception:
        return ""


def is_same_domain(base_url: str, target_url: str) -> bool:
    """
    Check if target URL belongs to the same domain as base URL.
    
    Args:
        base_url (str): The base URL to compare against
        target_url (str): The target URL to check
        
    Returns:
        bool: True if same domain, False otherwise
    """
    try:
        base_domain = get_domain(base_url)
        target_domain = get_domain(target_url)
        return base_domain == target_domain
    except Exception:
        return False


def normalize_url(url: str, base_url: str) -> str:
    """
    Normalize a URL by resolving relative paths against the base URL.
    
    Args:
        url (str): The URL to normalize
        base_url (str): The base URL for reference
        
    Returns:
        str: Normalized absolute URL
    """
    try:
        # If it's already an absolute URL, return as-is
        if url.startswith(('http://', 'https://')):
            return url
            
        # If it's a relative URL, resolve it against the base URL
        parsed_base = urlparse(base_url)
        if url.startswith('/'):
            # Absolute path relative to domain
            return f"{parsed_base.scheme}://{parsed_base.netloc}{url}"
        else:
            # Relative path
            base_path = parsed_base.path.rsplit('/', 1)[0] if '/' in parsed_base.path else ''
            if base_path and not base_path.endswith('/'):
                base_path += '/'
            return f"{parsed_base.scheme}://{parsed_base.netloc}{base_path}{url}"
    except Exception:
        return url