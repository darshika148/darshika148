from fastapi import FastAPI, APIRouter, UploadFile, File, HTTPException, Form
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
import uuid
from datetime import datetime
import json

# Import NLP and analysis modules
from services.text_processor import TextProcessor
from services.topic_analyzer import TopicAnalyzer
from services.sentiment_analyzer import SentimentAnalyzer
from services.insight_generator import InsightGenerator
from services.visualizer import Visualizer
from services.file_handler import FileHandler

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI(title="NarrativeNexus: Dynamic Text Analysis Platform", version="1.0.0")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Initialize service components
text_processor = TextProcessor()
topic_analyzer = TopicAnalyzer()
sentiment_analyzer = SentimentAnalyzer()
insight_generator = InsightGenerator()
visualizer = Visualizer()
file_handler = FileHandler()

# Define Models
class AnalysisRequest(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    text_content: str
    analysis_type: str = "comprehensive"  # basic, comprehensive, custom
    user_id: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class AnalysisResult(BaseModel):
    id: str
    request_id: str
    topics: List[Dict[str, Any]]
    sentiment_analysis: Dict[str, Any]
    summary: Dict[str, Any]
    insights: List[Dict[str, Any]]
    visualizations: Dict[str, Any]
    recommendations: List[str]
    processing_time: float
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class DocumentAnalysis(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    filename: str
    file_type: str
    analysis_result: AnalysisResult
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class StatusCheck(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class StatusCheckCreate(BaseModel):
    client_name: str

# Health check endpoints
@api_router.get("/")
async def root():
    return {"message": "NarrativeNexus API is running", "status": "healthy"}

@api_router.post("/status", response_model=StatusCheck)
async def create_status_check(input: StatusCheckCreate):
    status_dict = input.dict()
    status_obj = StatusCheck(**status_dict)
    _ = await db.status_checks.insert_one(status_obj.dict())
    return status_obj

@api_router.get("/status", response_model=List[StatusCheck])
async def get_status_checks():
    status_checks = await db.status_checks.find().to_list(1000)
    return [StatusCheck(**status_check) for status_check in status_checks]

# Main text analysis endpoints
@api_router.post("/analyze/text")
async def analyze_text(request: AnalysisRequest):
    """Analyze text content for topics, sentiment, and insights"""
    try:
        start_time = datetime.utcnow()
        
        # Step 1: Text Preprocessing
        processed_text = await text_processor.process_text(request.text_content)
        
        # Step 2: Topic Modeling
        topics = await topic_analyzer.extract_topics(processed_text)
        
        # Step 3: Sentiment Analysis
        sentiment = await sentiment_analyzer.analyze_sentiment(request.text_content, topics)
        
        # Step 4: Generate Summary
        summary = await insight_generator.generate_summary(request.text_content, topics)
        
        # Step 5: Generate Insights and Recommendations
        insights = await insight_generator.generate_insights(topics, sentiment, request.text_content)
        recommendations = await insight_generator.generate_recommendations(insights, topics, sentiment)
        
        # Step 6: Prepare Visualizations Data
        visualizations = await visualizer.prepare_visualization_data(topics, sentiment, processed_text)
        
        # Calculate processing time
        processing_time = (datetime.utcnow() - start_time).total_seconds()
        
        # Create result
        result = AnalysisResult(
            id=str(uuid.uuid4()),
            request_id=request.id,
            topics=topics,
            sentiment_analysis=sentiment,
            summary=summary,
            insights=insights,
            visualizations=visualizations,
            recommendations=recommendations,
            processing_time=processing_time
        )
        
        # Store in database
        await db.analysis_results.insert_one(result.dict())
        
        return result
        
    except Exception as e:
        logging.error(f"Error in text analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

@api_router.post("/analyze/file")
async def analyze_file(file: UploadFile = File(...), analysis_type: str = Form("comprehensive")):
    """Analyze uploaded file content"""
    try:
        # Validate file type
        if not file_handler.is_supported_file(file.filename):
            raise HTTPException(status_code=400, detail="Unsupported file type")
        
        # Extract text from file
        text_content = await file_handler.extract_text_from_file(file)
        
        if not text_content or len(text_content.strip()) < 10:
            raise HTTPException(status_code=400, detail="File contains insufficient text content")
        
        # Create analysis request
        request = AnalysisRequest(
            text_content=text_content,
            analysis_type=analysis_type
        )
        
        # Perform analysis (reuse the text analysis logic)
        analysis_result = await analyze_text(request)
        
        # Create document analysis record
        doc_analysis = DocumentAnalysis(
            filename=file.filename,
            file_type=file.content_type,
            analysis_result=analysis_result
        )
        
        # Store in database
        await db.document_analyses.insert_one(doc_analysis.dict())
        
        return doc_analysis
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error in file analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=f"File analysis failed: {str(e)}")

@api_router.get("/analysis/{analysis_id}")
async def get_analysis(analysis_id: str):
    """Retrieve a specific analysis result"""
    try:
        result = await db.analysis_results.find_one({"id": analysis_id})
        if not result:
            raise HTTPException(status_code=404, detail="Analysis not found")
        return result
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error retrieving analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve analysis: {str(e)}")

@api_router.get("/analysis")
async def list_analyses(limit: int = 50, offset: int = 0):
    """List all analysis results with pagination"""
    try:
        analyses = await db.analysis_results.find().skip(offset).limit(limit).to_list(limit)
        return analyses
    except Exception as e:
        logging.error(f"Error listing analyses: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to list analyses: {str(e)}")

@api_router.delete("/analysis/{analysis_id}")
async def delete_analysis(analysis_id: str):
    """Delete a specific analysis result"""
    try:
        result = await db.analysis_results.delete_one({"id": analysis_id})
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Analysis not found")
        return {"message": "Analysis deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error deleting analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to delete analysis: {str(e)}")

@api_router.get("/visualizations/{analysis_id}")
async def get_visualizations(analysis_id: str):
    """Get visualization data for a specific analysis"""
    try:
        result = await db.analysis_results.find_one({"id": analysis_id})
        if not result:
            raise HTTPException(status_code=404, detail="Analysis not found")
        
        visualizations = result.get("visualizations", {})
        return visualizations
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error retrieving visualizations: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve visualizations: {str(e)}")

@api_router.get("/export/{analysis_id}")
async def export_analysis(analysis_id: str, format: str = "json"):
    """Export analysis results in different formats"""
    try:
        result = await db.analysis_results.find_one({"id": analysis_id})
        if not result:
            raise HTTPException(status_code=404, detail="Analysis not found")
        
        if format.lower() == "json":
            return JSONResponse(content=result)
        else:
            # For now, only JSON export is supported
            # Future: Add PDF, CSV, etc.
            raise HTTPException(status_code=400, detail="Only JSON export is currently supported")
            
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error exporting analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to export analysis: {str(e)}")

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()