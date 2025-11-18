from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from src.database import get_db_session, init_db
from src.services import DataMineService
from src.config import settings


# Pydantic models for API
class MessageResponse(BaseModel):
    id: int
    role: str
    content_preview: str
    timestamp: datetime
    sequence_number: int
    token_count: Optional[int]

    class Config:
        from_attributes = True


class TagResponse(BaseModel):
    id: int
    name: str
    category: str

    class Config:
        from_attributes = True


class ConversationResponse(BaseModel):
    id: int
    source: str
    title: str
    created_at: datetime
    updated_at: datetime
    project: Optional[str]
    message_count: int
    tags: List[TagResponse]

    class Config:
        from_attributes = True


class ConversationDetailResponse(BaseModel):
    id: int
    source: str
    source_id: str
    title: str
    created_at: datetime
    updated_at: datetime
    project: Optional[str]
    messages: List[MessageResponse]
    tags: List[TagResponse]

    class Config:
        from_attributes = True


class SyncRequest(BaseModel):
    source: str
    source_path: str


class SearchRequest(BaseModel):
    query: Optional[str] = None
    source: Optional[str] = None
    project: Optional[str] = None
    tags: Optional[List[str]] = None
    limit: int = 20
    offset: int = 0


class SemanticSearchRequest(BaseModel):
    query: str
    limit: int = 10
    source: Optional[str] = None


class SemanticSearchResult(BaseModel):
    message: MessageResponse
    conversation_title: str
    conversation_id: int
    relevance: float


# Create FastAPI app
app = FastAPI(
    title="Datamine API",
    description="API for mining and searching AI conversation data",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup_event():
    """Initialize database on startup."""
    init_db()


@app.get("/")
def root():
    """Root endpoint."""
    return {
        "message": "Datamine API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/api/stats")
def get_stats(db: Session = Depends(get_db_session)):
    """Get overall statistics."""
    service = DataMineService(db)
    return service.get_statistics()


@app.post("/api/sync")
def sync_source(request: SyncRequest, db: Session = Depends(get_db_session)):
    """Sync conversations from a data source."""
    service = DataMineService(db)
    try:
        result = service.sync_source(request.source, request.source_path)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/conversations/search", response_model=List[ConversationResponse])
def search_conversations(request: SearchRequest, db: Session = Depends(get_db_session)):
    """Search conversations with filters."""
    service = DataMineService(db)
    conversations = service.search_conversations(
        query=request.query,
        source=request.source,
        project=request.project,
        tags=request.tags,
        limit=request.limit,
        offset=request.offset
    )

    return [
        ConversationResponse(
            id=conv.id,
            source=conv.source,
            title=conv.title,
            created_at=conv.created_at,
            updated_at=conv.updated_at,
            project=conv.project,
            message_count=len(conv.messages),
            tags=[TagResponse(id=tag.id, name=tag.name, category=tag.category) for tag in conv.tags]
        )
        for conv in conversations
    ]


@app.get("/api/conversations/{conversation_id}", response_model=ConversationDetailResponse)
def get_conversation(conversation_id: int, db: Session = Depends(get_db_session)):
    """Get a specific conversation with all messages."""
    service = DataMineService(db)
    conversation = service.get_conversation(conversation_id)

    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    return ConversationDetailResponse(
        id=conversation.id,
        source=conversation.source,
        source_id=conversation.source_id,
        title=conversation.title,
        created_at=conversation.created_at,
        updated_at=conversation.updated_at,
        project=conversation.project,
        messages=[
            MessageResponse(
                id=msg.id,
                role=msg.role,
                content_preview=msg.content_preview,
                timestamp=msg.timestamp,
                sequence_number=msg.sequence_number,
                token_count=msg.token_count
            )
            for msg in sorted(conversation.messages, key=lambda m: m.sequence_number)
        ],
        tags=[TagResponse(id=tag.id, name=tag.name, category=tag.category) for tag in conversation.tags]
    )


@app.get("/api/messages/{message_id}/full")
def get_full_message(message_id: int, db: Session = Depends(get_db_session)):
    """Get the full content of a message (not truncated)."""
    from src.models import Message
    message = db.query(Message).get(message_id)

    if not message:
        raise HTTPException(status_code=404, detail="Message not found")

    return {
        "id": message.id,
        "role": message.role,
        "content": message.content,
        "timestamp": message.timestamp
    }


@app.post("/api/search/semantic", response_model=List[SemanticSearchResult])
def semantic_search(request: SemanticSearchRequest, db: Session = Depends(get_db_session)):
    """Perform semantic search on message content."""
    service = DataMineService(db)
    results = service.semantic_search(
        query=request.query,
        limit=request.limit,
        source=request.source
    )

    return [
        SemanticSearchResult(
            message=MessageResponse(
                id=result['message'].id,
                role=result['message'].role,
                content_preview=result['message'].content_preview,
                timestamp=result['message'].timestamp,
                sequence_number=result['message'].sequence_number,
                token_count=result['message'].token_count
            ),
            conversation_title=result['conversation'].title,
            conversation_id=result['conversation'].id,
            relevance=result['relevance']
        )
        for result in results
    ]


@app.get("/api/projects")
def get_projects(db: Session = Depends(get_db_session)):
    """Get list of all projects."""
    from src.models import Conversation
    from sqlalchemy import func

    projects = db.query(
        Conversation.project,
        func.count(Conversation.id).label('count')
    ).filter(
        Conversation.project.isnot(None)
    ).group_by(
        Conversation.project
    ).order_by(
        func.count(Conversation.id).desc()
    ).all()

    return [
        {"name": project, "conversation_count": count}
        for project, count in projects
    ]


@app.get("/api/tags")
def get_tags(db: Session = Depends(get_db_session)):
    """Get list of all tags."""
    from src.models import Tag
    tags = db.query(Tag).all()

    return [
        {"id": tag.id, "name": tag.name, "category": tag.category}
        for tag in tags
    ]


@app.get("/api/sources")
def get_sources(db: Session = Depends(get_db_session)):
    """Get list of sources with counts."""
    from src.models import Conversation
    from sqlalchemy import func

    sources = db.query(
        Conversation.source,
        func.count(Conversation.id).label('count')
    ).group_by(
        Conversation.source
    ).all()

    return [
        {"name": source, "conversation_count": count}
        for source, count in sources
    ]


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "src.api:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.api_reload
    )
