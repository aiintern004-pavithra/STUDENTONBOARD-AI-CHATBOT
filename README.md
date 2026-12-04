
# 🎓 StudentOnboard – AI-Powered Student Onboarding Platform

## 📌 Project Overview

StudentOnboard is an AI-powered student management and onboarding platform designed to simplify the student registration and admission process. It enables students to register, verify their email through OTP authentication, and submit their details for administrator approval.

The platform also integrates an intelligent AI chatbot that helps users understand student registration, approval workflows, courses, and other platform features using Retrieval-Augmented Generation (RAG).

## 🎯 Objectives

- Simplify student registration and onboarding.
- Provide secure email-based OTP verification.
- Enable administrators to approve or reject student registrations.
- Improve communication between students and administrators.
- Provide intelligent assistance through an AI-powered chatbot.
- Retrieve relevant information from project documents using RAG.

## ✨ Key Features

### 1. Student Registration
- Student account registration.
- Email-based OTP verification.
- Registration status management.
- Pending approval workflow.

### 2. Admin Approval
- View pending student registrations.
- Approve or reject student applications.
- Update student registration status.
- Email notifications regarding registration decisions.

### 3. AI Chatbot Integration
- AI-powered conversational assistant.
- Answers questions about StudentOnboard.
- Uses retrieved project documentation to generate relevant responses.
- Supports natural-language queries.
- Provides reference documents for answers.

### 4. Retrieval-Augmented Generation (RAG)
- Document ingestion and processing.
- Text cleaning and chunking.
- Embedding generation using Nomic Embed Text.
- Vector storage using Qdrant.
- Semantic search and retrieval.
- Context-based response generation using Llama 3.2.

## 🧠 AI Architecture

The AI chatbot follows a Retrieval-Augmented Generation architecture.

**Workflow:**

1. User submits a question through the chatbot.
2. The question is converted into an embedding.
3. Qdrant searches for relevant document chunks.
4. Retrieved information is passed to the language model.
5. Llama 3.2 generates a response using the retrieved context.
6. The chatbot displays the answer to the user.

## 🛠️ Technologies Used

| Category | Technologies |
|---|---|
| Frontend | React.js, HTML, CSS, JavaScript |
| Backend | Python, FastAPI |
| Language Model | Ollama, Llama 3.2 |
| Embedding Model | Nomic Embed Text |
| Vector Database | Qdrant |
| AI Architecture | Retrieval-Augmented Generation (RAG) |
| Programming Languages | Python, JavaScript |
| Database Infrastructure | Qdrant, Docker |

## 🏗️ Project Structure

```text
StudentOnboard-main/
│
├── student_onboard/
│   ├── public/
│   ├── src/
│   ├── package.json
│   └── ...
│
├── website-backend/
│   └── AI-Integration/
│       ├── app/
│       │   ├── main.py
│       │   ├── models/
│       │   ├── routers/
│       │   └── services/
│       └── ...
│
├── Docs/
│   ├── Student_Onboarding_App_SRS.pdf
│   ├── UAT_Feedback_Enhancements.pdf
│   └── ...
│
└── README.md
```

## ⚙️ System Requirements

- Python 3.10 or later.
- Node.js and npm.
- Docker Desktop.
- Ollama.
- Qdrant.
- Git.

## 🚀 Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd StudentOnboard-main
```

### 2. Install Frontend Dependencies

```powershell
cd student_onboard
npm install
```

### 3. Install and Configure Ollama Models

Install Ollama and download the required models:

```powershell
ollama pull llama3.2:latest
ollama pull nomic-embed-text:latest
```

Start Ollama:

```powershell
ollama serve
```

### 4. Start Qdrant

Start Docker Desktop and run:

```powershell
docker start qdrant
```

Qdrant dashboard:

http://localhost:6333/dashboard

### 5. Start the AI Backend

Open a new terminal:

```powershell
cd website-backend\AI-Integration
```

Activate the existing Python virtual environment or create one if required.

```powershell
python -m pip install -r requirements.txt
```

Start the FastAPI server:

```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload
```

Backend URL:

http://127.0.0.1:8001

API documentation:

http://127.0.0.1:8001/docs

### 6. Start the Frontend

Open another terminal:

```powershell
cd student_onboard
npm start
```

The React application runs at:

http://localhost:3000

## 🔗 Service URLs

| Service | URL |
|---|---|
| Frontend | http://localhost:3000 |
| FastAPI Backend | http://127.0.0.1:8001 |
| API Documentation | http://127.0.0.1:8001/docs |
| Qdrant Dashboard | http://localhost:6333/dashboard |
| Ollama API | http://localhost:11434 |

## 🧪 AI Chatbot Testing

Example questions:

- Explain the student registration process.
- How does admin approval work?
- What happens when a student verifies their OTP?
- Explain the difference between AI, Machine Learning, and Deep Learning.
- What is Retrieval-Augmented Generation?
- What are embeddings and vector databases?

## 📊 AI Integration Components

| Component | Purpose |
|---|---|
| Llama 3.2 | Generates chatbot responses |
| Nomic Embed Text | Converts text into embeddings |
| Qdrant | Stores and retrieves document vectors |
| FastAPI | Provides chatbot REST API |
| RAG | Connects retrieved knowledge with AI generation |
| React | Provides the chatbot user interface |

## 🔮 Future Enhancements

- Improve chatbot response accuracy.
- Expand the knowledge base with additional documents.
- Add multilingual chatbot support.
- Improve student and administrator dashboards.
- Implement advanced analytics and reporting.
- Enhance authentication and API security.
- Deploy the application to a cloud environment.

## 👩‍💻 Project Information

**Project Name:** StudentOnboard

**Project Type:** AI-Powered Student Management and Onboarding Platform

**AI Technology:** Retrieval-Augmented Generation (RAG)

**Language Model:** Llama 3.2

**Embedding Model:** Nomic Embed Text

**Vector Database:** Qdrant

## 📄 License

This project is developed for educational and project purposes. Add an appropriate open-source license if you intend to distribute it publicly.
