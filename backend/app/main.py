import os, uuid, csv, io
from datetime import datetime, timedelta
from fastapi import FastAPI, Depends, HTTPException, Header, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func
from dotenv import load_dotenv
from .database import Base, engine, get_db, apply_startup_migrations
from .models import Exam, Question, Attempt, StudentAnswer, Purchase, Violation
from .schemas import StartAttempt, SaveAnswer, CreateExam, CreateQuestion
from .security import create_token, require_admin
from .seed import seed, current_week_key, week_label, ensure_week_questions

load_dotenv()
Base.metadata.create_all(bind=engine)
apply_startup_migrations()
app = FastAPI(title="Exam Portal API", version="1.0.0")
origins = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173").split(",")
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=True,
                   allow_methods=["*"], allow_headers=["*"])

@app.on_event("startup")
def startup():
    from .database import SessionLocal
    db = SessionLocal()
    try: seed(db)
    finally: db.close()

def exam_dict(e, include_count=True):
    count = len(e.questions)
    if include_count and e.exam_type == "paid":
        key = current_week_key()
        count = len([q for q in e.questions if q.week_key == key])
    if e.exam_type == "paid":
        week_label_value = week_label(current_week_key())
    else:
        week_label_value = e.week_label
    return {"id": e.id, "title": e.title, "description": e.description, "category": e.category,
            "exam_type": e.exam_type, "duration_minutes": e.duration_minutes, "total_marks": e.total_marks,
            "price": e.price, "published": e.published, "camera_required": e.camera_required,
            "negative_mark": e.negative_mark, "attempt_limit": e.attempt_limit, "week_label": week_label_value,
            "question_count": count if include_count else None}

def questions_for_attempt(a, db):
    exam = db.query(Exam).filter(Exam.id == a.exam_id).first()
    if exam.exam_type == "paid" and a.week_key:
        return db.query(Question).filter(Question.exam_id == exam.id, Question.week_key == a.week_key).order_by(Question.id).all()
    if exam.exam_type == "paid":
        ensure_week_questions(db, exam, current_week_key())
        return db.query(Question).filter(Question.exam_id == exam.id, Question.week_key == current_week_key()).order_by(Question.id).all()
    return list(exam.questions)

def public_question(q):
    return {"id": q.id, "prompt": q.prompt, "options": {"A": q.option_a, "B": q.option_b, "C": q.option_c, "D": q.option_d},
            "marks": q.marks, "topic": q.topic}

def get_attempt(reference, db):
    a = db.query(Attempt).filter(Attempt.reference == reference).first()
    if not a: raise HTTPException(404, "Attempt not found")
    return a

@app.get("/api/health")
def health(): return {"status": "ok", "service": "Exam Portal API"}

@app.get("/api/exams")
def list_exams(type: str | None = None, db: Session = Depends(get_db)):
    q = db.query(Exam).filter(Exam.published == True)
    if type in ("free", "paid"): q = q.filter(Exam.exam_type == type)
    return [exam_dict(e) for e in q.order_by(Exam.id)]

@app.get("/api/exams/{exam_id}")
def get_exam(exam_id: int, db: Session = Depends(get_db)):
    e = db.query(Exam).filter(Exam.id == exam_id, Exam.published == True).first()
    if not e: raise HTTPException(404, "Exam not found")
    return exam_dict(e)

@app.post("/api/payments/demo-purchase")
def demo_purchase(payload: dict, db: Session = Depends(get_db)):
    exam = db.query(Exam).filter(Exam.id == payload.get("exam_id"), Exam.exam_type == "paid", Exam.published == True).first()
    if not exam: raise HTTPException(404, "Paid exam not found")
    ref = "DEMO-" + uuid.uuid4().hex[:12].upper()
    purchase = Purchase(exam_id=exam.id, reference=ref, status="demo_verified")
    db.add(purchase); db.commit()
    return {"mode": "DEMO ONLY", "message": "No real money was charged.", "purchase_reference": ref, "exam": exam.title}

