from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session
from backend.scraper import scrape_wikipedia
from backend.llm_agent import generate_quiz_from_text
from backend.database import get_db, QuizHistory

app = FastAPI(title="DeepKlarity Quiz Generator API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production this should be specific domains
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class URLInput(BaseModel):
    url: str

@app.post("/api/generate-quiz")
async def generate_quiz_endpoint(input_data: URLInput, db: Session = Depends(get_db)):
    try:
        # Check if URL already exists in history to prevent duplicate scraping
        existing_quiz = db.query(QuizHistory).filter(QuizHistory.url == input_data.url).first()
        if existing_quiz:
            return existing_quiz.full_json

        # Step 1: Scrape
        scraped_data = await scrape_wikipedia(input_data.url)
        
        # Step 2: Generate Quiz
        llm_data = generate_quiz_from_text(
            title=scraped_data["title"],
            summary=scraped_data["summary"],
            full_text=scraped_data["full_text"]
        )
        
        # Step 3: Construct Payload
        final_output = {
            "url": input_data.url,
            "title": scraped_data["title"],
            "summary": scraped_data["summary"],
            "key_entities": llm_data.get("key_entities", {}),
            "sections": llm_data.get("sections", []),
            "quiz": llm_data.get("quiz", []),
            "related_topics": llm_data.get("related_topics", [])
        }

        # Step 4: Save to PostgreSQL
        new_history = QuizHistory(
            url=input_data.url,
            title=scraped_data["title"],
            summary=scraped_data["summary"],
            full_json=final_output
        )
        db.add(new_history)
        db.commit()
        
        return final_output
        
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/history")
async def get_history(db: Session = Depends(get_db)):
    """Fetches all past quizzes for Tab 2"""
    history = db.query(QuizHistory).all()
    return [item.full_json for item in history]

@app.get("/api/health")
async def health_check():
    return {"status": "healthy"}