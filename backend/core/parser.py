import re
from bs4 import BeautifulSoup, NavigableString
from typing import List, Tuple

def clean_html(html_content: str) -> str:
    """
    Clean HTML content by removing navigation, headers, footers, and other non-content elements.
    
    Args:
        html_content (str): Raw HTML content
        
    Returns:
        str: Cleaned HTML content
    """
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # Remove script and style elements
    for element in soup(['script', 'style']):
        element.decompose()
        
    # Remove navigation elements (common classes and IDs)
    nav_selectors = [
        '[class*="nav"]',
        '[class*="menu"]',
        '[class*="header"]',
        '[class*="footer"]',
        '[class*="sidebar"]',
        '[id*="nav"]',
        '[id*="menu"]',
        '[id*="header"]',
        '[id*="footer"]',
        '[id*="sidebar"]'
    ]
    
    for selector in nav_selectors:
        for element in soup.select(selector):
            element.decompose()
    
    # Remove common non-content elements
    unwanted_tags = ['nav', 'header', 'footer', 'aside', 'noscript', 'meta', 'link']
    for tag in unwanted_tags:
        for element in soup.find_all(tag):
            element.decompose()
            
    return str(soup)

def extract_content(html_content: str) -> List[Tuple[str, str]]:
    """
    Extract headings and paragraphs from cleaned HTML content.
    
    Args:
        html_content (str): Cleaned HTML content
        
    Returns:
        List[Tuple[str, str]]: List of (heading, content) tuples
    """
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # Find all headings (h1-h6) and their associated content
    content_blocks = []
    current_heading = ""
    
    # Process all elements in order
    for element in soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'pre']):
        if element.name.startswith('h'):
            # This is a heading - store the previous content block if exists
            if current_heading:
                content_blocks.append((current_heading, ""))
            
            # Set new heading
            current_heading = element.get_text(strip=True)
        elif element.name == 'p':
            # This is a paragraph - append to current heading's content
            if current_heading:
                # Get the text content, preserving line breaks
                text = element.get_text(strip=False)
                # Clean up extra whitespace
                text = re.sub(r'\s+', ' ', text).strip()
                if text:
                    # If we already have content for this heading, append to it
                    if content_blocks and content_blocks[-1][0] == current_heading:
                        content_blocks[-1] = (current_heading, content_blocks[-1][1] + " " + text)
                    else:
                        content_blocks.append((current_heading, text))
        elif element.name == 'pre':
            # This is a code block - extract the code
            if current_heading:
                code_text = element.get_text(strip=True)
                if code_text:
                    # If we already have content for this heading, append to it
                    if content_blocks and content_blocks[-1][0] == current_heading:
                        content_blocks[-1] = (current_heading, content_blocks[-1][1] + "\n" + code_text)
                    else:
                        content_blocks.append((current_heading, code_text))
    
    # Handle any remaining content
    if current_heading:
        content_blocks.append((current_heading, ""))
    
    return content_blocks

def extract_headings_and_text(html_content: str) -> List[Tuple[str, str]]:
    """
    Extract headings and their associated text content.
    
    Args:
        html_content (str): HTML content to parse
        
    Returns:
        List[Tuple[str, str]]: List of (heading, text) tuples
    """
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # Remove script and style elements
    for element in soup(['script', 'style']):
        element.decompose()
        
    # Remove navigation elements
    for element in soup.select('[class*="nav"], [class*="menu"], [class*="header"], [class*="footer"], [id*="nav"], [id*="menu"], [id*="header"], [id*="footer"]'):
        element.decompose()
    
    # Find all headings and their following text
    content_blocks = []
    current_heading = ""
    current_content = ""
    
    # Process all elements in order
    for element in soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'pre']):
        if element.name.startswith('h'):
            # Save previous heading and content if exists
            if current_heading:
                content_blocks.append((current_heading, current_content.strip()))
            
            # Start new heading
            current_heading = element.get_text(strip=True)
            current_content = ""
        elif element.name in ['p', 'pre']:
            # Append text to current heading
            text = element.get_text(strip=False)
            # Clean up extra whitespace
            text = re.sub(r'\s+', ' ', text).strip()
            if text:
                if current_content:
                    current_content += " " + text
                else:
                    current_content = text
    
    # Don't forget the last heading
    if current_heading:
        content_blocks.append((current_heading, current_content.strip()))
        
    return content_blocks