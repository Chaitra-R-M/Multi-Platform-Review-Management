import os,json
from datetime import datetime
from typing import Optional
from pydantic import BaseModel
from sqlalchemy import create_engine,Column,Integer,String,Text,DateTime
from sqlalchemy.orm import declarative_base,sessionmaker
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

# MySQL setup

DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")

# Construct database connection URL
DB_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

engine = create_engine(DB_URL,pool_pre_ping=True)
SessionLocal=sessionmaker(autocommit=False,autoflush=False,bind=engine)
Base=declarative_base()

class AIBusinessDB(Base):
    __tablename__="reviews"
    id=Column(Integer,primary_key=True,autoincrement=True)
    source=Column(String(50))
    external_id=Column(String(255),unique=True)
    author_name=Column(String(100))
    rating=Column(Integer)
    review_text=Column(Text)
    created_at=Column(DateTime,default=datetime.utcnow)
    sentiment=Column(String(20))
    urgency=Column(String(20))
    category=Column(String(50))
    ai_draft_response=Column(Text)
    status=Column(String(20),default="unprocessed")

Base.metadata.create_all(bind=engine)

client=genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

class ReviewAnalysis(BaseModel):
    sentiment:str
    urgency:str
    category:str
    key_issue:str

def classify_review(review_text:str)->ReviewAnalysis:
    chat = client.chats.create(
        model="gemini-3.5-flash",
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=ReviewAnalysis,
        )
    )
    prompt = f"""
    Analyze the following customer review carefully.
    
    Ensure sentiment is restricted to ONE of: 'Positive', 'Neutral', or 'Negative'.
    Ensure urgency is restricted to ONE of: 'Low', 'Medium', or 'High'.

    Review: "{review_text}"
    """

    response=chat.send_message(prompt)
    return ReviewAnalysis.model_validate_json(response.text)

def generate_draft(review_text:str,analysis:ReviewAnalysis,brand_name:str="Tasty Eats")->str:

    if analysis.sentiment.lower()=="positive":
        tone="Express warm gratitude and reference specific points they enjoyed."
    else:
        tone=(
            "Apologize sincerely for the inconvenience without taking legal blame, "
            "reassure them that customer satisfaction is top priority, and invite them "
            "to reach out to tastyeats@gmail.com to resolve this offline."
        )
    
    system_prompt=f"""
    You are the manager for {brand_name}. Draft a polite, concise response under 4 sentences.
    Tone Instruction:{tone}
    Review Text:{review_text}
    Category:{analysis.category}
    Urgency:{analysis.urgency}
    Output only the response text. Do not include labels like 'Response:'.
    """
    chat=client.chats.create(model="gemini-3.5-flash-lite") 
    response=chat.send_message(system_prompt)
    return response.text.strip()

def process_and_save_review(source:str,external_id:str,author_name:str,rating:int,review_text:str):
    db=SessionLocal()
    try:
        analysis=classify_review(review_text)
        draft=generate_draft(review_text,analysis)
        db_review=AIBusinessDB(
            source=source,
            external_id=external_id,
            author_name=author_name,
            rating=rating,
            review_text=review_text,
            sentiment=analysis.sentiment,
            urgency=analysis.urgency,
            category=analysis.category,
            ai_draft_response=draft,
            status="pending_approval"
        )
        db.add(db_review)
        db.commit()
        db.refresh(db_review)
        print(f"Successfully saved review ID #{db_review.id} to MySQL")
        return db_review
    except Exception as e:
        db.rollback()
        print(f"Error processing review:{e}")
    finally:
        db.close()


def process_reviews_from_json(path:str):
    try:
        with open(path,"r",encoding="utf-8") as file:
            data=json.load(file)
        print(f"Found {len(data)} reviews in {path}.Starting processing...\n")
        for i,item in enumerate(data,start=1):
            print(f"--- Processing Review {i}/{len(data)}: ID {item.get('external_id')}")
            process_and_save_review(
                source=item.get("source"),
                external_id=item.get("external_id"),
                author_name=item.get("author_name"),
                rating=item.get("rating"),
                review_text=item.get("review_text")
            )
            print()
    except FileNotFoundError as e:
        print(f"Error: The file {path} was not found")
    except json.JSONDecodeError:
        print("Error: Failed to decode JSON. Check for any syntax errors")

if __name__=="__main__":
    path=os.getenv("FILE_PATH")
    process_reviews_from_json(path)