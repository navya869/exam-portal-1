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
        "discount": round(n * 0.8, 2),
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
            ("If f(x)=x^2-{n}x+{n}, what is f({n})?", "{n}", "{n*n}", "{n*n+n}", "{n*n-n}", "A", "Substitute x={n}: {n}^2 - {n}×{n} + {n} = {n}.", "Mathematics"),
            ("A projectile is launched at 45 degrees with speed {n} m/s. Its maximum range is approximately? (Use g=10 m/s^2.)", "{n*n}/10 m", "{n*n}/5 m", "{n*n} m", "{n*n*n} m", "A", "At 45 degrees, range is u squared divided by g: {n} squared / 10.", "Physics"),
            ("What is the atomic number of calcium?", "18", "20", "16", "12", "B", "Calcium has 20 protons, so its atomic number is 20.", "Chemistry"),
            ("The derivative of x^3 + {n}x is?", "3x^2", "3x^2+{n}", "x^2+{n}", "3x^2+{n}x", "B", "Use the power rule and differentiate each term.", "Calculus"),
            ("A body moves {n} metres uniformly in 10 seconds. Its velocity is?", "{n}/10 m/s", "{n} m/s", "10/{n} m/s", "{n*10} m/s", "A", "Velocity is displacement divided by time.", "Physics"),
            ("The sum of the first {n} natural numbers is?", "{n*n}", "{n*(n+1)//2}", "{n*(n-1)//2}", "{n+n}", "B", "Use n(n+1)/2.", "Mathematics"),
            ("If two vectors are perpendicular, their dot product is?", "Maximum", "Minimum", "Zero", "One", "C", "The cosine of 90 degrees is zero.", "Physics"),
            ("What is the oxidation state of oxygen in H2O?", "-2", "-1", "0", "+2", "A", "In water, oxygen has oxidation state -2.", "Chemistry"),
            ("What is 2^{n}?", "{2**n}", "{n*n}", "{n*2}", "{n+2}", "A", "Multiply 2 by itself {n} times.", "Mathematics"),
            ("A concave mirror has a radius of curvature of 20 cm. What is its focal length?", "5 cm", "10 cm", "20 cm", "40 cm", "B", "Focal length is half the radius of curvature: 20/2 = 10 cm.", "Physics"),
            ("The SI unit of force is?", "Pascal", "Newton", "Joule", "Watt", "B", "Force is measured in newtons.", "Physics"),
            ("An object with mass {n} kg is accelerated at {n} m/s^2. Force is?", "{n*n} N", "{n} N", "{n+n} N", "{n//2} N", "A", "Force equals mass multiplied by acceleration.", "Physics"),
            ("The pH of a neutral solution at 25 degrees C is?", "0", "7", "14", "1", "B", "A neutral solution has pH 7 at room temperature.", "Chemistry"),
            ("The integral of 2x dx is?", "x", "x^2", "x^2+C", "2x^2+C", "C", "Integrate 2x using the power rule and add the constant.", "Calculus"),
            ("The refractive index of a vacuum is approximately?", "0", "1", "1.5", "2", "B", "Vacuum has a refractive index of approximately 1.", "Physics"),
            ("The geometric mean of {n} and {n*4} is?", "{n}", "{n*2}", "{n*3}", "{n*4}", "B", "The geometric mean is the square root of their product.", "Mathematics"),
            ("At constant temperature, Boyle's law relates?", "Pressure and volume", "Mass and volume", "Energy and time", "Pressure and temperature", "A", "Boyle's law describes the inverse relationship between pressure and volume.", "Chemistry"),
            ("A resistance of {n} ohms carrying {n} amperes dissipates?", "{n*n} W", "{n} W", "{n*2} W", "{n//2} W", "A", "Power is I squared times resistance.", "Physics"),
            ("An arithmetic sequence starts at 0 and increases by {n} each time. What is its third term?", "{n}", "{n*2}", "{n*3}", "{n*4}", "B", "The terms are 0, {n}, {n*2}, {n*3}; the third term is {n*2}.", "Mathematics"),
            ("The chemical formula for sulfuric acid is?", "HCl", "H2SO4", "HNO3", "H3PO4", "B", "Sulfuric acid is H2SO4.", "Chemistry"),
        ]
    elif "PLACEMENT" in category:
        base = [
            ("A team's score increased from 100 to 150. What was the percentage increase?", "25%", "50%", "40%", "75%", "B", "The increase is 50 out of an original 100, so it is 50 percent.", "Aptitude"),
            ("Complete the analogy: Book : Reading :: Pen : ?", "Writing", "Ink", "Paper", "Drawing", "A", "A pen is used for writing.", "Verbal"),
            ("How many ways can {n} distinct people stand in a line?", "{n}", "{n*n}", "{factorial}", "{n*2}", "C", "The number of arrangements is n factorial.", "Logical Reasoning"),
            ("If every student shakes hands once with another, for {n} students the number is?", "{n}", "{n*(n-1)//2}", "{n*n}", "{n*(n+1)//2}", "B", "Use n(n-1)/2.", "Aptitude"),
            ("Choose the odd one out: Java, Python, C++, ?", "Compiler", "Ruby", "Go", "Kotlin", "A", "Compiler is a tool, not a programming language.", "Technical"),
            ("A product costs Rs. {n}. A 20 percent discount reduces it to?", "Rs. {discount:.2f}", "Rs. {n-n//4}", "Rs. {n-n//10}", "Rs. {n}", "A", "The sale price is 80 percent of the marked price: {n} × 0.8 = Rs. {discount:.2f}.", "Aptitude"),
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

def free_question_bank(category):
    category = category.upper()
    if "JEE" in category:
        return paid_question_bank("JEE", "2026-W01")
    if "TECHNICAL" in category:
        return paid_question_bank("Technical", "2026-W01")
    if "REASONING" in category:
        return [
            ("Find the next number: 3, 6, 12, 24, ?", "36", "42", "48", "54", "C", "Each term is multiplied by 2.", "Number Series"),
            ("If CAT is coded as DBU, how is DOG coded?", "EPH", "EOG", "FPH", "DPH", "A", "Each letter is replaced by the next letter in the alphabet.", "Coding"),
            ("Choose the odd one out: Triangle, Square, Circle, Cube.", "Triangle", "Square", "Circle", "Cube", "D", "Cube is three-dimensional; the others are two-dimensional.", "Classification"),
            ("A is taller than B. B is taller than C. Who is the shortest?", "A", "B", "C", "Cannot say", "C", "The order is A taller than B taller than C.", "Ordering"),
            ("Complete the series: AZ, BY, CX, ?", "DW", "DX", "EV", "EW", "A", "The first letter moves forward and the second moves backward.", "Letter Series"),
            ("If today is Monday, what day will it be after 10 days?", "Wednesday", "Thursday", "Friday", "Saturday", "B", "Ten days after Monday is Thursday.", "Calendar"),
            ("Which word cannot be made from LISTEN?", "SILENT", "TINSEL", "ENLIST", "LITTLE", "D", "LITTLE needs two Ls and two Ts, which LISTEN does not contain.", "Word Logic"),
            ("All roses are flowers. Some flowers fade quickly. Which conclusion must be true?", "All roses fade quickly", "Some roses fade quickly", "All roses are flowers", "No flowers are roses", "C", "This repeats the first statement; no claim links roses with quick fading.", "Deduction"),
            ("Find the missing number: 2, 5, 10, 17, 26, ?", "35", "36", "37", "38", "C", "The differences are 3, 5, 7, 9, then 11; 26+11=37.", "Number Series"),
            ("Ravi faces north, turns right, then turns right again. Which direction is he facing?", "North", "South", "East", "West", "B", "Two right turns make a 180-degree turn to the south.", "Direction"),
            ("Book is to author as painting is to?", "Reader", "Artist", "Gallery", "Colour", "B", "An author creates a book; an artist creates a painting.", "Analogy"),
            ("How many letters are between C and J in the alphabet?", "5", "6", "7", "8", "B", "D, E, F, G, H, and I are six letters.", "Alphabet"),
            ("If 1 January is Tuesday, what day is 8 January?", "Monday", "Tuesday", "Wednesday", "Thursday", "B", "Seven days later is the same weekday.", "Calendar"),
            ("Find the next pair: (1,2), (2,4), (3,6), ?", "(4,7)", "(4,8)", "(5,8)", "(6,9)", "B", "The second number is twice the first.", "Pattern"),
            ("Some pens are blue. All blue objects are colourful. Which follows?", "All pens are colourful", "Some pens are colourful", "No pens are colourful", "All colourful things are pens", "B", "The pens that are blue are colourful.", "Deduction"),
            ("Which number does not belong: 4, 9, 16, 20, 25?", "4", "9", "20", "25", "C", "The others are perfect squares; 20 is not.", "Classification"),
            ("If EAST is written as FBTU, how is WEST written?", "XFTU", "XFTV", "VDRS", "XGTV", "A", "Each letter is shifted forward by one.", "Coding"),
            ("A is the brother of B. B is the sister of C. How is A related to C?", "Brother", "Sister", "Father", "Cannot say", "A", "A is male and shares the sibling relationship with C.", "Relationships"),
            ("Find the next letter: A, C, F, J, O, ?", "T", "U", "V", "W", "B", "The jumps are +2, +3, +4, +5, then +6: U.", "Letter Series"),
            ("If 5 machines make 5 items in 5 minutes, how long do 10 machines take to make 10 items?", "5 minutes", "10 minutes", "15 minutes", "20 minutes", "A", "Each machine makes one item in five minutes; ten machines make ten in five minutes.", "Logic"),
        ]
    return [
        ("What is 15% of 200?", "20", "25", "30", "35", "C", "0.15 × 200 = 30.", "Percentages"),
        ("A number increased by 20% becomes 120. What was the original number?", "90", "96", "100", "110", "C", "120 ÷ 1.2 = 100.", "Percentages"),
        ("A train travels 120 km in 2 hours. What is its average speed?", "40 km/h", "50 km/h", "60 km/h", "80 km/h", "C", "Speed = distance ÷ time = 120 ÷ 2 = 60 km/h.", "Speed"),
        ("If 5 workers finish a task in 6 days, how many worker-days are needed?", "11", "25", "30", "35", "C", "5 workers × 6 days = 30 worker-days.", "Work"),
        ("What is the simple interest on Rs. 1,000 at 5% per year for 2 years?", "Rs. 50", "Rs. 100", "Rs. 150", "Rs. 200", "B", "Simple interest = principal × rate × time = 1000 × .05 × 2 = 100.", "Interest"),
        ("Find the average of 12, 18, and 24.", "16", "18", "20", "22", "B", "(12 + 18 + 24) ÷ 3 = 18.", "Averages"),
        ("A ratio is 2:3 and the total is 25. What is the larger part?", "10", "12", "15", "18", "C", "There are five parts; each is 5, so the larger part is 3×5=15.", "Ratios"),
        ("What is the area of a rectangle 8 cm long and 5 cm wide?", "13 cm²", "26 cm²", "40 cm²", "80 cm²", "C", "Area = length × width = 8 × 5 = 40 cm².", "Mensuration"),
        ("A product marked Rs. 500 is discounted by 10%. What is its sale price?", "Rs. 400", "Rs. 450", "Rs. 475", "Rs. 490", "B", "10% of 500 is 50; 500−50=450.", "Discount"),
        ("What is the next number: 2, 4, 8, 16, ?", "18", "24", "30", "32", "D", "Each number is multiplied by 2.", "Number Series"),
        ("A car covers 150 km using 10 litres of fuel. What is its mileage?", "10 km/L", "12 km/L", "15 km/L", "20 km/L", "C", "Mileage = 150 ÷ 10 = 15 km/L.", "Rates"),
        ("What is 3/4 of 80?", "40", "50", "60", "70", "C", "80 × 3/4 = 60.", "Fractions"),
        ("A shop buys an item for Rs. 800 and sells it for Rs. 920. What is the profit percent?", "10%", "12%", "15%", "20%", "C", "Profit is 120; 120 ÷ 800 × 100 = 15%.", "Profit and Loss"),
        ("How many minutes are in 2.5 hours?", "120", "135", "150", "180", "C", "2.5 × 60 = 150 minutes.", "Time"),
        ("What is the perimeter of a square with side 7 cm?", "14 cm", "21 cm", "28 cm", "49 cm", "C", "Perimeter = 4 × 7 = 28 cm.", "Mensuration"),
        ("A quantity falls from 80 to 60. What is the percentage decrease?", "20%", "25%", "30%", "40%", "B", "Decrease is 20; 20 ÷ 80 × 100 = 25%.", "Percentages"),
        ("If x + 7 = 19, what is x?", "10", "11", "12", "13", "C", "Subtract 7 from both sides: x=12.", "Algebra"),
        ("What is the probability of rolling an even number on a fair six-sided die?", "1/6", "1/3", "1/2", "2/3", "C", "Three of six outcomes are even, so the probability is 3/6=1/2.", "Probability"),
        ("A bus leaves at 9:20 and arrives at 11:05. How long is the journey?", "1 h 35 min", "1 h 45 min", "1 h 55 min", "2 h 5 min", "B", "From 9:20 to 11:05 is 1 hour 45 minutes.", "Time"),
        ("What is the least common multiple of 6 and 8?", "12", "18", "24", "48", "C", "24 is the smallest positive number divisible by both 6 and 8.", "Number Theory"),
    ]

def ensure_free_questions(db, exam):
    bank = free_question_bank(exam.category)
    questions = db.query(Question).filter(Question.exam_id == exam.id, Question.week_key.is_(None)).order_by(Question.id).all()
    used = set()
    for question in questions:
        replacement = next((item for item in bank if item[0] == question.prompt and item[0] not in used), None)
        if replacement is None:
            replacement = next((item for item in bank if item[0] not in used), None)
            if replacement is None:
                continue
            question.prompt, question.option_a, question.option_b, question.option_c, question.option_d = replacement[:5]
            question.correct_option, question.explanation, question.topic = replacement[5:]
        used.add(replacement[0])
    for item in bank:
        if item[0] not in used:
            db.add(Question(exam_id=exam.id, prompt=item[0], option_a=item[1], option_b=item[2],
                            option_c=item[3], option_d=item[4], correct_option=item[5],
                            explanation=item[6], topic=item[7], marks=1))
    exam.total_marks = 20
    db.commit()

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
        free_titles = {"Aptitude Practice Test", "Logical Reasoning", "JEE Free Practice Test"}
        for exam in db.query(Exam).filter(Exam.title.in_(free_titles)).all():
            ensure_free_questions(db, exam)
        for exam in db.query(Exam).filter(Exam.exam_type == "paid").all():
            exam.week_label = week_label(week_key)
            ensure_week_questions(db, exam, week_key)
        db.commit()
        return
    samples = [
        ("Aptitude Practice Test", "A focused aptitude practice paper with original questions.", "Aptitude", "free", 20, 20, 0),
        ("Logical Reasoning", "Practice patterns, logic and analytical thinking.", "Reasoning", "free", 25, 20, 0),
        ("JEE Free Practice Test", "A sample JEE-style practice paper.", "JEE", "free", 30, 20, 0),
        ("Weekly JEE Mock Test", "Premium weekly mock examination. Demo payment enabled.", "JEE", "paid", 45, 20, 99),
        ("Campus Placement Assessment", "A placement-focused aptitude assessment.", "Placement", "paid", 35, 20, 79),
        ("Technical Skills Examination", "Fundamentals of programming and computing.", "Technical", "paid", 40, 20, 89),
    ]
    for title, desc, cat, typ, duration, count, price in samples:
        ex = Exam(title=title, description=desc, category=cat, exam_type=typ,
                  duration_minutes=duration, total_marks=20, price=price,
                  week_label=week_label(current_week_key()) if typ == "paid" else "")
        db.add(ex); db.flush()
        if typ == "paid":
            ensure_week_questions(db, ex, current_week_key())
            continue
        ensure_free_questions(db, ex)
    db.commit()
