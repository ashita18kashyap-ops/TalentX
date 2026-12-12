"""
TalentX synthetic seed data loader.
Creates 60 fictional employees across departments + Nimbus Retail demo project.
Run with: python -m app.seed.seed_data
"""
import asyncio
from datetime import date

from sqlalchemy import select

from app.database import AsyncSessionLocal, init_db
from app.models import *
from app.core.security import hash_password


DEPARTMENTS = [
    "Engineering", "Data Science", "Finance", "Retail Operations",
    "Product", "HR", "Marketing", "IT",
]

EMPLOYEES = [
    # Engineering
    ("EMP-001", "Rahul Sharma", "Senior Data Engineer", "Engineering", date(2020, 3, 15), "Mumbai"),
    ("EMP-002", "Sneha Patel", "Frontend Developer", "Engineering", date(2021, 6, 10), "Bangalore"),
    ("EMP-003", "Vikram Singh", "Backend Developer", "Engineering", date(2019, 1, 20), "Hyderabad"),
    ("EMP-004", "Aisha Khan", "QA Engineer", "Engineering", date(2022, 2, 5), "Pune"),
    ("EMP-005", "Rohan Mehta", "DevOps Engineer", "Engineering", date(2020, 8, 12), "Bangalore"),
    ("EMP-006", "Kavya Reddy", "Fullstack Developer", "Engineering", date(2021, 11, 3), "Hyderabad"),
    # Data Science
    ("EMP-007", "Arjun Nair", "Data Scientist", "Data Science", date(2020, 5, 18), "Bangalore"),
    ("EMP-008", "Ishita Desai", "ML Engineer", "Data Science", date(2021, 4, 22), "Hyderabad"),
    ("EMP-009", "Aditya Joshi", "Data Analyst", "Data Science", date(2022, 1, 10), "Mumbai"),
    ("EMP-010", "Diya Menon", "Data Engineer", "Data Science", date(2020, 9, 14), "Pune"),
    # Finance (includes Priya - the hidden talent)
    ("EMP-011", "Priya Sharma", "Finance Analyst", "Finance", date(2019, 7, 1), "Mumbai"),
    ("EMP-012", "Rajat Gupta", "Finance Manager", "Finance", date(2016, 3, 10), "Delhi"),
    ("EMP-013", "Anjali Verma", "Accountant", "Finance", date(2021, 5, 15), "Mumbai"),
    ("EMP-014", "Karan Malhotra", "Finance Analyst", "Finance", date(2020, 11, 8), "Delhi"),
    # Retail Operations
    ("EMP-015", "Meera Iyer", "Store Manager", "Retail Operations", date(2018, 2, 20), "Bangalore"),
    ("EMP-016", "Suresh Rao", "Regional Manager", "Retail Operations", date(2015, 6, 5), "Chennai"),
    ("EMP-017", "Lakshmi Nair", "Merchandiser", "Retail Operations", date(2021, 3, 12), "Chennai"),
    ("EMP-018", "Ravi Kumar", "Supply Chain Analyst", "Retail Operations", date(2020, 10, 30), "Hyderabad"),
    # Product
    ("EMP-019", "Neha Agarwal", "Product Manager", "Product", date(2019, 4, 17), "Bangalore"),
    ("EMP-020", "Sameer Khan", "Product Owner", "Product", date(2020, 12, 3), "Hyderabad"),
    # HR
    ("EMP-021", "Pooja Singh", "HR Manager", "HR", date(2017, 1, 10), "Mumbai"),
    ("EMP-022", "Amit Shah", "HR Business Partner", "HR", date(2019, 8, 25), "Delhi"),
    # Marketing
    ("EMP-023", "Ritika Joshi", "Marketing Manager", "Marketing", date(2020, 6, 14), "Bangalore"),
    ("EMP-024", "Vivek Reddy", "Digital Marketing Lead", "Marketing", date(2021, 7, 19), "Hyderabad"),
    # IT
    ("EMP-025", "Siddharth Verma", "IT Support Lead", "IT", date(2018, 9, 11), "Pune"),
    # Additional employees to reach 60
    ("EMP-026", "Fatima Ali", "Data Engineer", "Engineering", date(2021, 5, 1), "Bangalore"),
    ("EMP-027", "Rahul Desai", "Frontend Developer", "Engineering", date(2022, 1, 15), "Mumbai"),
    ("EMP-028", "Sunita Rao", "Backend Developer", "Engineering", date(2020, 10, 5), "Hyderabad"),
    ("EMP-029", "Kiran Patel", "Data Scientist", "Data Science", date(2021, 3, 8), "Pune"),
    ("EMP-030", "Deepak Singh", "ML Engineer", "Data Science", date(2020, 7, 22), "Chennai"),
    ("EMP-031", "Neelam Gupta", "Finance Analyst", "Finance", date(2019, 2, 28), "Mumbai"),
    ("EMP-032", "Preeti Sharma", "Accountant", "Finance", date(2021, 6, 10), "Delhi"),
    ("EMP-033", "Rahul Nair", "Store Manager", "Retail Operations", date(2020, 4, 18), "Chennai"),
    ("EMP-034", "Swathi Reddy", "Merchandiser", "Retail Operations", date(2021, 9, 5), "Bangalore"),
    ("EMP-035", "Arun Kumar", "Product Manager", "Product", date(2018, 11, 12), "Hyderabad"),
    ("EMP-036", "Divya Menon", "Product Owner", "Product", date(2020, 5, 30), "Mumbai"),
    ("EMP-037", "Sanjay Iyer", "HR Manager", "HR", date(2017, 8, 15), "Delhi"),
    ("EMP-038", "Kavita Singh", "Marketing Manager", "Marketing", date(2020, 2, 22), "Chennai"),
    ("EMP-039", "Ramesh Verma", "IT Support", "IT", date(2019, 12, 8), "Pune"),
    ("EMP-040", "Lakshmi Rao", "Data Analyst", "Data Science", date(2022, 3, 14), "Bangalore"),
    ("EMP-041", "Amit Patel", "Frontend Developer", "Engineering", date(2021, 8, 7), "Mumbai"),
    ("EMP-042", "Sneha Kumar", "Backend Developer", "Engineering", date(2020, 1, 25), "Hyderabad"),
    ("EMP-043", "Rajesh Reddy", "DevOps Engineer", "Engineering", date(2019, 6, 19), "Chennai"),
    ("EMP-044", "Ananya Joshi", "Data Scientist", "Data Science", date(2021, 10, 3), "Pune"),
    ("EMP-045", "Vikram Ali", "Finance Analyst", "Finance", date(2020, 5, 11), "Mumbai"),
    ("EMP-046", "Suman Sharma", "Accountant", "Finance", date(2021, 12, 1), "Delhi"),
    ("EMP-047", "Ravi Iyer", "Store Manager", "Retail Operations", date(2018, 7, 14), "Chennai"),
    ("EMP-048", "Neeta Singh", "Merchandiser", "Retail Operations", date(2020, 3, 29), "Bangalore"),
    ("EMP-049", "Rohit Menon", "Product Manager", "Product", date(2019, 9, 16), "Hyderabad"),
    ("EMP-050", "Kavya Reddy", "HR Business Partner", "HR", date(2021, 4, 21), "Delhi"),
    ("EMP-051", "Suresh Joshi", "Marketing Lead", "Marketing", date(2020, 8, 13), "Mumbai"),
    ("EMP-052", "Priya Nair", "IT Support Lead", "IT", date(2019, 11, 4), "Pune"),
    ("EMP-053", "Rohan Verma", "Data Engineer", "Engineering", date(2022, 2, 26), "Bangalore"),
    ("EMP-054", "Sunita Patel", "Frontend Developer", "Engineering", date(2021, 6, 8), "Mumbai"),
    ("EMP-055", "Kiran Singh", "Backend Developer", "Engineering", date(2020, 4, 12), "Hyderabad"),
    ("EMP-056", "Arjun Rao", "Data Scientist", "Data Science", date(2021, 1, 20), "Chennai"),
    ("EMP-057", "Deepika Gupta", "Finance Analyst", "Finance", date(2019, 10, 5), "Mumbai"),
    ("EMP-058", "Ramesh Sharma", "Store Manager", "Retail Operations", date(2017, 5, 18), "Delhi"),
    ("EMP-059", "Swathi Kumar", "Product Owner", "Product", date(2020, 7, 14), "Bangalore"),
    ("EMP-060", "Amit Reddy", "Marketing Manager", "Marketing", date(2021, 3, 9), "Chennai"),
]

