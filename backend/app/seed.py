from sqlalchemy.orm import Session
from .models import Exam, Question
from datetime import datetime

def current_week_key(now=None):
    now = now or datetime.utcnow()
    iso = now.isocalendar()
    return f"{iso.year}-W{iso.week:02d}"

def week_label(key):
    year, week = key.split("-W")
    return f"Week {int(week)}, {year}"

def format_week_bank(base, n):
    n = max(2, n)
    factorial = 1
    for value in range(1, n + 1):
        factorial *= value
    values = {
        "n": n,
        "n*n": n*n,
        "n*n+n": n*n+n,
        "n*n-n": n*n-n,
        "n*n*n": n*n*n,
        "n*2": n*2,
        "n*3": n*3,
        "n*4": n*4,
        "n*5": n*5,
        "n*6": n*6,
        "n*10": n*10,
        "n+n": n+n,
        "n+2": n+2,
        "n+n//2": n+n//2,
        "n-n//5": n-n//5,
        "n-n//4": n-n//4,
        "n-n//10": n-n//10,
        "n//2": n//2,
        "n//5": n//5,
        "n//4": n//4,
        "n//10": n//10,
        "n*(n-1)//2": n*(n-1)//2,
        "n*(n+1)//2": n*(n+1)//2,
        "factorial": factorial,
        "2**n": 2**n,
    }
    return [tuple(text.format(**values) for text in item) for item in base]

