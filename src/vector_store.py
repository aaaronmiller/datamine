import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Any, Optional
from pathlib import Path
from src.config import settings


class VectorStore:
    """Manages vector embeddings for semantic search."""

    def __init__(self):
        """Initialize ChromaDB and embedding model."""
        # Initialize ChromaDB
        self.client = chromadb.PersistentClient(
            path=settings.vector_db_path,
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )

        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name="conversations",
            metadata={"hnsw:space": "cosine"}
        )

        # Initialize embedding model
        self.model = SentenceTransformer(settings.embedding_model)

    def add_message(
        self,
        message_id: int,
        content: str,
        metadata: Dict[str, Any]
    ) -> None:
        """
        Add a message to the vector store.

        Args:
            message_id: Database ID of the message
            content: Text content to embed
            metadata: Additional metadata for filtering
        """
        # Generate embedding
        embedding = self.model.encode(content).tolist()

        # Add to collection
        self.collection.add(
            ids=[str(message_id)],
            embeddings=[embedding],
            documents=[content],
            metadatas=[metadata]
        )

    def add_messages_batch(
        self,
        message_ids: List[int],
        contents: List[str],
        metadatas: List[Dict[str, Any]]
    ) -> None:
        """
        Add multiple messages in batch for efficiency.

        Args:
            message_ids: List of message database IDs
            contents: List of text contents to embed
            metadatas: List of metadata dictionaries
        """
        if not message_ids:
            return

        # Generate embeddings in batch
        embeddings = self.model.encode(contents, show_progress_bar=True).tolist()

        # Add to collection
        self.collection.add(
            ids=[str(mid) for mid in message_ids],
            embeddings=embeddings,
            documents=contents,
            metadatas=metadatas
        )

    def search(
        self,
        query: str,
        n_results: int = 10,
        where: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for similar messages using semantic search.

        Args:
            query: Search query text
            n_results: Number of results to return
            where: Optional metadata filters

        Returns:
            List of search results with message IDs and distances
        """
        # Generate query embedding
        query_embedding = self.model.encode(query).tolist()

        # Search
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=where
        )

        # Format results
        formatted_results = []
        if results['ids'] and results['ids'][0]:
            for i, message_id in enumerate(results['ids'][0]):
                formatted_results.append({
                    'message_id': int(message_id),
                    'content': results['documents'][0][i] if results['documents'] else '',
                    'distance': results['distances'][0][i] if results['distances'] else 0,
                    'metadata': results['metadatas'][0][i] if results['metadatas'] else {}
                })

        return formatted_results

    def delete_message(self, message_id: int) -> None:
        """Delete a message from the vector store."""
        try:
            self.collection.delete(ids=[str(message_id)])
        except Exception:
            pass  # Message might not exist

    def delete_messages_batch(self, message_ids: List[int]) -> None:
        """Delete multiple messages in batch."""
        if not message_ids:
            return

        try:
            self.collection.delete(ids=[str(mid) for mid in message_ids])
        except Exception:
            pass

    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about the vector store."""
        return {
            'total_messages': self.collection.count(),
            'embedding_model': settings.embedding_model
        }

    def reset(self) -> None:
        """Reset the entire vector store (use with caution)."""
        self.client.delete_collection("conversations")
        self.collection = self.client.get_or_create_collection(
            name="conversations",
            metadata={"hnsw:space": "cosine"}
        )
