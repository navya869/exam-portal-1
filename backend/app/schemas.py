from pydantic import BaseModel, Field
from typing import Optional

class StartAttempt(BaseModel):
    exam_id: int
    display_name: str = Field(default="Guest", max_length=100)
    purchase_reference: Optional[str] = None

class SaveAnswer(BaseModel):
    question_id: int
    selected_option: Optional[str] = None
    marked_review: bool = False

class CreateExam(BaseModel):
    title: str
    description: str = ""
    category: str = "Aptitude"
    exam_type: str = "free"
    duration_minutes: int = 30
    total_marks: float = 20
    price: float = 0
    published: bool = True
    camera_required: bool = False
    negative_mark: float = 0
    attempt_limit: int = 0
    week_label: str = ""

class CreateQuestion(BaseModel):
    exam_id: int
    prompt: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    correct_option: str
    explanation: str = ""
    marks: float = 1
    topic: str = "General"
