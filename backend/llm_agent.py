import os
import json
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from fastapi import HTTPException

def generate_quiz_from_text(title: str, summary: str, full_text: str) -> dict:
    
    api_key = "AIzaSyDfrdMj_hj15U8BCbMrGHr8ksPN-3Uwt0k"
    
    if not api_key or api_key == "PASTE_YOUR_ACTUAL_API_KEY_HERE":
        raise HTTPException(status_code=500, detail="You need to paste your Gemini API key in llm_agent.py")

    llm = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash", 
        google_api_key=api_key, 
        temperature=0.2 
    )

    prompt_template = """
    You are an expert educational AI. Based on the provided Wikipedia article text, generate a quiz and extract key information.
    
    Article Title: {title}
    Article Summary: {summary}
    
    Article Content:
    {full_text}
    
    Instructions:
    1. Extract key entities (people, organizations, locations).
    2. Identify the main sections of the article based on the text provided.
    3. Generate exactly 5 quiz questions based on the content. Each question must have 4 options, the correct answer, difficulty (easy, medium, hard), and a short explanation.
    4. Suggest 3 related Wikipedia topics.
    
    OUTPUT FORMAT:
    You MUST output ONLY a valid JSON object matching the exact structure below. Do not include markdown blocks like ```json.
    
    {{
        "key_entities": {{
            "people": ["name1", "name2"],
            "organizations": ["org1", "org2"],
            "locations": ["loc1", "loc2"]
        }},
        "sections": ["section1", "section2"],
        "quiz": [
            {{
                "question": "Question text here?",
                "options": ["Option A", "Option B", "Option C", "Option D"],
                "answer": "Correct Option Text",
                "difficulty": "easy",
                "explanation": "Short explanation here."
            }}
        ],
        "related_topics": ["Topic 1", "Topic 2", "Topic 3"]
    }}
    """

    prompt = PromptTemplate(
        template=prompt_template, 
        input_variables=["title", "summary", "full_text"]
    )
    

    chain = prompt | llm | StrOutputParser()

    try:
        raw_output = chain.invoke({
            "title": title, 
            "summary": summary, 
            "full_text": full_text[:15000] 
        })
        
        # Clean up formatting and parse JSON
        raw_output = raw_output.strip()
        if raw_output.startswith("```json"):
            raw_output = raw_output[7:]
        if raw_output.endswith("```"):
            raw_output = raw_output[:-3]
            
        return json.loads(raw_output.strip())
        
    except json.JSONDecodeError:
        raise HTTPException(status_code=500, detail=f"LLM failed to return valid JSON. Raw output: {raw_output}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"LLM Generation failed: {str(e)}")