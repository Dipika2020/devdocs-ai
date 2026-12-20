from backend.app.database.connection import Base, engine
from backend.app.database.models import Document, DocumentChunkRecord

def create_tables() -> None:
    """
    Create the database tables based on the defined by SQLAlchemy models.
    """

    Base.metadata.create_all(bind=engine)

if __name__ == "__main__":
    create_tables()
    print("Database tables created successfully.")