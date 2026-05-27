from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import Optional

from database import get_db, engine
from models import Book, Base
from schemas import BookCreate, BookUpdate, BookResponse

# Create tables in the database (if they don't exist yet)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Book Tracker API", version="2.0.0")

@app.get("/books", response_model=list[BookResponse])
def get_books(status: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(Book)
    if status:
        query = query.filter(Book.status == status)
    return query.all()

@app.get("/books/stats")
def get_stats(db: Session = Depends(get_db)):
    books = db.query(Book).all()
    total = len(books)
    
    # Initialize counts for each status type
    counts = {
        "reading": 0,
        "read": 0,
        "want_to_read": 0
    }
    
    ratings_sum = 0
    read_books_with_rating = 0
    
    for book in books:
        status = book.status
        if status in counts:
            counts[status] += 1
        
        # Calculate sum of ratings for read books
        if status == "read" and book.rating is not None:
            ratings_sum += book.rating
            read_books_with_rating += 1
            
    # Avoid division by zero if there are no rated books
    average_rating = (ratings_sum / read_books_with_rating) if read_books_with_rating > 0 else 0.0
    
    return {
        "total_books": total,
        "status_counts": counts,
        "average_rating": round(average_rating, 2)
    }

@app.get("/books/{book_id}", response_model=BookResponse)
def get_book(book_id: int, db: Session = Depends(get_db)):
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book

@app.post("/books", response_model=BookResponse, status_code=201)
def create_book(data: BookCreate, db: Session = Depends(get_db)):
    book = Book(**data.model_dump())
    db.add(book)
    db.commit()
    db.refresh(book)
    return book

@app.put("/books/{book_id}", response_model=BookResponse)
def update_book(book_id: int, updates: BookUpdate, db: Session = Depends(get_db)):
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
        
    # Evaluate final state to satisfy business logic validation
    final_status = updates.status if updates.status is not None else book.status
    final_rating = updates.rating if updates.rating is not None else book.rating
    
    # Cross-field validation for partial updates
    if final_rating is not None and final_status != "read":
        raise HTTPException(
            status_code=400,
            detail="Rating can only be set if status is 'read'"
        )

    # Update only the fields that are provided (not None)
    if updates.status is not None:
        book.status = updates.status
    if updates.rating is not None:
        book.rating = updates.rating
        
    db.commit()
    db.refresh(book)
    return book

@app.delete("/books/{book_id}")
def delete_book(book_id: int, db: Session = Depends(get_db)):
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
        
    db.delete(book)
    db.commit()
    return {"message": f"Book '{book.title}' deleted successfully"}