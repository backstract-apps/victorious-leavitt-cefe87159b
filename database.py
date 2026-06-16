

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-3eb55f2810d34330b7045abc4fc30f17-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODE2MjYwNjMsInAiOnsicm9hIjp7Im5zIjpbIjAxOWVkMTMwLTNmMDEtNzY2NC04ZGJiLTc1YmY5OGQ5NTg0NSJdfSwicnciOnsibnMiOlsiMDE5ZWQxMzAtM2YwMS03NjY0LThkYmItNzViZjk4ZDk1ODQ1Il19fSwicmlkIjoiNGU2NTBlMWUtYmI0Yi00OTIxLWE0MWMtNDM0NjVlMGYzOGM1In0.w5rZf6bIwcij-vcCApEh3hK76ffyfly6fBTXRWetlJy9x5cABBHwbyo87Xx2585l1stxRiwZvZ9S_sR66jOEAQ",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