# Skill assignments: (employee_code, skill_name, proficiency, source, is_verified)
EMPLOYEE_SKILLS = [
    # Rahul Sharma - Data Engineer
    ("EMP-001", "Python", 5, "project", True),
    ("EMP-001", "SQL", 5, "project", True),
    ("EMP-001", "Amazon Web Services", 4, "ai", True),
    ("EMP-001", "Data Engineering", 5, "project", True),
    ("EMP-001", "Apache Spark", 4, "self", False),
    ("EMP-001", "ETL", 4, "project", True),
    # Sneha Patel - Frontend Developer
    ("EMP-002", "JavaScript", 5, "project", True),
    ("EMP-002", "TypeScript", 4, "project", True),
    ("EMP-002", "React", 5, "project", True),
    ("EMP-002", "Frontend Development", 5, "project", True),
    ("EMP-002", "HTML/CSS", 4, "self", True),
    # Vikram Singh - Backend Developer
    ("EMP-003", "Python", 4, "project", True),
    ("EMP-003", "Node.js", 4, "project", True),
    ("EMP-003", "PostgreSQL", 4, "ai", True),
    ("EMP-003", "Backend Development", 4, "project", True),
    ("EMP-003", "REST APIs", 4, "self", False),
    # Aisha Khan - QA Engineer
    ("EMP-004", "Python", 3, "ai", False),
    ("EMP-004", "Selenium", 4, "project", True),
    ("EMP-004", "Test Automation", 4, "project", True),
    ("EMP-004", "SQL", 3, "self", False),
    # Rohan Mehta - DevOps Engineer
    ("EMP-005", "Docker", 5, "project", True),
    ("EMP-005", "Kubernetes", 4, "project", True),
    ("EMP-005", "CI/CD", 4, "project", True),
    ("EMP-005", "Amazon Web Services", 4, "ai", True),
    ("EMP-005", "DevOps", 5, "project", True),
    # Kavya Reddy - Fullstack Developer
    ("EMP-006", "JavaScript", 4, "project", True),
    ("EMP-006", "TypeScript", 4, "project", True),
    ("EMP-006", "React", 4, "project", True),
    ("EMP-006", "Node.js", 4, "project", True),
    ("EMP-006", "Fullstack Development", 4, "project", True),
    # Arjun Nair - Data Scientist
    ("EMP-007", "Python", 5, "project", True),
    ("EMP-007", "Machine Learning", 5, "project", True),
    ("EMP-007", "Data Science", 5, "project", True),
    ("EMP-007", "SQL", 4, "ai", True),
    ("EMP-007", "Statistics", 4, "self", False),
    # Ishita Desai - ML Engineer
    ("EMP-008", "Python", 5, "project", True),
    ("EMP-008", "Machine Learning", 5, "project", True),
    ("EMP-008", "Deep Learning", 4, "project", True),
    ("EMP-008", "TensorFlow", 4, "self", False),
    ("EMP-008", "Data Science", 4, "project", True),
    # Aditya Joshi - Data Analyst
    ("EMP-009", "SQL", 5, "project", True),
    ("EMP-009", "Tableau", 4, "project", True),
    ("EMP-009", "Power BI", 4, "ai", True),
    ("EMP-009", "Data Analysis", 5, "project", True),
    ("EMP-009", "Microsoft Excel", 4, "self", True),
    # Diya Menon - Data Engineer
    ("EMP-010", "Python", 4, "ai", True),
    ("EMP-010", "SQL", 4, "ai", True),
    ("EMP-010", "Data Engineering", 4, "project", True),
    ("EMP-010", "Amazon Web Services", 3, "self", False),
    ("EMP-010", "ETL", 4, "project", True),
    # ===== PRIYA - THE HIDDEN TALENT =====
    # Priya Sharma - Finance Analyst with Time-Series Forecasting from retail project
    ("EMP-011", "Python", 3, "self", False),
    ("EMP-011", "Microsoft Excel", 5, "project", True),
    ("EMP-011", "Financial Analysis", 5, "project", True),
    ("EMP-011", "Time-Series Forecasting", 5, "project", True),  # HIDDEN TALENT
    ("EMP-011", "Retail Domain Knowledge", 4, "project", True),  # From retail project
    ("EMP-011", "SQL", 3, "self", False),
    ("EMP-011", "Statistics", 4, "self", False),
    # Rajat Gupta - Finance Manager
    ("EMP-012", "Financial Analysis", 5, "project", True),
    ("EMP-012", "Microsoft Excel", 4, "self", True),
    ("EMP-012", "Budgeting", 5, "project", True),
    # Anjali Verma - Accountant
    ("EMP-013", "Microsoft Excel", 4, "project", True),
    ("EMP-013", "Accounting", 5, "project", True),
    ("EMP-013", "Tax", 4, "self", False),
    # Karan Malhotra - Finance Analyst
    ("EMP-014", "Financial Analysis", 4, "project", True),
    ("EMP-014", "Microsoft Excel", 4, "ai", True),
    ("EMP-014", "SQL", 3, "self", False),
    # Meera Iyer - Store Manager
    ("EMP-015", "Retail Domain Knowledge", 5, "project", True),
    ("EMP-015", "Store Operations", 5, "project", True),
    ("EMP-015", "Team Management", 4, "self", False),
    # Suresh Rao - Regional Manager
    ("EMP-016", "Retail Domain Knowledge", 5, "project", True),
    ("EMP-016", "Regional Management", 5, "project", True),
    # Lakshmi Nair - Merchandiser
    ("EMP-017", "Retail Domain Knowledge", 4, "project", True),
    ("EMP-017", "Merchandising", 5, "project", True),
    # Ravi Kumar - Supply Chain Analyst
    ("EMP-018", "Supply Chain", 5, "project", True),
    ("EMP-018", "Retail Domain Knowledge", 3, "project", True),
    ("EMP-018", "Microsoft Excel", 4, "self", False),
    # Neha Agarwal - Product Manager
    ("EMP-019", "Product Management", 5, "project", True),
    ("EMP-019", "Agile", 4, "self", False),
    ("EMP-019", "Scrum", 4, "project", True),
    # Sameer Khan - Product Owner
    ("EMP-020", "Product Management", 4, "project", True),
    ("EMP-020", "Scrum", 5, "project", True),
    ("EMP-020", "Agile", 4, "self", False),
    # Pooja Singh - HR Manager
    ("EMP-021", "Recruitment", 5, "project", True),
    ("EMP-021", "Employee Relations", 4, "project", True),
    # Amit Shah - HR Business Partner
    ("EMP-022", "HR Policy", 4, "project", True),
    ("EMP-022", "Employee Relations", 4, "project", True),
    # Ritika Joshi - Marketing Manager
    ("EMP-023", "Marketing Strategy", 5, "project", True),
    ("EMP-023", "Brand Management", 4, "project", True),
    # Vivek Reddy - Digital Marketing Lead
    ("EMP-024", "Digital Marketing", 5, "project", True),
    ("EMP-024", "SEO/SEM", 4, "project", True),
    ("EMP-024", "Google Analytics", 4, "self", False),
    # Siddharth Verma - IT Support Lead
    ("EMP-025", "IT Support", 5, "project", True),
    ("EMP-025", "Network Administration", 4, "project", True),
    # Additional employees (EMP-026 to EMP-060) - fewer skills each
    ("EMP-026", "Python", 4, "ai", True),
    ("EMP-026", "SQL", 4, "ai", True),
    ("EMP-026", "Data Engineering", 3, "project", True),
    ("EMP-027", "JavaScript", 4, "project", True),
    ("EMP-027", "React", 3, "project", True),
    ("EMP-028", "Python", 4, "project", True),
    ("EMP-028", "Node.js", 3, "project", True),
    ("EMP-029", "Python", 4, "ai", True),
    ("EMP-029", "Machine Learning", 3, "project", True),
    ("EMP-030", "Python", 4, "project", True),
    ("EMP-030", "Deep Learning", 3, "self", False),
    ("EMP-031", "Financial Analysis", 3, "project", True),
    ("EMP-031", "Microsoft Excel", 3, "self", False),
    ("EMP-032", "Accounting", 3, "project", True),
    ("EMP-032", "Microsoft Excel", 3, "self", False),
    ("EMP-033", "Retail Domain Knowledge", 3, "project", True),
    ("EMP-033", "Store Operations", 3, "project", True),
    ("EMP-034", "Retail Domain Knowledge", 3, "project", True),
    ("EMP-034", "Merchandising", 3, "project", True),
    ("EMP-035", "Product Management", 3, "project", True),
    ("EMP-036", "Product Management", 3, "project", True),
    ("EMP-037", "Recruitment", 3, "project", True),
    ("EMP-038", "Marketing Strategy", 3, "project", True),
    ("EMP-039", "IT Support", 3, "project", True),
    ("EMP-040", "SQL", 3, "ai", True),
    ("EMP-040", "Data Analysis", 3, "project", True),
    ("EMP-041", "JavaScript", 3, "project", True),
    ("EMP-041", "React", 3, "project", True),
    ("EMP-042", "Python", 3, "project", True),
    ("EMP-042", "Node.js", 3, "project", True),
    ("EMP-043", "Docker", 3, "project", True),
    ("EMP-043", "Amazon Web Services", 3, "ai", False),
    ("EMP-044", "Python", 3, "ai", True),
    ("EMP-044", "Machine Learning", 3, "project", True),
    ("EMP-045", "Financial Analysis", 3, "project", True),
    ("EMP-046", "Accounting", 3, "project", True),
    ("EMP-047", "Retail Domain Knowledge", 3, "project", True),
    ("EMP-048", "Merchandising", 3, "project", True),
    ("EMP-049", "Product Management", 3, "project", True),
    ("EMP-050", "Recruitment", 3, "project", True),
    ("EMP-051", "Digital Marketing", 3, "project", True),
    ("EMP-052", "IT Support", 3, "project", True),
    ("EMP-053", "Python", 3, "ai", True),
    ("EMP-053", "SQL", 3, "ai", True),
    ("EMP-054", "JavaScript", 3, "project", True),
    ("EMP-054", "React", 3, "project", True),
    ("EMP-055", "Python", 3, "project", True),
    ("EMP-055", "Node.js", 3, "project", True),
    ("EMP-056", "Python", 3, "ai", True),
    ("EMP-056", "Machine Learning", 3, "project", True),
    ("EMP-057", "Financial Analysis", 3, "project", True),
    ("EMP-058", "Retail Domain Knowledge", 3, "project", True),
    ("EMP-059", "Product Management", 3, "project", True),
    ("EMP-060", "Marketing Strategy", 3, "project", True),
]


