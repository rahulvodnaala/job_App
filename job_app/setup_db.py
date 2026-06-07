"""
setup_db.py — Run once to create and populate the database.
Usage: python setup_db.py
"""
import sqlite3, os, hashlib

DB_PATH = os.path.join(os.path.dirname(__file__), "jobs.db")

# ── Dummy job data ────────────────────────────────────────────
JOBS = [
    ("Machine Learning Engineer", "NeuralSoft", "Hyderabad", "Full-time", "2-4 Years", "₹12-18 LPA",
     "Build and deploy ML models for production systems. Work with data pipelines and model serving.",
     "Python, Machine Learning, scikit-learn, TensorFlow, PyTorch, NumPy, Pandas, Docker, REST API, Git"),

    ("Data Scientist", "Analytics Vista", "Mumbai", "Full-time", "1-3 Years", "₹8-14 LPA",
     "Analyse datasets, build predictive models, and create dashboards for business stakeholders.",
     "Python, Data Science, SQL, Pandas, NumPy, Matplotlib, Tableau, Machine Learning, Statistics"),

    ("NLP Engineer", "LinguaTech", "Remote", "Full-time", "2-4 Years", "₹13-20 LPA",
     "Build NLP models for text classification, sentiment analysis, and named entity recognition.",
     "Python, NLP, HuggingFace, BERT, Transformers, NLTK, spaCy, scikit-learn, TF-IDF, Machine Learning"),

    ("Backend Python Developer", "ServerLogic", "Remote", "Full-time", "2-4 Years", "₹9-15 LPA",
     "Develop scalable Python backend services using Django and FastAPI. Design REST APIs.",
     "Python, Django, FastAPI, Flask, REST API, SQL, PostgreSQL, Docker, Git, Linux, Redis"),

    ("Full Stack Developer", "WebCraft", "Delhi", "Full-time", "1-3 Years", "₹6-11 LPA",
     "Build end-to-end web apps using React and Node.js. Integrate APIs and deploy on cloud.",
     "JavaScript, React, Node.js, HTML, CSS, SQL, MongoDB, Git, REST API, TypeScript"),

    ("Data Engineer", "DataFlow", "Hyderabad", "Full-time", "2-5 Years", "₹12-20 LPA",
     "Design data pipelines using Apache Spark and Kafka. Build data warehouse architectures.",
     "Python, SQL, Apache Spark, Kafka, Airflow, ETL, AWS, GCP, PySpark, Data Pipeline"),

    ("DevOps Engineer", "CloudNative", "Pune", "Full-time", "3-5 Years", "₹14-24 LPA",
     "Manage CI/CD pipelines, containerised workloads, and cloud infrastructure with Terraform.",
     "DevOps, Docker, Kubernetes, CI/CD, Jenkins, Terraform, AWS, Linux, Bash, Python, Git"),

    ("Frontend Developer", "UX Innovators", "Bengaluru", "Full-time", "1-2 Years", "₹5-9 LPA",
     "Build responsive UIs using React. Collaborate with designers to implement design systems.",
     "JavaScript, React, HTML5, CSS3, TypeScript, Figma, Git, REST API, Tailwind CSS"),

    ("Computer Vision Engineer", "PixelBrain AI", "Pune", "Full-time", "2-5 Years", "₹14-22 LPA",
     "Develop real-time object detection and image segmentation solutions using deep learning.",
     "Python, Computer Vision, OpenCV, YOLO, CNN, TensorFlow, PyTorch, Image Processing, Deep Learning"),

    ("Software Development Engineer", "TechCore", "Bengaluru", "Full-time", "1-3 Years", "₹7-13 LPA",
     "Develop features for a large SaaS platform. Participate in code reviews and system design.",
     "Python, Java, Data Structures, Algorithms, OOP, SQL, Git, REST API, Agile, Linux"),

    ("AI Research Scientist", "DeepLogic Labs", "Bengaluru", "Full-time", "4-7 Years", "₹25-45 LPA",
     "Conduct research in deep learning and generative AI. Publish papers and productionise prototypes.",
     "Python, Research, Deep Learning, Reinforcement Learning, LLM, PyTorch, CUDA, NLP, Statistics"),

    ("Business Intelligence Analyst", "Insight Corp", "Chennai", "Full-time", "2-4 Years", "₹7-12 LPA",
     "Design BI dashboards. Write SQL queries and automate reporting pipelines for stakeholders.",
     "SQL, Power BI, Tableau, Excel, Data Analysis, ETL, Business Intelligence, Python, Reporting"),

    ("Android Developer", "AppVentures", "Bengaluru", "Full-time", "1-3 Years", "₹6-11 LPA",
     "Build Android apps using Kotlin and Jetpack Compose. Integrate REST APIs and publish to Play Store.",
     "Android, Kotlin, Java, Jetpack Compose, REST API, SQLite, MVVM, Git, Firebase, Material Design"),

    ("Cybersecurity Analyst", "SecureNet", "Delhi", "Full-time", "2-4 Years", "₹10-18 LPA",
     "Monitor networks, conduct penetration testing, and implement security policies.",
     "Cybersecurity, Network Security, Penetration Testing, Python, Linux, Kali Linux, OWASP, ISO 27001"),

    ("Cloud Solutions Architect", "SkyArch", "Mumbai", "Full-time", "5-8 Years", "₹28-50 LPA",
     "Design enterprise cloud architectures. Lead cloud migrations and conduct architecture reviews.",
     "AWS, Azure, GCP, Cloud Architecture, Terraform, Kubernetes, Docker, Security, Networking, Python"),
]