def paid_question_bank(category, week_key):
    n = 2 + sum(ord(char) for char in week_key) % 17
    category = category.upper()
    if "JEE" in category:
        base = [
            ("If f(x)=x^2-{n}x+{n}, what is f({n})?", "{n}", "{n*n}", "{n*n+n}", "{n*n-n}", "C", "Substitute x={n} into the expression.", "Mathematics"),
            ("A projectile is launched at 45 degrees with speed {n} m/s. Its maximum range is approximately?", "{n*n}/10 m", "{n*n}/5 m", "{n*n} m", "{n*n*n} m", "B", "Maximum range at 45 degrees is u squared divided by g.", "Physics"),
            ("Which element has atomic number {n}?", "Hydrogen", "Oxygen", "Calcium", "Neon", "C", "Atomic number {n} corresponds to Calcium.", "Chemistry"),
            ("The derivative of x^3 + {n}x is?", "3x^2", "3x^2+{n}", "x^2+{n}", "3x^2+{n}x", "B", "Use the power rule and differentiate each term.", "Calculus"),
            ("A body moves {n} metres uniformly in 10 seconds. Its velocity is?", "{n}/10 m/s", "{n} m/s", "10/{n} m/s", "{n*10} m/s", "A", "Velocity is displacement divided by time.", "Physics"),
            ("The sum of the first {n} natural numbers is?", "{n*n}", "{n*(n+1)//2}", "{n*(n-1)//2}", "{n+n}", "B", "Use n(n+1)/2.", "Mathematics"),
            ("If two vectors are perpendicular, their dot product is?", "Maximum", "Minimum", "Zero", "One", "C", "The cosine of 90 degrees is zero.", "Physics"),
            ("What is the oxidation state of oxygen in H2O?", "-2", "-1", "0", "+2", "A", "In water, oxygen has oxidation state -2.", "Chemistry"),
            ("What is 2^{n}?", "{2**n}", "{n*n}", "{n*2}", "{n+2}", "A", "Multiply 2 by itself {n} times.", "Mathematics"),
            ("A concave mirror with radius {n} cm has focal length?", "{n} cm", "{n//2} cm", "{n*2} cm", "{n+n} cm", "B", "Focal length equals radius divided by two.", "Physics"),
            ("The SI unit of force is?", "Pascal", "Newton", "Joule", "Watt", "B", "Force is measured in newtons.", "Physics"),
            ("An object with mass {n} kg is accelerated at {n} m/s^2. Force is?", "{n*n} N", "{n} N", "{n+n} N", "{n//2} N", "A", "Force equals mass multiplied by acceleration.", "Physics"),
            ("The pH of a neutral solution at 25 degrees C is?", "0", "7", "14", "1", "B", "A neutral solution has pH 7 at room temperature.", "Chemistry"),
            ("The integral of 2x dx is?", "x", "x^2", "x^2+C", "2x^2+C", "C", "Integrate 2x using the power rule and add the constant.", "Calculus"),
            ("The refractive index of a vacuum is approximately?", "0", "1", "1.5", "2", "B", "Vacuum has a refractive index of approximately 1.", "Physics"),
            ("The geometric mean of {n} and {n*4} is?", "{n}", "{n*2}", "{n*3}", "{n*4}", "B", "The geometric mean is the square root of their product.", "Mathematics"),
            ("At constant temperature, Boyle's law relates?", "Pressure and volume", "Mass and volume", "Energy and time", "Pressure and temperature", "A", "Boyle's law describes the inverse relationship between pressure and volume.", "Chemistry"),
            ("A resistance of {n} ohms carrying {n} amperes dissipates?", "{n*n} W", "{n} W", "{n*2} W", "{n//2} W", "A", "Power is I squared times resistance.", "Physics"),
            ("The nth term of an arithmetic sequence with difference {n} is?", "n", "n*n", "{n}n", "{n}+n", "C", "The position n term includes a coefficient of {n}.", "Mathematics"),
            ("The chemical formula for sulfuric acid is?", "HCl", "H2SO4", "HNO3", "H3PO4", "B", "Sulfuric acid is H2SO4.", "Chemistry"),
        ]
    elif "PLACEMENT" in category:
        base = [
            ("A team's score increased from {n} to {n+n//2}. What was the percentage increase?", "25%", "50%", "{n//2}%", "75%", "B", "The increase is 50 percent of the original value.", "Aptitude"),
            ("Complete the analogy: Book : Reading :: Pen : ?", "Writing", "Ink", "Paper", "Drawing", "A", "A pen is used for writing.", "Verbal"),
            ("How many ways can {n} distinct people stand in a line?", "{n}", "{n*n}", "{factorial}", "{n*2}", "C", "The number of arrangements is n factorial.", "Logical Reasoning"),
            ("If every student shakes hands once with another, for {n} students the number is?", "{n}", "{n*(n-1)//2}", "{n*n}", "{n*(n+1)//2}", "B", "Use n(n-1)/2.", "Aptitude"),
            ("Choose the odd one out: Java, Python, C++, ?", "Compiler", "Ruby", "Go", "Kotlin", "A", "Compiler is a tool, not a programming language.", "Technical"),
            ("A product costs Rs. {n}. A 20 percent discount reduces it to?", "{n-n//5}", "{n-n//4}", "{n-n//10}", "{n}", "A", "Subtract 20 percent of the marked price.", "Aptitude"),
            ("Which is a primary key constraint?", "Duplicate allowed", "Unique identifier", "Null only", "Unrelated column", "B", "A primary key uniquely identifies each record.", "Database"),
            ("What comes next: {n}, {n*2}, {n*3}, {n*4}, ?", "{n*5}", "{n*n}", "{n*6}", "{n+n}", "A", "Each term increases by {n}.", "Logical Reasoning"),
            ("Which OSI layer performs routing?", "Data Link", "Network", "Transport", "Physical", "B", "The Network layer handles routing.", "Networking"),
            ("A process arriving first is usually handled by?", "LIFO", "FIFO", "Random", "Priority only", "B", "First in, first out handling is FIFO.", "Operating Systems"),
            ("A clock loses {n} minutes every hour. In 10 hours it loses?", "{n*10} minutes", "{n} minutes", "{n//2} minutes", "{n*2} minutes", "A", "Multiply the hourly loss by ten.", "Aptitude"),
            ("What is the probability of a fair coin showing heads?", "0", "0.25", "0.5", "1", "C", "There are two equally likely outcomes.", "Aptitude"),
            ("Which sorting algorithm typically uses divide and conquer?", "Bubble sort", "Merge sort", "Selection sort", "Insertion sort", "B", "Merge sort divides, sorts, and combines.", "Algorithms"),
            ("What does HTTP status 404 indicate?", "Success", "Not found", "Unauthorized", "Server error", "B", "404 means the requested resource was not found.", "Networking"),
            ("In an SQL JOIN, rows are matched by?", "Table name", "A join condition", "Row number", "File size", "B", "A join condition defines matching records.", "Database"),
            ("A train moves {n} km in 1 hour. Its speed is?", "{n} km/h", "{n*2} km/h", "1/{n} km/h", "{n//2} km/h", "A", "Speed is distance divided by time.", "Aptitude"),
            ("Which is a soft skill important in interviews?", "Compiler design", "Communication", "CPU scheduling", "Normalization", "B", "Clear communication is essential in a team.", "Communication"),
            ("What is the average of {n} and {n*3}?", "{n}", "{n*2}", "{n*3}", "{n*4}", "B", "The average is half of the sum.", "Aptitude"),
            ("Which diagram represents system interactions?", "ER diagram", "Use-case diagram", "Flowchart only", "Pie chart", "B", "A use-case diagram represents interactions between users and systems.", "Software"),
            ("A queue at a service counter follows?", "LIFO", "FIFO", "Random", "Reverse", "B", "People are normally served in FIFO order.", "Logical Reasoning"),
        ]
    else:
        base = [
            ("What is the output of 1 << {n}?", "{n}", "{2**n}", "{n*n}", "{n//2}", "B", "Left shifting 1 by n produces 2 raised to n.", "Programming"),
            ("Which data structure has LIFO behavior?", "Queue", "Tree", "Stack", "Graph", "C", "A stack follows Last In, First Out.", "Data Structures"),
            ("In SQL, which clause removes duplicate rows?", "WHERE", "DISTINCT", "ORDER BY", "GROUP", "B", "DISTINCT eliminates duplicate output rows.", "Database"),
            ("Which protocol is used for secure web traffic?", "FTP", "HTTP", "HTTPS", "SMTP", "C", "HTTPS secures HTTP traffic with TLS.", "Networking"),
            ("What is the Big-O time of binary search?", "O(n)", "O(log n)", "O(n log n)", "O(n^2)", "B", "Binary search halves the search area each step.", "Algorithms"),
            ("In Python, a set stores?", "Ordered pairs", "Unique values", "Only numbers", "Only strings", "B", "A Python set stores unique, unordered values.", "Programming"),
            ("Which traversal naturally uses a stack?", "BFS", "DFS", "Hashing", "Sorting", "B", "Depth-first traversal follows a stack or recursive call stack.", "Algorithms"),
            ("What does API stand for?", "Application Process Interface", "Application Programming Interface", "Automated Program Input", "Applied Programming Internet", "B", "API expands to Application Programming Interface.", "Networking"),
            ("Which keyword creates a class in Python?", "object", "function", "class", "type", "C", "Python uses the class keyword for class definitions.", "Programming"),
            ("Which normal form removes transitive dependencies?", "1NF", "2NF", "3NF", "BCNF", "C", "Third normal form removes transitive dependencies.", "Database"),
            ("Which keyword declares a constant in JavaScript?", "var", "let", "const", "static", "C", "const declares a block-scoped binding that cannot be reassigned.", "Programming"),
            ("Which HTTP method updates existing resources?", "GET", "POST", "PUT", "HEAD", "C", "PUT is commonly used to replace or update a resource.", "Networking"),
            ("What is a primary key?", "Optional duplicate value", "Unique row identifier", "Large text field", "Foreign reference", "B", "A primary key uniquely identifies each row.", "Database"),
            ("What is the worst-case Big-O of linear search?", "O(1)", "O(log n)", "O(n)", "O(n^2)", "C", "Linear search may inspect every element.", "Algorithms"),
            ("A linked list does not require?", "Nodes", "Pointers", "Contiguous memory", "Head reference", "C", "Linked list nodes can occupy non-contiguous memory.", "Data Structures"),
            ("Which Git command creates a new branch?", "git add", "git branch", "git commit", "git push", "B", "git branch creates or lists branches.", "Tools"),
            ("In object-oriented programming, inheritance provides?", "Data duplication", "Code reuse", "No relationships", "Random behavior", "B", "Inheritance allows derived classes to reuse base behavior.", "Programming"),
            ("Which unit represents network transfer speed?", "Hz", "Mbps", "Pixel", "Byte", "B", "Network transfer speed is commonly measured in Mbps.", "Networking"),
            ("A REST API resource is commonly identified by?", "A URL", "A CPU", "A socket only", "A database file", "A", "REST resources are identified using URLs.", "Networking"),
            ("In a relational database, a foreign key references?", "Another table's key", "Only text", "A server port", "A file path", "A", "A foreign key establishes a link to a referenced key.", "Database"),
        ]
    return format_week_bank(base, n)

