import asyncio
import logging
from typing import List, Set
from urllib.parse import urljoin, urlparse
import httpx
from bs4 import BeautifulSoup
from utils.url_utils import is_same_domain, normalize_url

logger = logging.getLogger(__name__)

class Crawler:
    def __init__(self, base_url: str, max_pages: int = 100, delay: float = 0.1):
        """
        Initialize the crawler.
        
        Args:
            base_url (str): The base URL to crawl
            max_pages (int): Maximum number of pages to crawl
            delay (float): Delay between requests in seconds
        """
        self.base_url = base_url
        self.domain = urlparse(base_url).netloc
        self.max_pages = max_pages
        self.delay = delay
        self.visited_urls: Set[str] = set()
        self.discovered_urls: Set[str] = set()
        
    async def fetch_page(self, url: str, client: httpx.AsyncClient) -> tuple[str, str]:
        """
        Fetch a single page and return its content.
        
        Args:
            url (str): URL to fetch
            client (httpx.AsyncClient): HTTP client
            
        Returns:
            tuple[str, str]: URL and HTML content
        """
        try:
            logger.debug(f"Fetching: {url}")
            response = await client.get(url, timeout=10.0)
            response.raise_for_status()
            return url, response.text
        except Exception as e:
            logger.error(f"Failed to fetch {url}: {str(e)}")
            return url, ""
            
    async def discover_links(self, html_content: str, base_url: str) -> List[str]:
        """
        Discover internal links from HTML content.
        
        Args:
            html_content (str): HTML content to parse
            base_url (str): Base URL for link resolution
            
        Returns:
            List[str]: List of discovered URLs
        """
        soup = BeautifulSoup(html_content, 'html.parser')
        links = []
        
        # Find all anchor tags with href attributes
        for link in soup.find_all('a', href=True):
            href = link['href']
            # Convert relative URLs to absolute URLs
            absolute_url = normalize_url(href, base_url)
            
            # Only include links that are on the same domain
            if is_same_domain(self.base_url, absolute_url):
                links.append(absolute_url)
                
        return list(set(links))  # Remove duplicates
        
    async def crawl(self) -> List[tuple[str, str]]:
        """
        Crawl the documentation website.
        
        Returns:
            List[tuple[str, str]]: List of (url, html_content) tuples
        """
        # Initialize HTTP client
        async with httpx.AsyncClient() as client:
            # Start with the base URL
            urls_to_visit = [self.base_url]
            crawled_pages = []
            
            while urls_to_visit and len(crawled_pages) < self.max_pages:
                # Get next URL to visit
                current_url = urls_to_visit.pop(0)
                
                # Skip if already visited
                if current_url in self.visited_urls:
                    continue
                    
                # Mark as visited
                self.visited_urls.add(current_url)
                
                # Fetch the page
                url, content = await self.fetch_page(current_url, client)
                
                # If successful, process the content
                if content:
                    crawled_pages.append((url, content))
                    
                    # Discover new links
                    new_links = await self.discover_links(content, current_url)
                    
                    # Add new links to queue
                    for link in new_links:
                        if link not in self.visited_urls and link not in urls_to_visit:
                            urls_to_visit.append(link)
                            
                # Add delay to be respectful to the server
                await asyncio.sleep(self.delay)
                
            return crawled_pages