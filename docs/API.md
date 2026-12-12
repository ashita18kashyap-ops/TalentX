# TalentX API Reference

Base URL: `http://localhost:8000/api/v1`

## Authentication

| Endpoint | Method | Description | Roles |
|----------|--------|-------------|-------|
| `/auth/register` | POST | Register new user | Public |
| `/auth/login` | POST | Login, get JWT tokens | Public |
| `/auth/me` | GET | Get current user | Any |

## Employees

| Endpoint | Method | Description | Roles |
|----------|--------|-------------|-------|
| `/employees/` | GET | List employees (with filters) | Any |
| `/employees/{id}` | GET | Get employee | Any |
| `/employees/{id}` | PUT | Update employee | HR/Admin |
| `/employees/{id}/profile` | GET | Full profile with skills/certs/availability | Any |
| `/employees/departments/list` | GET | Distinct departments | Any |
| `/employees/job-titles/list` | GET | Distinct job titles | Any |

## Skills

| Endpoint | Method | Description | Roles |
|----------|--------|-------------|-------|
| `/skills/` | GET | List canonical skills | Any |
| `/skills/` | POST | Create skill | HR/Admin |
| `/skills/{id}` | PUT | Update skill | HR/Admin |
| `/skills/normalise` | POST | Normalise skill name variants → canonical | Any |
| `/skills/employees/{id}` | GET | Employee's skills | Any |
| `/skills/employees/{id}` | POST | Add skill to employee | Any |
| `/skills/employees/{id}/skills/{es_id}` | PUT | Update employee skill | Any |
| `/skills/employees/{id}/skills/{es_id}/evidence` | POST | Add evidence to skill | Any |
| `/skills/employees/{id}/skills/{es_id}/evidence` | GET | List skill evidence | Any |

## Documents

| Endpoint | Method | Description | Roles |
|----------|--------|-------------|-------|
| `/documents/upload` | POST | Upload PDF/DOCX/TXT | Any |

## AI

| Endpoint | Method | Description | Roles |
|----------|--------|-------------|-------|
| `/ai/extract-skills` | POST | Extract skills from text | Any |
| `/ai/extract-project-requirements` | POST | Extract project requirements from NL | Project Lead+ |

## Projects

| Endpoint | Method | Description | Roles |
|----------|--------|-------------|-------|
| `/projects/` | GET | List projects | Any |
| `/projects/` | POST | Create project | Project Lead+ |
| `/projects/{id}` | GET | Get project with requirements | Any |
| `/projects/{id}` | PUT | Update project | Project Lead+ |
| `/projects/{id}/requirements` | POST | Add requirements | Project Lead+ |

## Matching

| Endpoint | Method | Description | Roles |
|----------|--------|-------------|-------|
| `/matching/run` | POST | Run matching engine for project | Project Lead+ |
| `/matching/results?project_id=` | GET | Get ranked candidates | Any |

## Gap Analysis

| Endpoint | Method | Description | Roles |
|----------|--------|-------------|-------|
| `/gaps/analyze?project_id=` | POST | Train/Move/Hire analysis | Project Lead+ |
| `/gaps/recommendations?project_id=` | GET | Get stored recommendations | Any |

## Availability

| Endpoint | Method | Description | Roles |
|----------|--------|-------------|-------|
| `/availability/` | GET | List availability records | Any |
| `/availability/` | POST | Set availability | Employee+ |
| `/availability/{id}` | PUT | Update availability | Employee+ |

## Assignments (Human Approval)

| Endpoint | Method | Description | Roles |
|----------|--------|-------------|-------|
| `/assignments/` | POST | Request assignment (pending) | Project Lead+ |
| `/assignments/` | GET | List assignments | Any |
| `/assignments/{id}/approve` | PUT | Approve assignment | HR/Admin |
| `/assignments/{id}/reject` | PUT | Reject assignment | HR/Admin |

## Corrections

| Endpoint | Method | Description | Roles |
|----------|--------|-------------|-------|
| `/corrections/` | POST | Request profile correction | Employee+ |
| `/corrections/` | GET | List corrections | Any |
| `/corrections/{id}/approve` | PUT | Approve correction | HR/Admin |
| `/corrections/{id}/reject` | PUT | Reject correction | HR/Admin |

## Dashboard

| Endpoint | Method | Description | Roles |
|----------|--------|-------------|-------|
| `/dashboard/metrics` | GET | KPI metrics | Any |
| `/dashboard/skills-distribution` | GET | Skills distribution chart data | Any |
| `/dashboard/department-analytics` | GET | Department analytics | Any |

## Health

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check (shows AI mode: demo/llm) |

## Role Hierarchy

- `admin` — full access
- `hr` — manage employees, skills, approve assignments/corrections
- `project_lead` — create projects, run matching, request assignments
- `employee` — view profiles, set own availability, request corrections

## Demo Mode

When no `LLM_API_KEY` is configured, the AI endpoints use rule-based extraction. All responses include `is_demo: true`.