def ensure_week_questions(db, exam, week_key):
    existing = db.query(Question).filter(Question.exam_id == exam.id, Question.week_key == week_key).all()
    existing_prompts = {item.prompt for item in existing}
    bank = paid_question_bank(exam.category, week_key)
    missing = [item for item in bank if item[0] not in existing_prompts]
    if not missing:
        return
    for item in missing:
        db.add(Question(exam_id=exam.id, week_key=week_key, prompt=item[0],
                        option_a=item[1], option_b=item[2], option_c=item[3],
                        option_d=item[4], correct_option=item[5], explanation=item[6],
                        topic=item[7], marks=1))
    db.commit()

def seed(db: Session):
    if db.query(Exam).count():
        week_key = current_week_key()
        for exam in db.query(Exam).filter(Exam.exam_type == "paid").all():
            exam.week_label = week_label(week_key)
            ensure_week_questions(db, exam, week_key)
        db.commit()
        return
    samples = [
        ("Aptitude Practice Test", "A focused 10-question aptitude practice paper.", "Aptitude", "free", 20, 10, 0),
        ("Logical Reasoning", "Practice patterns, logic and analytical thinking.", "Reasoning", "free", 25, 20, 0),
        ("JEE Free Practice Test", "A sample JEE-style practice paper.", "JEE", "free", 30, 20, 0),
        ("Weekly JEE Mock Test", "Premium weekly mock examination. Demo payment enabled.", "JEE", "paid", 45, 20, 99),
        ("Campus Placement Assessment", "A placement-focused aptitude assessment.", "Placement", "paid", 35, 20, 79),
        ("Technical Skills Examination", "Fundamentals of programming and computing.", "Technical", "paid", 40, 20, 89),
    ]
    bank = [
        ("What is 15% of 200?", "20", "25", "30", "35", "C", "15% of 200 = 0.15 × 200 = 30.", "Quantitative"),
        ("Find the next number: 2, 4, 8, 16, ?", "18", "24", "32", "36", "C", "Each number is multiplied by 2.", "Reasoning"),
        ("If CAT is coded as DBU, how is DOG coded?", "EPH", "EOG", "FPH", "DPH", "A", "Each letter moves one position forward.", "Reasoning"),
        ("A train travels 120 km in 2 hours. What is its speed?", "40 km/h", "50 km/h", "60 km/h", "80 km/h", "C", "Speed = distance / time = 60 km/h.", "Quantitative"),
        ("Choose the synonym of 'brief'.", "Lengthy", "Concise", "Complex", "Unclear", "B", "Brief means short or concise.", "Verbal"),
        ("Which data structure follows FIFO?", "Stack", "Tree", "Queue", "Graph", "C", "A queue follows First In, First Out.", "Technical"),
        ("What does CPU stand for?", "Central Processing Unit", "Computer Personal Unit", "Central Program Utility", "Control Processing User", "A", "CPU stands for Central Processing Unit.", "Technical"),
        ("If 5 workers finish a task in 6 days, how many worker-days are needed?", "11", "25", "30", "35", "C", "5 × 6 = 30 worker-days.", "Quantitative"),
        ("Which is a prime number?", "21", "27", "29", "33", "C", "29 has exactly two positive divisors.", "Quantitative"),
        ("Which language runs natively in web browsers?", "Python", "JavaScript", "C", "SQL", "B", "JavaScript is the native browser scripting language.", "Technical"),
    ]
    for title, desc, cat, typ, duration, count, price in samples:
        ex = Exam(title=title, description=desc, category=cat, exam_type=typ,
                  duration_minutes=duration, total_marks=count, price=price,
                  week_label=week_label(current_week_key()) if typ == "paid" else "")
        db.add(ex); db.flush()
        if typ == "paid":
            ensure_week_questions(db, ex, current_week_key())
            continue
        for i in range(count):
            q = bank[i % len(bank)]
            db.add(Question(exam_id=ex.id, prompt=q[0], option_a=q[1], option_b=q[2],
                            option_c=q[3], option_d=q[4], correct_option=q[5],
                            explanation=q[6], topic=q[7], marks=1))
    db.commit()
