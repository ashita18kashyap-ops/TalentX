"""End-to-end verification of the Nimbus Retail demo against a fresh SQLite DB."""
import os
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///./talentx_e2e.db"
os.environ["APP_DEBUG"] = "false"

import asyncio

async def main():
    from app.database import engine, init_db
    from sqlalchemy import text
    await init_db()
    async with engine.connect() as conn:
        tables = (await conn.execute(text("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"))).scalars().all()
    print("TABLES:", len(tables), tables)
    assert len(tables) >= 16, f"expected >=16 tables, got {tables}"

    from app.seed.seed_data import seed
    await seed()

    from httpx import ASGITransport, AsyncClient
    from app.main import app
    transport = ASGITransport(app=app)
    ok = []
    def check(name, cond, extra=""):
        print(("PASS" if cond else "FAIL"), name, extra)
        ok.append(cond)

    async with AsyncClient(transport=transport, base_url="http://test") as c:
        r = await c.get("/health"); check("health", r.status_code == 200 and r.json()["ai_mode"] == "demo", str(r.json()))
        r = await c.post("/api/v1/auth/login", json={"email": "pooja.singh@nimbusretail.com", "password": "password123"})
        check("hr login (seeded)", r.status_code == 200, r.text[:200])
        H = {"Authorization": f"Bearer {r.json()['access_token']}"}

        r = await c.get("/api/v1/employees/", headers=H)
        emps = r.json(); check("list employees == 60", r.status_code == 200 and len(emps) == 60, f"n={len(emps)}")
        priya = next(e for e in emps if e["employee_code"] == "EMP-011")
        check("Priya is Finance Analyst", priya["job_title"] == "Finance Analyst" and priya["department"] == "Finance")

        r = await c.get(f"/api/v1/employees/{priya['id']}/profile", headers=H)
        skills = {s["skill_name"]: s for s in r.json()["skills"]}
        ts = skills.get("Time-Series Forecasting", {})
        check("Priya TS-Forecasting verified lvl5", ts.get("proficiency") == 5 and ts.get("is_verified") is True, str(ts))

        r = await c.post("/api/v1/projects/", json={
            "title": "Demand Forecasting Dashboard",
            "description": "Demand forecasting dashboard for Nimbus Retail",
            "raw_nl_description": "We need a data engineer, a time-series forecasting expert, a frontend developer, and someone with retail domain knowledge.",
            "duration_weeks": 8,
        }, headers=H)
        check("create Nimbus project", r.status_code == 201, r.text[:200])
        pid = r.json()["id"]

        r = await c.post(f"/api/v1/projects/{pid}/requirements", json=[
            {"skill_id": "Data Engineering", "required_proficiency": 5, "min_people": 1, "is_critical": True},
            {"skill_id": "Time-Series Forecasting", "required_proficiency": 5, "min_people": 1, "is_critical": True},
            {"skill_id": "Frontend Development", "required_proficiency": 3, "min_people": 1, "is_critical": True},
            {"skill_id": "Retail Domain Knowledge", "required_proficiency": 3, "min_people": 1, "is_critical": True},
        ], headers=H)
        check("add requirements by skill name", r.status_code == 200 and len(r.json()) == 4, r.text[:200])

        r = await c.post("/api/v1/matching/run", json={"project_id": pid}, headers=H)
        check("matching/run 200", r.status_code == 200, r.text[:300])
        r = await c.get(f"/api/v1/matching/results?project_id={pid}", headers=H)
        results = r.json()
        priya_m = next((m for m in results if m["employee_id"] == priya["id"]), None)
        check("matching results present", len(results) > 0, f"n={len(results)}")
        check("Priya matched w/ TS-Forecasting", bool(priya_m) and "Time-Series Forecasting" in (priya_m["matching_skills"] or []), str(priya_m)[:250])
        check("Priya flagged hidden talent", bool(priya_m) and priya_m["is_hidden_talent"] is True, str(priya_m and priya_m["is_hidden_talent"]))
        if results:
            print("TOP3:", [(m["employee_name"], m["match_score"], m["is_hidden_talent"]) for m in results[:3]])

        r = await c.post(f"/api/v1/gaps/analyze?project_id={pid}", headers=H)
        g = r.json() if r.status_code == 200 else {}
        check("gap analysis buckets", r.status_code == 200 and all(k in g for k in ("train", "move", "hire")), str({k: len(v) for k, v in g.items()} if g else r.text[:200]))

        r = await c.post("/api/v1/assignments/", json={"project_id": pid, "employee_id": priya["id"], "assignment_reason": "Hidden talent: verified TS forecasting"}, headers=H)
        check("assignment created pending", r.status_code == 201 and r.json()["status"] == "pending", r.text[:200])
        aid = r.json()["id"]
        r = await c.put(f"/api/v1/assignments/{aid}/approve", headers=H)
        check("assignment approved by HR", r.status_code == 200 and r.json()["status"] == "approved", r.text[:200])

        r = await c.post("/api/v1/availability/", json={"employee_id": priya["id"], "status": "available"}, headers=H)
        check("availability POST (hr, employee_id)", r.status_code == 201, r.text[:200])

        r = await c.post("/api/v1/employees/", json={
            "employee_code": "EMP-999", "full_name": "Test Person", "job_title": "Analyst",
            "department": "Finance", "hire_date": "2024-01-01",
        }, headers=H)
        check("create employee auto-user", r.status_code == 201, r.text[:200])

        r = await c.post("/api/v1/ai/extract-skills", json={"text": "Python developer with React and SQL experience, advanced level"}, headers=H)
        names = [s["name"] for s in r.json().get("skills", [])] if r.status_code == 200 else []
        check("AI demo extract", r.status_code == 200 and "Python" in names and r.json()["is_demo"] is True, str(names))

        r = await c.post("/api/v1/skills/normalise", json={"skills": ["ReactJS", "React.js", "React"]}, headers=H)
        check("normalise -> React", r.status_code == 200 and all(x["canonical"] == "React" for x in r.json()), r.text[:200])

        r = await c.get("/api/v1/dashboard/metrics", headers=H)
        check("dashboard metrics", r.status_code == 200 and r.json()["total_employees"] >= 60, r.text[:200])

    await engine.dispose()
    print(f"\n{sum(ok)}/{len(ok)} checks passed")
    assert all(ok), "SOME CHECKS FAILED"

if __name__ == "__main__":
    asyncio.run(main())