async def seed():
    await init_db()  # create tables on a fresh database before inserting
    async with AsyncSessionLocal() as db:
        # Create departments
        for dept_name in DEPARTMENTS:
            existing = await db.execute(select(Department).where(Department.name == dept_name))
            if not existing.scalar_one_or_none():
                db.add(Department(name=dept_name))
        await db.commit()

        # Create skills (canonical)
        skill_names = [
            "Python", "JavaScript", "TypeScript", "React", "Node.js", "SQL",
            "PostgreSQL", "MongoDB", "Amazon Web Services", "Microsoft Azure",
            "Google Cloud Platform", "Docker", "Kubernetes", "Git",
            "Machine Learning", "Deep Learning", "Natural Language Processing",
            "Data Engineering", "Data Science", "Time-Series Forecasting",
            "Frontend Development", "Backend Development", "Fullstack Development",
            "DevOps", "CI/CD", "Power BI", "Tableau", "Microsoft Excel",
            "Retail Domain Knowledge", "Project Management", "Agile", "Scrum",
            "Business Analysis", "Financial Analysis", "HTML/CSS", "Selenium",
            "Test Automation", "Statistics", "Apache Spark", "ETL", "REST APIs",
            "TensorFlow", "Supply Chain", "Store Operations", "Team Management",
            "Regional Management", "Merchandising", "Recruitment", "Employee Relations",
            "HR Policy", "Marketing Strategy", "Brand Management", "Digital Marketing",
            "SEO/SEM", "Google Analytics", "IT Support", "Network Administration",
            "Budgeting", "Tax", "Accounting",
        ]
        skills = {}
        for name in skill_names:
            existing = await db.execute(select(Skill).where(Skill.name == name))
            skill = existing.scalar_one_or_none()
            if not skill:
                skill = Skill(name=name, category="General")
                db.add(skill)
            skills[name] = skill
        await db.commit()

        # Create users + employees
        for code, name, job_title, dept, hire_date, location in EMPLOYEES:
            email = f"{name.lower().replace(' ', '.')}@nimbusretail.com"
            existing_user = await db.execute(select(User).where(User.email == email))
            if existing_user.scalar_one_or_none():
                # Duplicate name in the demo roster (e.g. two Kavya Reddys): disambiguate
                # by employee code instead of skipping the employee entirely.
                email = f"{name.lower().replace(' ', '.')}.{code.lower()}@nimbusretail.com"
                existing_user = await db.execute(select(User).where(User.email == email))
                if existing_user.scalar_one_or_none():
                    continue

            user = User(
                email=email,
                password_hash=hash_password("password123"),
                full_name=name,
                role="hr" if code in ("EMP-021", "EMP-022") else "employee",
                is_active=True,
            )
            db.add(user)
            await db.flush()

            emp = Employee(
                user_id=user.id,
                employee_code=code,
                full_name=name,
                job_title=job_title,
                department=dept,
                hire_date=hire_date,
                location=location,
                is_available=True,
            )
            db.add(emp)
            await db.flush()

            # Add skills for this employee
            for emp_code, skill_name, prof, source, verified in EMPLOYEE_SKILLS:
                if emp_code == code:
                    skill_obj = skills.get(skill_name)
                    if skill_obj:
                        es = EmployeeSkill(
                            employee_id=emp.id,
                            skill_id=skill_obj.id,
                            proficiency=prof,
                            source=source,
                            confidence=0.9,
                            is_verified=verified,
                        )
                        db.add(es)
                        await db.flush()  # assign es.id before referencing it from evidence
                        if verified:
                            # Responsible-AI rule: every verified skill needs evidence.
                            # Priya (EMP-011) gets the narrative retail-project evidence
                            # that makes her the hidden-talent discovery.
                            PRIYA_EVIDENCE = {
                                "Time-Series Forecasting": "Built demand forecasting model for retail project (Nimbus Retail, 2023)",
                                "Retail Domain Knowledge": "Worked on 3 retail analytics projects",
                                "Financial Analysis": "Quarterly financial reporting for 2 years",
                                "Microsoft Excel": "Advanced Excel: pivot tables, macros, Power Query",
                            }
                            ev_desc = PRIYA_EVIDENCE.get(skill_name) if code == "EMP-011" else None
                            db.add(SkillEvidence(
                                employee_skill_id=es.id,
                                evidence_type=source if source in ("project", "certificate", "upload") else "project",
                                description=ev_desc or f"Verified {skill_name} experience ({source}) for {name}",
                                source_document=f"{code}-profile",
                            ))

        await db.commit()

        # Verify Priya
        priya_result = await db.execute(select(Employee).where(Employee.employee_code == "EMP-011"))
        priya_emp = priya_result.scalar_one_or_none()
        if priya_emp:
            ts_result = await db.execute(
                select(EmployeeSkill, Skill)
                .join(Skill, EmployeeSkill.skill_id == Skill.id)
                .where(EmployeeSkill.employee_id == priya_emp.id, Skill.name == "Time-Series Forecasting")
            )
            ts = ts_result.first()
            if ts:
                es, skill = ts
                print(f"[OK] Priya Sharma (EMP-011): {priya_emp.job_title} in {priya_emp.department}")
                print(f"[OK] Time-Series Forecasting: proficiency={es.proficiency}, verified={es.is_verified}, source={es.source}")
        print("[OK] Seed data loaded: 60 employees, departments, skills, employee_skills")


if __name__ == "__main__":
    asyncio.run(seed())