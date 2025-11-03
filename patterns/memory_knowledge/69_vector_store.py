"""
Pattern 69: Vector Store Pattern

Agents store and retrieve information using vector embeddings and similarity search.
Enables semantic search: finding similar content based on meaning, not just keywords.
"""

from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
import numpy as np
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document


@dataclass
class VectorDocument:
    """Document with vector embedding."""
    doc_id: str
    content: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    embedding: Optional[List[float]] = None
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class SearchResult:
    """Result from vector similarity search."""
    document: VectorDocument
    similarity_score: float
    rank: int


class VectorStore:
    """Vector storage with similarity search."""
    
    def __init__(self, embedding_model: str = "text-embedding-ada-002"):
        self.embeddings = OpenAIEmbeddings(model=embedding_model)
        self.documents: Dict[str, VectorDocument] = {}
        self.vector_store: Optional[FAISS] = None
        self.doc_id_to_index: Dict[str, int] = {}
    
    def add_document(self, doc: VectorDocument):
        """Add document to vector store."""
        self.documents[doc.doc_id] = doc
        
        # Create LangChain document
        lc_doc = Document(
            page_content=doc.content,
            metadata={**doc.metadata, "doc_id": doc.doc_id}
        )
        
        # Add to vector store
        if self.vector_store is None:
            self.vector_store = FAISS.from_documents([lc_doc], self.embeddings)
            self.doc_id_to_index[doc.doc_id] = 0
        else:
            # Add to existing store
            new_store = FAISS.from_documents([lc_doc], self.embeddings)
            self.vector_store.merge_from(new_store)
            self.doc_id_to_index[doc.doc_id] = len(self.doc_id_to_index)
    
    def add_documents_batch(self, docs: List[VectorDocument]):
        """Add multiple documents efficiently."""
        for doc in docs:
            self.documents[doc.doc_id] = doc
        
        # Create LangChain documents
        lc_docs = [
            Document(
                page_content=doc.content,
                metadata={**doc.metadata, "doc_id": doc.doc_id}
            )
            for doc in docs
        ]
        
        # Create or merge vector store
        if self.vector_store is None:
            self.vector_store = FAISS.from_documents(lc_docs, self.embeddings)
            for i, doc in enumerate(docs):
                self.doc_id_to_index[doc.doc_id] = i
        else:
            new_store = FAISS.from_documents(lc_docs, self.embeddings)
            self.vector_store.merge_from(new_store)
            start_idx = len(self.doc_id_to_index)
            for i, doc in enumerate(docs):
                self.doc_id_to_index[doc.doc_id] = start_idx + i
    
    def similarity_search(self, query: str, k: int = 5) -> List[SearchResult]:
        """Search for similar documents."""
        if self.vector_store is None:
            return []
        
        # Perform similarity search
        results = self.vector_store.similarity_search_with_score(query, k=k)
        
        search_results = []
        for rank, (doc, score) in enumerate(results):
            doc_id = doc.metadata.get("doc_id", "")
            if doc_id in self.documents:
                search_results.append(SearchResult(
                    document=self.documents[doc_id],
                    similarity_score=1.0 / (1.0 + score),  # Convert distance to similarity
                    rank=rank + 1
                ))
        
        return search_results
    
    def get_document(self, doc_id: str) -> Optional[VectorDocument]:
        """Get document by ID."""
        return self.documents.get(doc_id)


class VectorStoreAgent:
    """Agent with vector store for semantic search."""
    
    def __init__(self, name: str, model_name: str = "gpt-4"):
        self.name = name
        self.llm = ChatOpenAI(model=model_name, temperature=0.7)
        self.vector_store = VectorStore()
        self.search_history: List[Tuple[str, List[SearchResult]]] = []
    
    def store_information(self, doc_id: str, content: str, metadata: Optional[Dict[str, Any]] = None):
        """Store information in vector store."""
        doc = VectorDocument(
            doc_id=doc_id,
            content=content,
            metadata=metadata or {}
        )
        self.vector_store.add_document(doc)
        print(f"   📦 {self.name} stored: {doc_id} ({len(content)} chars)")
    
    def store_batch(self, documents: List[Tuple[str, str, Optional[Dict[str, Any]]]]):
        """Store multiple documents at once."""
        docs = [
            VectorDocument(doc_id=doc_id, content=content, metadata=metadata or {})
            for doc_id, content, metadata in documents
        ]
        self.vector_store.add_documents_batch(docs)
        print(f"   📦 {self.name} stored {len(docs)} documents in batch")
    
    def search(self, query: str, k: int = 3) -> List[SearchResult]:
        """Search for similar content."""
        results = self.vector_store.similarity_search(query, k=k)
        self.search_history.append((query, results))
        
        print(f"   🔍 {self.name} searched: '{query}' -> {len(results)} results")
        return results
    
    def answer_with_context(self, question: str, k: int = 3) -> str:
        """Answer question using retrieved context."""
        # Search for relevant documents
        results = self.search(question, k=k)
        
        if not results:
            return f"I don't have information to answer: {question}"
        
        # Build context from search results
        context = "\n\n".join([
            f"[{r.rank}] (similarity: {r.similarity_score:.2f})\n{r.document.content}"
            for r in results
        ])
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"You are {self.name}. Answer questions based on the provided context."),
            ("human", f"Context from my knowledge base:\n{context}\n\n"
                     f"Question: {question}\n\n"
                     f"Answer based on the context above. If the context doesn't contain "
                     f"relevant information, say so. Keep answer concise (2-3 sentences).")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({})
        
        return str(response.content)[:400]