# ── Demo users ────────────────────────────────────────────────
def hash_pw(password):
    return hashlib.sha256(password.encode()).hexdigest()

USERS = [
    ("Alex Johnson", "seeker@demo.com",  hash_pw("seeker123"),  "seeker",   "Aspiring ML Engineer"),
    ("Admin User",   "admin@demo.com",   hash_pw("admin123"),   "employer", "Hiring Manager @ TechCorp"),
]


def setup():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # Create tables
    c.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            name          TEXT    NOT NULL,
            email         TEXT    UNIQUE NOT NULL,
            password_hash TEXT    NOT NULL,
            role          TEXT    NOT NULL DEFAULT 'seeker',
            headline      TEXT    DEFAULT '',
            created_at    TEXT    DEFAULT (DATE('now'))
        );

        CREATE TABLE IF NOT EXISTS jobs (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            title       TEXT NOT NULL,
            company     TEXT NOT NULL,
            location    TEXT NOT NULL,
            job_type    TEXT NOT NULL,
            experience  TEXT NOT NULL,
            salary      TEXT NOT NULL,
            description TEXT NOT NULL,
            skills      TEXT NOT NULL,
            posted_on   TEXT DEFAULT (DATE('now'))
        );

        CREATE TABLE IF NOT EXISTS applications (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id    INTEGER NOT NULL,
            job_id     INTEGER NOT NULL,
            applied_at TEXT DEFAULT (DATETIME('now')),
            UNIQUE(user_id, job_id)
        );
    """)

    # Seed jobs only if empty
    if c.execute("SELECT COUNT(*) FROM jobs").fetchone()[0] == 0:
        c.executemany(
            "INSERT INTO jobs (title,company,location,job_type,experience,salary,description,skills) VALUES (?,?,?,?,?,?,?,?)",
            JOBS
        )
        print(f"✓ Inserted {len(JOBS)} jobs")

    # Seed demo users only if empty
    if c.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
        c.executemany(
            "INSERT INTO users (name,email,password_hash,role,headline) VALUES (?,?,?,?,?)",
            USERS
        )
        print(f"✓ Inserted {len(USERS)} demo users")

    conn.commit()
    conn.close()
    print("✓ Database ready at", DB_PATH)


if __name__ == "__main__":
    setup()
