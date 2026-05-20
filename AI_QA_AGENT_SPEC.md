# AI QA Agent — Tech Stack & Application Flow

## Project Name
AI-Powered QA Test Case Generator

## Objective
Build an AI-powered QA assistant that:
- accepts UI screenshots
- analyzes UI components using AI Vision
- infers workflows
- generates QA test cases automatically
- exports structured test scenarios

## Recommended Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js |
| Backend API | FastAPI |
| AI Vision Model | GPT-4o |
| LLM | GPT-4o / GPT-4.1 |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| File Storage | Local Storage (initially) |
| Authentication | Clerk (optional initially) |
| Styling | Tailwind CSS |
| Export | CSV / JSON |
| Deployment Frontend | Vercel |
| Deployment Backend | Railway |
| Environment Management | dotenv |
| HTTP Client | Axios |
| State Management | React Context / Zustand |

## Required API Keys

### OpenAI
Used for:
- screenshot understanding
- UI extraction
- workflow detection
- test case generation

Environment Variable:
```env
OPENAI_API_KEY=
```

## Optional API Keys

### Supabase
Used for:
- PostgreSQL database
- storage
- authentication

```env
SUPABASE_URL=
SUPABASE_ANON_KEY=
DATABASE_URL=
```

## Recommended Folder Structure

```text
ai-qa-agent/
│
├── frontend/
│   ├── app/
│   ├── components/
│   ├── services/
│   ├── hooks/
│   ├── utils/
│   └── styles/
│
├── backend/
│   ├── api/
│   ├── services/
│   ├── prompts/
│   ├── models/
│   ├── database/
│   ├── config/
│   └── utils/
│
├── uploads/
├── exports/
├── docs/
└── README.md
```

## Frontend Stack

### Next.js
Responsibilities:
- upload screenshots
- display analysis
- render generated test cases
- export CSV/JSON

### Tailwind CSS
Responsibilities:
- UI styling
- responsive layouts

### Axios
Responsibilities:
- API communication with FastAPI backend

## Backend Stack

### FastAPI
Responsibilities:
- handle uploads
- AI processing endpoints
- test generation APIs
- export APIs

### SQLAlchemy
Responsibilities:
- database ORM
- persistence layer

### PostgreSQL
Responsibilities:
- store screenshots
- store extracted UI components
- store generated test cases
- project history

## AI Stack

### GPT-4o Vision
Responsibilities:
- analyze screenshots
- identify UI components
- understand layouts
- infer workflows

### GPT-4o / GPT-4.1
Responsibilities:
- generate structured QA test cases
- generate edge cases
- generate negative test scenarios
- generate accessibility validations

## File Storage

### Initial Version
Use:
```text
/uploads
```

Store:
- screenshots locally

## Export System

Supported Exports:
- CSV
- JSON

Future:
- XLSX
- Jira integration

## Database Schema

### Screenshots Table

| Column | Type |
|---|---|
| id | UUID |
| image_path | TEXT |
| created_at | TIMESTAMP |

### UI Elements Table

| Column | Type |
|---|---|
| id | UUID |
| screenshot_id | UUID |
| element_type | TEXT |
| label | TEXT |

### Test Cases Table

| Column | Type |
|---|---|
| id | UUID |
| screenshot_id | UUID |
| title | TEXT |
| steps | JSON |
| expected_result | TEXT |
| priority | TEXT |
| created_at | TIMESTAMP |

## Application Flow

### Step 1 — Upload Screenshot
User uploads:
- PNG
- JPG

Frontend sends image to backend.

```text
Frontend
    ↓
POST /upload
```

### Step 2 — Store Screenshot
Backend:
- validates image
- stores file locally
- creates upload record

```text
/uploads
```

Response:
```json
{
  "upload_id": "uuid",
  "image_url": "/uploads/login.png"
}
```

### Step 3 — Vision Analysis
Backend sends image to GPT-4o Vision.

Prompt:
```text
Analyze this UI screenshot.

Identify:
- buttons
- inputs
- dropdowns
- tables
- workflows

Return structured JSON only.
```

### Step 4 — UI Component Extraction
AI returns structured JSON.

Example:
```json
{
  "page_name": "Login Page",
  "elements": [
    {
      "type": "input",
      "label": "Email"
    },
    {
      "type": "input",
      "label": "Password"
    },
    {
      "type": "button",
      "label": "Login"
    }
  ]
}
```

### Step 5 — Workflow Detection
Backend sends extracted UI structure to LLM.

Prompt:
```text
Infer workflows and user actions from this UI structure.
```

AI infers:
- login flow
- validation flow
- navigation flow

### Step 6 — Test Case Generation
Backend sends:
- UI structure
- workflows

to GPT-4o.

Prompt:
```text
Generate:
- functional test cases
- negative test cases
- edge cases
- accessibility checks

Return structured JSON.
```

### Step 7 — Test Case Response
Example:
```json
{
  "test_cases": [
    {
      "title": "Verify successful login",
      "priority": "High",
      "steps": [
        "Enter valid email",
        "Enter valid password",
        "Click Login"
      ],
      "expected_result": "User logs in successfully"
    }
  ]
}
```

### Step 8 — Save Results
Backend stores:
- extracted UI elements
- workflows
- generated test cases

inside PostgreSQL.

### Step 9 — Display Results
Frontend displays:
- UI analysis
- workflows
- generated test cases

### Step 10 — Export
User exports:
- CSV
- JSON

## API Endpoints

### Upload Screenshot
```http
POST /upload
```

Request:
```multipart/form-data
image: file
```

### Analyze Screenshot
```http
POST /analyze
```

Request:
```json
{
  "upload_id": "uuid"
}
```

### Generate Test Cases
```http
POST /generate-testcases
```

Request:
```json
{
  "elements": [],
  "workflows": []
}
```

### Export CSV
```http
GET /export/csv/{id}
```

## AI Processing Pipeline

```text
Screenshot Upload
        ↓
Vision Analysis
        ↓
UI Component Extraction
        ↓
Workflow Detection
        ↓
Test Case Generation
        ↓
Database Storage
        ↓
Frontend Display
        ↓
Export
```

## Example MVP Workflow

```text
Upload Login Screen
        ↓
AI detects:
- Email input
- Password input
- Login button
        ↓
AI infers:
- authentication flow
        ↓
AI generates:
- login validation tests
- invalid password tests
- empty input tests
- accessibility tests
```

## Recommended Initial Features

### Version 1
- screenshot upload
- GPT-4o Vision analysis
- UI extraction JSON
- functional test generation
- CSV export

## Future Features

### RAG Integration
Connect:
- PRDs
- Jira tickets
- bug reports
- requirement docs

### Automation Generation
Generate:
- Playwright scripts
- Selenium scripts

### Regression Detection
Compare:
- old screenshots
- new screenshots

Detect:
- UI changes
- regression risks

## Recommended Environment Variables

```env
OPENAI_API_KEY=

DATABASE_URL=

NEXT_PUBLIC_API_URL=

UPLOAD_DIR=uploads/
```

## Recommended Deployment

### Frontend
Deploy:
- Vercel

### Backend
Deploy:
- Railway

### Database
Use:
- PostgreSQL
- Supabase PostgreSQL

## Initial Development Goal

Build ONLY this flow first:

```text
Upload Screenshot
        ↓
AI Understands UI
        ↓
Generate Test Cases
        ↓
Display Results
```

Do not add:
- RAG
- auth
- automation
- agents
- complex orchestration

until the core workflow works reliably.