class VectorStorePattern:
    """
    Vector Store Pattern - Semantic search with embeddings.
    
    Agents store information as vector embeddings and retrieve similar
    content based on semantic meaning rather than keyword matching.
    """
    
    def __init__(self):
        self.agents: Dict[str, VectorStoreAgent] = {}
    
    def register_agent(self, agent: VectorStoreAgent):
        """Register agent with vector store."""
        self.agents[agent.name] = agent
    
    def run(self, scenario: str) -> Dict[str, Any]:
        """Execute vector store pattern."""
        total_docs = sum(len(agent.vector_store.documents) for agent in self.agents.values())
        total_searches = sum(len(agent.search_history) for agent in self.agents.values())
        
        return {
            "pattern": "VectorStore",
            "scenario": scenario,
            "total_agents": len(self.agents),
            "total_documents": total_docs,
            "total_searches": total_searches
        }


# Example usage
if __name__ == "__main__":
    print("=== Vector Store Pattern Demo ===\n")
    
    # Create pattern
    pattern = VectorStorePattern()
    
    # Create agent with vector store
    print("1. Creating agent with vector store...")
    agent = VectorStoreAgent("Librarian")
    pattern.register_agent(agent)
    
    # Store documents
    print("\n2. Storing documents in vector store...")
    
    documents = [
        ("doc1", "Machine learning is a subset of artificial intelligence that enables "
                "computers to learn from data without explicit programming.",
         {"category": "AI", "difficulty": "beginner"}),
        
        ("doc2", "Neural networks are computing systems inspired by biological neural networks. "
                "They consist of layers of interconnected nodes that process information.",
         {"category": "AI", "difficulty": "intermediate"}),
        
        ("doc3", "Natural language processing (NLP) is a field of AI that focuses on enabling "
                "computers to understand, interpret, and generate human language.",
         {"category": "AI", "difficulty": "intermediate"}),
        
        ("doc4", "Deep learning uses neural networks with multiple layers to learn hierarchical "
                "representations of data, achieving state-of-the-art results in many domains.",
         {"category": "AI", "difficulty": "advanced"}),
        
        ("doc5", "Reinforcement learning is a type of machine learning where agents learn to make "
                "decisions by interacting with an environment and receiving rewards or penalties.",
         {"category": "AI", "difficulty": "advanced"}),
        
        ("doc6", "Computer vision enables machines to interpret and understand visual information "
                "from the world, including image recognition and object detection.",
         {"category": "AI", "difficulty": "intermediate"}),
    ]
    
    agent.store_batch(documents)
    
    # Semantic similarity search
    print("\n3. Performing semantic similarity searches...")
    
    queries = [
        "How do computers learn?",
        "What are artificial brains?",
        "Understanding human language with AI",
        "Learning through trial and error"
    ]
    
    for query in queries:
        print(f"\n   Query: '{query}'")
        results = agent.search(query, k=2)
        for result in results:
            print(f"   [{result.rank}] Similarity: {result.similarity_score:.3f}")
            print(f"       {result.document.content[:80]}...")
            print(f"       Category: {result.document.metadata.get('category')}, "
                  f"Difficulty: {result.document.metadata.get('difficulty')}")
    
    # Question answering with context
    print("\n4. Answering questions using retrieved context...")
    
    questions = [
        "What is machine learning?",
        "How do neural networks work?",
        "What's the difference between deep learning and machine learning?",
        "What can computer vision do?"
    ]
    
    for question in questions:
        print(f"\n   Q: {question}")
        answer = agent.answer_with_context(question, k=3)
        print(f"   A: {answer}")
    
    # Statistics
    print("\n5. Vector Store Statistics:")
    summary = pattern.run("AI Knowledge Base")
    print(f"   Total Documents: {summary['total_documents']}")
    print(f"   Total Searches: {summary['total_searches']}")
    
    # Search history analysis
    print("\n6. Search History:")
    for i, (query, results) in enumerate(agent.search_history[:3], 1):
        print(f"   {i}. '{query}' -> {len(results)} results")
        if results:
            best = results[0]
            print(f"      Best match: {best.document.doc_id} (similarity: {best.similarity_score:.3f})")
    
    print("\n✓ Vector store pattern enabled semantic search!")
