from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, model_validator
from typing import Optional, Literal

app = FastAPI(title="Book Tracker API", version="1.0.0")

@app.get("/")
def read_root():
    return {"message": "Welcome to Book Tracker API"}

@app.get("/health")
def health():
    return {"status": "ok"}

# Pydantic models for validation
class BookCreate(BaseModel):
    title: str
    author: str
    status: Literal["reading", "read", "want_to_read"] = "want_to_read"
    rating: Optional[int] = Field(default=None, ge=1, le=5)

    @model_validator(mode="after")
    def validate_rating_status(self) -> "BookCreate":
        if self.rating is not None and self.status != "read":
            raise ValueError("Rating can only be set if status is 'read'")
        return self

class BookUpdate(BaseModel):
    status: Optional[Literal["reading", "read", "want_to_read"]] = None
    rating: Optional[int] = Field(default=None, ge=1, le=5)

# In-memory storage
books_db = []
next_id = 1

@app.get("/books")
def get_books(status: Optional[str] = None):
    if status:
        # Filter by status query parameter
        # Example: GET /books?status=reading
        return [b for b in books_db if b["status"] == status]
    return books_db

@app.get("/books/stats")
def get_stats():
    total = len(books_db)
    
    # Initialize counts for each status type
    counts = {
        "reading": 0,
        "read": 0,
        "want_to_read": 0
    }
    
    ratings_sum = 0
    read_books_with_rating = 0
    
    for book in books_db:
        status = book["status"]
        if status in counts:
            counts[status] += 1
        
        # Calculate sum of ratings for read books
        if status == "read" and book.get("rating") is not None:
            ratings_sum += book["rating"]
            read_books_with_rating += 1
            
    # Avoid division by zero if there are no rated books
    average_rating = (ratings_sum / read_books_with_rating) if read_books_with_rating > 0 else 0.0
    
    return {
        "total_books": total,
        "status_counts": counts,
        "average_rating": round(average_rating, 2)
    }

@app.get("/books/{book_id}")
def get_book(book_id: int):
    # Find the book with matching id
    book = next((b for b in books_db if b["id"] == book_id), None)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book

@app.post("/books", status_code=201)
def create_book(book: BookCreate):
    global next_id
    # Create a dict from the Pydantic model + add id
    book_dict = book.model_dump()
    book_dict["id"] = next_id
    
    # Append to books_db
    books_db.append(book_dict)
    
    # Increment next_id
    next_id += 1
    
    # Return the created book
    return book_dict

@app.put("/books/{book_id}")
def update_book(book_id: int, updates: BookUpdate):
    # Find the book
    book = next((b for b in books_db if b["id"] == book_id), None)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
        
    # Evaluate final state to satisfy business logic validation
    final_status = updates.status if updates.status is not None else book["status"]
    final_rating = updates.rating if updates.rating is not None else book["rating"]
    
    # Cross-field validation for partial updates
    if final_rating is not None and final_status != "read":
        raise HTTPException(
            status_code=400,
            detail="Rating can only be set if status is 'read'"
        )

    # Update only the fields that are provided (not None)
    if updates.status is not None:
        book["status"] = updates.status
    if updates.rating is not None:
        book["rating"] = updates.rating
        
    return book

@app.delete("/books/{book_id}")
def delete_book(book_id: int):
    # Find the book by id and remove it
    for index, book in enumerate(books_db):
        if book["id"] == book_id:
            deleted_book = books_db.pop(index)
            return {"message": f"Book '{deleted_book['title']}' deleted successfully"}
            
    # Return 404 if not found
    raise HTTPException(status_code=404, detail="Book not found")