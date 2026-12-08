from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Float, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base

class Exam(Base):
    __tablename__ = "exams"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(180), nullable=False)
    description = Column(Text, default="")
    category = Column(String(80), default="Aptitude")
    exam_type = Column(String(20), default="free")
    duration_minutes = Column(Integer, default=30)
    total_marks = Column(Float, default=20)
    price = Column(Float, default=0)
    published = Column(Boolean, default=True)
    camera_required = Column(Boolean, default=False)
    negative_mark = Column(Float, default=0)
    attempt_limit = Column(Integer, default=0)  # 0 = unlimited
    week_label = Column(String(80), default="")
    questions = relationship("Question", back_populates="exam", cascade="all, delete-orphan")

class Question(Base):
    __tablename__ = "questions"
    id = Column(Integer, primary_key=True, index=True)
    exam_id = Column(Integer, ForeignKey("exams.id"), nullable=False)
    prompt = Column(Text, nullable=False)
    option_a = Column(String(500), nullable=False)
    option_b = Column(String(500), nullable=False)
    option_c = Column(String(500), nullable=False)
    option_d = Column(String(500), nullable=False)
    correct_option = Column(String(1), nullable=False)
    explanation = Column(Text, default="")
    marks = Column(Float, default=1)
    topic = Column(String(100), default="General")
    week_key = Column(String(20), nullable=True, index=True)
    exam = relationship("Exam", back_populates="questions")

class Purchase(Base):
    __tablename__ = "purchases"
    id = Column(Integer, primary_key=True)
    exam_id = Column(Integer, ForeignKey("exams.id"), nullable=False)
    reference = Column(String(80), unique=True, nullable=False)
    status = Column(String(30), default="demo_verified")
    created_at = Column(DateTime, default=datetime.utcnow)

class Attempt(Base):
    __tablename__ = "attempts"
    id = Column(Integer, primary_key=True)
    reference = Column(String(80), unique=True, index=True, nullable=False)
    exam_id = Column(Integer, ForeignKey("exams.id"), nullable=False)
    purchase_id = Column(Integer, ForeignKey("purchases.id"), nullable=True)
    display_name = Column(String(100), default="Guest")
    status = Column(String(30), default="in_progress")
    started_at = Column(DateTime, default=datetime.utcnow)
    submitted_at = Column(DateTime, nullable=True)
    deadline_at = Column(DateTime, nullable=False)
    score = Column(Float, nullable=True)
    correct_count = Column(Integer, default=0)
    incorrect_count = Column(Integer, default=0)
    unanswered_count = Column(Integer, default=0)
    violation_count = Column(Integer, default=0)
    submit_reason = Column(String(100), default="")
    week_key = Column(String(20), nullable=True)
    answers = relationship("StudentAnswer", back_populates="attempt", cascade="all, delete-orphan")

class StudentAnswer(Base):
    __tablename__ = "student_answers"
    id = Column(Integer, primary_key=True)
    attempt_id = Column(Integer, ForeignKey("attempts.id"), nullable=False)
    question_id = Column(Integer, ForeignKey("questions.id"), nullable=False)
    selected_option = Column(String(1), nullable=True)
    marked_review = Column(Boolean, default=False)
    attempt = relationship("Attempt", back_populates="answers")

class Violation(Base):
    __tablename__ = "violations"
    id = Column(Integer, primary_key=True)
    attempt_id = Column(Integer, ForeignKey("attempts.id"), nullable=False)
    kind = Column(String(80), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
