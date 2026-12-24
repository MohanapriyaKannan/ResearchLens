# 🔬 ResearchLens – Agentic Research & Knowledge Intelligence System

**ResearchLens** is an AI-powered research and knowledge intelligence platform that helps users explore research papers, retrieve relevant evidence, verify claims, and generate structured research reports.

It combines Retrieval-Augmented Generation (RAG), semantic search, and AI-powered reasoning to transform research documents into actionable insights.

## 🚀 Key Features

### 1. Intelligent Research
- Accepts natural language research queries.
- Breaks complex research questions into smaller sub-questions.
- Retrieves relevant information from uploaded research documents.
- Generates structured research responses using AI.

### 2. Document Processing & Knowledge Retrieval
- Upload and process research papers in PDF format.
- Extract text and divide documents into manageable chunks.
- Generate semantic embeddings for document chunks.
- Store embeddings for efficient similarity-based retrieval.

### 3. Evidence Explorer
- Retrieves relevant passages from research documents.
- Displays evidence with relevance scores.
- Helps users trace AI-generated insights back to their source documents.

### 4. Claim Verification
Evaluates research claims against retrieved evidence and classifies them into four categories:

- **SUPPORTED** – Evidence directly supports the claim.
- **PARTIALLY_SUPPORTED** – Evidence supports only some aspects.
- **UNSUPPORTED** – Sufficient supporting evidence is not found.
- **CONTRADICTED** – Retrieved evidence conflicts with the claim.

### 5. Automated Research Reports
- Generates structured research reports.
- Organizes findings and supporting evidence.
- Provides a consolidated view of research results.

### 6. User Authentication
- User registration and authentication.
- JWT-based authentication.
- Protected API endpoints.

## 🧠 System Architecture

ResearchLens follows a Retrieval-Augmented Generation (RAG) architecture.

1. **Document Upload:** Users upload research papers in PDF format.
2. **Text Extraction:** PyMuPDF extracts textual content from PDFs.
3. **Chunking:** Documents are divided into chunks of 500 tokens with an overlap of 100.
4. **Embedding Generation:** Sentence Transformers generate 384-dimensional semantic embeddings using `all-MiniLM-L6-v2`.
5. **Vector Storage:** Embeddings are stored in Qdrant using cosine similarity.
6. **Research Planning:** Complex queries are decomposed into four sub-questions.
7. **Evidence Retrieval:** Relevant document chunks are retrieved through semantic search.
8. **AI Reasoning:** Gemini processes the retrieved context to generate research insights.
9. **Verification & Reporting:** Claims are evaluated against evidence and organized into structured reports.

## 🛠️ Tech Stack

| Component | Technologies |
|---|---|
| Frontend | React, JavaScript, Vite |
| Backend | Python, FastAPI |
| AI / LLM | Google Gemini |
| Embeddings | Sentence Transformers |
| RAG | Retrieval-Augmented Generation |
| Vector Database | Qdrant |
| PDF Processing | PyMuPDF |
| Authentication | JWT |
| API Communication | REST APIs |

## 📂 Project Structure

```text
ResearchLens/
│
├── frontend/
│   ├── public/
│   ├── src/
│   ├── package.json
│   ├── package-lock.json
│   ├── vite.config.js
│   └── README.md
│
├── backend/
│   ├── app/
│   │   ├── ...
│   ├── requirements.txt
│   └── ...
│
├── README.md
└── .gitignore
```

*Note: The backend structure above is illustrative. Update it to match the actual folders and files in your repository.*

## ⚙️ Getting Started

### Prerequisites

- Python 3.10+
- Node.js and npm
- Google Gemini API key

### 1. Clone the Repository

```bash
git clone <your-repository-url>
cd ResearchLens
```

### 2. Backend Setup

Navigate to the backend directory:

```bash
cd backend
```

Create and activate a virtual environment:

```bash
python -m venv venv
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure the required environment variables, including your Gemini API key and authentication settings.

Start the FastAPI server using your backend application entry point:

```bash
uvicorn <your-app-module>:app --reload
```

API documentation will be available at:

`http://localhost:8000/docs`

### 3. Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

The frontend will be available at:

`http://localhost:5173`

## 🔮 Future Enhancements

- Support for additional research document formats.
- Improved multi-document knowledge retrieval.
- Advanced citation and source attribution.
- Enhanced research comparison and analysis.
- More comprehensive evaluation of generated answers.

## 👥 Project

**ResearchLens – Agentic Research & Knowledge Intelligence System**

Built using modern AI technologies, semantic retrieval, and full-stack development to simplify research and knowledge discovery.
