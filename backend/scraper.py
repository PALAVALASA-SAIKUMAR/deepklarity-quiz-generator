import httpx
from bs4 import BeautifulSoup
from fastapi import HTTPException

async def scrape_wikipedia(url: str) -> dict:
    """
    Scrapes a Wikipedia URL and extracts the title, summary, and main content.
    """
    if "wikipedia.org/wiki/" not in url:
        raise HTTPException(status_code=400, detail="Invalid Wikipedia URL.")

    # Wikipedia requires a valid User-Agent header to allow scraping
    headers = {
        "User-Agent": "DeepKlarityAssessmentBot/1.0 (Contact: saikumar@example.com)"
    }

    async with httpx.AsyncClient(headers=headers) as client:
        try:
            response = await client.get(url, follow_redirects=True)
            response.raise_for_status()
        except httpx.HTTPStatusError as e:
            raise HTTPException(status_code=e.response.status_code, detail=str(e))
        except httpx.RequestError as e:
            raise HTTPException(status_code=500, detail=f"Error fetching URL: {str(e)}")

    soup = BeautifulSoup(response.text, 'html.parser')

    # 1. Extract Title
    title_element = soup.find(id="firstHeading")
    title = title_element.text.strip() if title_element else "Unknown Title"

    # 2. Extract Content & Summary
    content_div = soup.find(id="mw-content-text")
    if not content_div:
         raise HTTPException(status_code=404, detail="Could not find main content section.")
        
    parser_output = content_div.find(class_="mw-parser-output")
    
    # Get all top-level paragraphs
    paragraphs = parser_output.find_all('p', recursive=False)
    
    summary_text = ""
    full_text_chunks = []
    
    for p in paragraphs:
        text = p.text.strip()
        if not text:
            continue
            
        full_text_chunks.append(text)
        
        # Build a short summary (first ~500 chars)
        if len(summary_text) < 500:
            summary_text += text + " "

    full_text = " ".join(full_text_chunks)

    return {
        "title": title,
        "summary": summary_text.strip(),
        "full_text": full_text
    }