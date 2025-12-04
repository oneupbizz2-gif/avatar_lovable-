import asyncio
import httpx
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse

async def extract_links_from_sitemap_or_crawl(site_url: str):
    out = set()
    sitemap_url = site_url.rstrip('/') + '/sitemap.xml'
    async with httpx.AsyncClient(timeout=10) as c:
        try:
            r = await c.get(sitemap_url)
            if r.status_code == 200:
                soup = BeautifulSoup(r.text, 'xml')
                for loc in soup.find_all('loc'):
                    out.add(loc.text)
                if out:
                    return list(out)
        except Exception:
            pass
        
        # fallback: fetch homepage and collect internal links
        try:
            r = await c.get(site_url)
            soup = BeautifulSoup(r.text, 'html.parser')
            for a in soup.find_all('a', href=True):
                href = a['href']
                href = urljoin(site_url, href)
                if urlparse(href).netloc == urlparse(site_url).netloc:
                    out.add(href)
        except Exception:
            pass
    
    return list(out)