@app.post("/api/attempts/start")
def start_attempt(payload: StartAttempt, db: Session = Depends(get_db)):
    exam = db.query(Exam).filter(Exam.id == payload.exam_id).first() if hasattr(payload, "exam_id") else None
    if not exam:
        raise HTTPException(400, "Send a valid exam_id.")
    purchase_id = None
    week_key = None
    if exam.exam_type == "paid":
        p = db.query(Purchase).filter(Purchase.reference == payload.purchase_reference, Purchase.exam_id == exam.id, Purchase.status == "demo_verified").first()
        if not p: raise HTTPException(402, "A verified purchase is required.")
        if db.query(Attempt).filter(Attempt.purchase_id == p.id).first():
            raise HTTPException(409, "This paid purchase has already been used.")
        purchase_id = p.id
        week_key = current_week_key()
        ensure_week_questions(db, exam, week_key)
    ref = "EP-" + uuid.uuid4().hex[:10].upper()
    a = Attempt(reference=ref, exam_id=exam.id, purchase_id=purchase_id,
                display_name=payload.display_name or "Guest",
                deadline_at=datetime.utcnow() + timedelta(minutes=exam.duration_minutes),
                week_key=week_key)
    db.add(a); db.commit()
    questions = questions_for_attempt(a, db)
    for q in questions: db.add(StudentAnswer(attempt_id=a.id, question_id=q.id))
    db.commit()
    return {"reference": ref, "deadline_at": a.deadline_at.isoformat(), "exam": exam_dict(exam)}

@app.get("/api/attempts/{reference}")
def attempt_state(reference: str, db: Session = Depends(get_db)):
    a = get_attempt(reference, db)
    exam = db.query(Exam).filter(Exam.id == a.exam_id).first()
    if a.status == "in_progress" and datetime.utcnow() > a.deadline_at:
        return submit_internal(a, db, "time_expired")
    answers = {str(x.question_id): {"selected_option": x.selected_option, "marked_review": x.marked_review} for x in a.answers}
    return {"reference": a.reference, "status": a.status, "deadline_at": a.deadline_at.isoformat(),
            "exam": exam_dict(exam), "answers": answers, "violation_count": a.violation_count}

@app.get("/api/attempts/{reference}/questions")
def attempt_questions(reference: str, db: Session = Depends(get_db)):
    a = get_attempt(reference, db)
    if a.status != "in_progress": raise HTTPException(409, "Attempt is already submitted.")
    return [public_question(q) for q in questions_for_attempt(a, db)]

@app.post("/api/attempts/{reference}/answers")
def save_answer(reference: str, payload: SaveAnswer, db: Session = Depends(get_db)):
    a = get_attempt(reference, db)
    if a.status != "in_progress": raise HTTPException(409, "Attempt is already submitted.")
    if datetime.utcnow() > a.deadline_at: return submit_internal(a, db, "time_expired")
    ans = db.query(StudentAnswer).filter(StudentAnswer.attempt_id == a.id, StudentAnswer.question_id == payload.question_id).first()
    if not ans: raise HTTPException(404, "Question not part of this attempt.")
    if payload.selected_option not in (None, "A", "B", "C", "D"): raise HTTPException(400, "Invalid option.")
    ans.selected_option = payload.selected_option
    ans.marked_review = payload.marked_review
    db.commit()
    return {"saved": True}

@app.post("/api/attempts/{reference}/violations")
def log_violation(reference: str, payload: dict, db: Session = Depends(get_db)):
    a = get_attempt(reference, db)
    if a.status != "in_progress": return {"recorded": False}
    kind = str(payload.get("kind", "focus_loss"))[:80]
    db.add(Violation(attempt_id=a.id, kind=kind)); a.violation_count += 1
    db.commit()
    limit = int(payload.get("limit", 3))
    if a.violation_count >= limit: return submit_internal(a, db, "violation_limit")
    return {"recorded": True, "violation_count": a.violation_count, "remaining": max(0, limit-a.violation_count)}

def submit_internal(a, db, reason="student_submit"):
    if a.status != "in_progress":
        return result_payload(a, db)
    exam = db.query(Exam).filter(Exam.id == a.exam_id).first()
    qs = {q.id: q for q in questions_for_attempt(a, db)}
    correct = incorrect = unanswered = 0
    score = 0.0
    for ans in a.answers:
        q = qs.get(ans.question_id)
        if not ans.selected_option: unanswered += 1
        elif ans.selected_option == q.correct_option:
            correct += 1; score += q.marks
        else:
            incorrect += 1; score -= exam.negative_mark
    a.score = max(0, score); a.correct_count = correct; a.incorrect_count = incorrect
    a.unanswered_count = unanswered; a.status = "submitted"; a.submit_reason = reason
    a.submitted_at = datetime.utcnow(); db.commit()
    return result_payload(a, db)

@app.post("/api/attempts/{reference}/submit")
def submit_attempt(reference: str, db: Session = Depends(get_db)):
    return submit_internal(get_attempt(reference, db), db)

def result_payload(a, db):
    exam = db.query(Exam).filter(Exam.id == a.exam_id).first()
    total = sum(q.marks for q in questions_for_attempt(a, db))
    percent = round((a.score or 0) / total * 100, 1) if total else 0
    return {"reference": a.reference, "display_name": a.display_name, "exam": exam_dict(exam),
            "status": a.status, "score": a.score, "total_marks": total, "percentage": percent,
            "correct": a.correct_count, "incorrect": a.incorrect_count, "unanswered": a.unanswered_count,
            "passed": percent >= 40, "started_at": a.started_at.isoformat(),
            "submitted_at": a.submitted_at.isoformat() if a.submitted_at else None,
            "submit_reason": a.submit_reason, "violation_count": a.violation_count}

