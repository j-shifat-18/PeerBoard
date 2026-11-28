# PeerBoard
### Academic Question & Answer Platform API

PeerBoard is an academic Q&A platform designed to help students collaborate, ask questions, and share knowledge within their academic community.

The platform provides a RESTful API that allows users to create questions, submit answers, manage discussions, and identify accepted answers. It is designed with a structured relational database and a modular backend architecture.

---

## Features

- **User Management:** Create and manage user records.
- **Question Management:** Create, retrieve, update, and delete academic questions.
- **Answer Management:** Submit answers to questions.
- **Accepted Answers:** Identify the most relevant answer to a question.
- **Course-Based Filtering:** Filter questions using course codes.
- **Relational Data Management:** Maintain relationships between users, questions, and answers.
- **Automatic Cleanup:** Delete associated answers when a question is deleted.
- **Interactive API Documentation:** Explore and test endpoints using Swagger UI.

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python 3.13 |
| Backend Framework | FastAPI |
| ORM | SQLModel / SQLAlchemy |
| Database | PostgreSQL 16 |
| Database Driver | psycopg |
| Data Validation | Pydantic |
| ASGI Server | Uvicorn |
| Containerization | Docker & Docker Compose |
| Package Management | uv |

## Project Structure

```text
PeerBoard/
│
├── main.py                 # FastAPI application and API routes
├── models.py               # Database models and schemas
├── database.py             # Database connection and session
│
├── docker-compose.yml      # PostgreSQL container configuration
├── requirements.txt        # Python dependencies
│
├── .env                    # Environment variables
├── .env.example            # Environment variable template
├── .gitignore
│
└── README.md
```

## Getting Started

Follow these instructions to run PeerBoard locally.

### Prerequisites

Make sure you have the following installed:

- Python 3.13
- Docker Desktop
- Git
- uv (Python package manager)

### 1. Clone the Repository

```bash
git clone <repository-url>
cd PeerBoard
```

### 2. Create a Virtual Environment

```bash
uv venv --python 3.13
```

Activate the environment:

**macOS / Linux**

```bash
source .venv/bin/activate
```

**Windows (PowerShell)**

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
uv pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root.

You can copy the example configuration:

```bash
cp .env.example .env
```

Configure your PostgreSQL connection string:

```env
DATABASE_URL=postgresql+psycopg://postgres:password@localhost:5432/peerboard
```

Update the credentials and database name according to your Docker configuration.

### 5. Start PostgreSQL Using Docker

Make sure Docker Desktop is running.

Start the database container:

```bash
docker compose up -d
```

Verify that the container is running:

```bash
docker compose ps
```

To stop the database:

```bash
docker compose down
```

### 6. Run the Application

Start the FastAPI development server:

```bash
fastapi dev main.py
```

The application should now be accessible at:

**API Base URL:** http://127.0.0.1:8000

**Swagger UI:** http://127.0.0.1:8000/docs

**ReDoc:** http://127.0.0.1:8000/redoc

## API Endpoints

The following table summarizes the core endpoints discussed and implemented during development.

### Users

| Method | Endpoint | Description |
|---|---|---|
| POST | `/users` | Create a user |

### Questions

| Method | Endpoint | Description |
|---|---|---|
| POST | `/questions` | Create a question |
| GET | `/questions` | Retrieve questions |
| GET | `/questions/{question_id}` | Retrieve a specific question |
| PUT | `/questions/{question_id}` | Update a question |
| DELETE | `/questions/{question_id}` | Delete a question and its associated answers |

The questions listing endpoint also supports optional course-code filtering.

### Answers

| Method | Endpoint | Description |
|---|---|---|
| POST | `/questions/{question_id}/answers` | Submit an answer to a question |
| GET | `/questions/{question_id}/answers` | Retrieve all answers for a question |
| PUT | `/answers/{answer_id}` | Update an existing answer |
| DELETE | `/answers/{answer_id}` | Delete an answer |
| PATCH | `/questions/{question_id}/accept/{answer_id}` | Mark an answer as accepted |


## Database Models

PeerBoard uses a relational database with three primary entities.

### User

Stores information about platform users.

### Question

Represents an academic question posted by a user. Questions are associated with their authors and can contain answers.

### Answer

Represents a response to a question. Each answer is associated with a question and its author.

The Question model also maintains an accepted-answer reference to identify the selected answer.

## Development

To run the application in development mode:

```bash
fastapi dev main.py
```

To view application logs from Docker:

```bash
docker compose logs -f
```

To stop the PostgreSQL container:

```bash
docker compose down
```

To stop the containers and remove their volumes (including stored database data):

```bash
docker compose down -v
```

**Warning:** The last command permanently removes the database volume and its stored data.

## License

This project is developed for academic and educational purposes.

---

**PeerBoard — Learn Together. Grow Together.**