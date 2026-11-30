from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from backend.database.database import Base, engine

from backend.routes.user_routes import router as user_router
from backend.routes.assessment_routes import router as assessment_router
from backend.routes.performance_routes import router as performance_router
from backend.routes.recommendation_routes import router as recommendation_router
from backend.routes.learning_routes import router as learning_router
from backend.routes.question_routes import router as question_router
from backend.routes.tutor_routes import router as tutor_router
from backend.routes.practice_routes import router as practice_router
from backend.routes.quiz_routes import router as quiz_router
from backend.routes.progress_routes import router as progress_router
from backend.routes.ai_question_routes import router as ai_question_router
from backend.routes.study_routes import router as study_router
from backend.routes.study_plan_routes import router as study_plan_router


# Import models so SQLAlchemy knows about all tables
from backend.models.user import User
from backend.models.assessment import Assessment
from backend.models.question import Question
from backend.models.study_plan import StudyPlanTask


# Create database tables
Base.metadata.create_all(bind=engine)


# Create FastAPI application
app = FastAPI(
    title="AI Personalized Learning Platform",
    description="AI-based personalized learning and RAG tutor",
    version="1.0.0"
)


# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)


app.include_router(user_router)
app.include_router(assessment_router)
app.include_router(performance_router)
app.include_router(recommendation_router)
app.include_router(question_router)
app.include_router(learning_router)
app.include_router(tutor_router)
app.include_router(practice_router)
app.include_router(quiz_router)
app.include_router(progress_router)
app.include_router(ai_question_router)
app.include_router(study_router)
app.include_router(study_plan_router)


@app.get("/")
def home():
    return FileResponse("frontend/index.html")




@app.get("/health")
def health():
    return {
        "status": "healthy"
    }