@app.get("/api/results/{reference}")
def get_result(reference: str, db: Session = Depends(get_db)):
    a = get_attempt(reference, db)
    if a.status != "submitted": raise HTTPException(409, "Result is not available yet.")
    return result_payload(a, db)

@app.get("/api/results/{reference}/review")
def review_result(reference: str, db: Session = Depends(get_db)):
    a = get_attempt(reference, db)
    if a.status != "submitted": raise HTTPException(409, "Submit the exam first.")
    exam = db.query(Exam).filter(Exam.id == a.exam_id).first()
    rows = []
    for q in questions_for_attempt(a, db):
        ans = next((x for x in a.answers if x.question_id == q.id), None)
        rows.append({"question": public_question(q), "selected": ans.selected_option if ans else None,
                     "correct": q.correct_option, "explanation": q.explanation})
    return rows

@app.post("/api/admin/login")
def admin_login(payload: dict):
    username = os.getenv("ADMIN_USERNAME", "admin")
    password = os.getenv("ADMIN_PASSWORD", "ChangeThisAdminPassword123!")
    if payload.get("username") != username or payload.get("password") != password:
        raise HTTPException(401, "Incorrect administrator credentials.")
    return {"token": create_token(username)}

@app.get("/api/admin/dashboard")
def admin_dashboard(db: Session = Depends(get_db), _: str = Depends(require_admin)):
    return {"exams": db.query(Exam).count(), "published": db.query(Exam).filter(Exam.published == True).count(),
            "attempts": db.query(Attempt).count(), "submitted": db.query(Attempt).filter(Attempt.status == "submitted").count(),
            "purchases": db.query(Purchase).count()}

@app.get("/api/admin/exams")
def admin_exams(db: Session = Depends(get_db), _: str = Depends(require_admin)):
    return [exam_dict(e) for e in db.query(Exam).order_by(Exam.id.desc()).all()]

@app.post("/api/admin/exams")
def create_exam(payload: CreateExam, db: Session = Depends(get_db), _: str = Depends(require_admin)):
    e = Exam(**payload.model_dump()); db.add(e); db.commit(); db.refresh(e); return exam_dict(e)

@app.put("/api/admin/exams/{exam_id}")
def update_exam(exam_id: int, payload: CreateExam, db: Session = Depends(get_db), _: str = Depends(require_admin)):
    e = db.query(Exam).filter(Exam.id == exam_id).first()
    if not e: raise HTTPException(404, "Exam not found")
    for k,v in payload.model_dump().items(): setattr(e,k,v)
    db.commit(); return exam_dict(e)

@app.delete("/api/admin/exams/{exam_id}")
def delete_exam(exam_id: int, db: Session = Depends(get_db), _: str = Depends(require_admin)):
    e = db.query(Exam).filter(Exam.id == exam_id).first()
    if not e: raise HTTPException(404, "Exam not found")
    db.delete(e); db.commit(); return {"deleted": True}

@app.post("/api/admin/questions")
def create_question(payload: CreateQuestion, db: Session = Depends(get_db), _: str = Depends(require_admin)):
    if payload.correct_option not in ("A","B","C","D"): raise HTTPException(400, "Correct option must be A, B, C or D.")
    q = Question(**payload.model_dump()); db.add(q); db.commit(); db.refresh(q); return {"id": q.id}

@app.post("/api/admin/questions/import-csv")
async def import_questions(exam_id: int, file: UploadFile = File(...), db: Session = Depends(get_db), _: str = Depends(require_admin)):
    content = (await file.read()).decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(content))
    count = 0
    for row in reader:
        q = Question(exam_id=exam_id, prompt=row["prompt"], option_a=row["option_a"], option_b=row["option_b"],
                     option_c=row["option_c"], option_d=row["option_d"], correct_option=row["correct_option"].upper(),
                     explanation=row.get("explanation",""), topic=row.get("topic","General"), marks=float(row.get("marks",1)))
        db.add(q); count += 1
    db.commit(); return {"imported": count}

@app.get("/api/admin/attempts")
def admin_attempts(db: Session = Depends(get_db), _: str = Depends(require_admin)):
    rows = db.query(Attempt).order_by(Attempt.started_at.desc()).limit(100).all()
    return [{"reference":a.reference,"display_name":a.display_name,"exam_id":a.exam_id,"status":a.status,
             "score":a.score,"violations":a.violation_count,"started_at":a.started_at.isoformat()} for a in rows]
