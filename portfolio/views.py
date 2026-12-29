from django.shortcuts import render
import os 
import json
from dotenv import load_dotenv
from groq import Groq
from pydantic import BaseModel
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST
from django.http import JsonResponse
load_dotenv()
PORTFOLIO_CONTEXT = """
Candidate: Kritish Maharjan

Education:

Kritish is pursuing a BSc (Hons) in Computer Science at
IIMS College, affiliated with Taylor's University,
Kathmandu, Nepal. He is currently in his third year,
focusing on artificial intelligence, machine learning,
and backend software development.

Professional Summary:

Kritish is an aspiring AI engineer and backend developer
with a strong interest in building intelligent software
systems. His primary programming language is Python.
He combines machine learning, deep learning, and
backend development to create practical applications.

He enjoys understanding the underlying architecture
of AI models rather than simply using prebuilt libraries.
His learning approach involves implementing projects,
experimenting with algorithms, evaluating results,
and improving system performance.

Technical Skills:
- Python programming
- Django and Django REST Framework
- FastAPI
- REST API development
- Machine learning and deep learning
- PyTorch and TensorFlow
- Pandas, NumPy, Matplotlib and Scikit-learn
- Data preprocessing and feature engineering
- Model training and evaluation
- Git and GitHub
- Docker and containerization
- Redis and vector databases
- Large language model integration
- Retrieval-Augmented Generation (RAG)
- Prompt engineering
- AI agents and tool calling (currently learning)

Projects:
1. Credit Card Fraud Detection
Developed a machine learning classification system
to identify fraudulent credit card transactions
using a highly imbalanced dataset containing
284,807 transactions.

Used Random Forest classification, class weighting,
stratified data splitting, and probability threshold
tuning to improve fraud detection performance.

The model achieved approximately 87.76% recall and
91.49% precision at the selected decision threshold.
The project focuses on detecting fraudulent
transactions while minimizing false positives.

2. Snake AI Using Reinforcement Learning
Exploring reinforcement learning through a Snake
game environment using Python, PyTorch and Pygame.

The project involves understanding neural network
architectures, reward functions, exploration,
exploitation, epsilon decay, and Q-learning.

He is studying how an intelligent agent can learn
to make decisions through interactions with its
environment.

3. Django HR Management System
Developed a web-based human resource management
application using Django.

The application includes employee management,
leave requests, leave status tracking, database
models, and backend business logic.

This project demonstrates his understanding of
Django's architecture, database relationships,
web development, and application management.

4. AI Document and Conversational RAG APIs
Worked on backend APIs involving document ingestion,
text processing, embeddings, vector databases,
and conversational question answering.

The architecture incorporates technologies such
as FastAPI, Redis, and vector databases to explore
how LLM-powered applications retrieve relevant
information and generate contextual responses.

5. Machine Learning Prediction Projects
Completed several predictive analytics projects,
including vegetable and fruit price prediction,
house price prediction, hotel booking cancellation
prediction, and river water discharge prediction.

These projects helped develop his understanding
of regression, classification, feature selection,
data analysis, and model evaluation.

6. Personal AI Portfolio Assistant
Currently developing a Django-based AI chatbot
that allows recruiters to ask questions about
his education, technical skills, and projects.

The application integrates Groq's LLM API,
system prompts, structured JSON responses,
Pydantic validation, and Django backend logic.

7. AI Automation and Data Engineering
Explored Python-based automation workflows,
web scraping, text-to-speech pipelines,
and automated data processing.

Experience:
Remote Machine Learning Intern at SaiKet Systems
from October to November 2026.

Current Learning:
Kritish is currently expanding his knowledge
of agentic AI, autonomous agents, LLM application
development, function calling, Model Context
Protocol (MCP), and AI-powered automation.

He is also learning through the Padho with
Pratyush AI engineering program, focusing on
practical LLM integration, structured outputs,
and AI application development.

Career Goals:
His goal is to become a professional AI engineer
who can design, develop, train, and deploy
intelligent systems.

He is particularly interested in combining
machine learning, reinforcement learning,
generative AI, autonomous agents, and backend
engineering to solve real-world problems.

He is seeking internship opportunities in
AI engineering, machine learning, Python backend
development, and AI automation.
"""


class ResumeSender(BaseModel):
    answer: str
    
# Create your views here.
@ensure_csrf_cookie
def home(request):
    return render(request,"home.html")
@require_POST
def ask_question(request):
    my_api_key = os.getenv("GROQ_API_KEY")
    if not my_api_key:
        return JsonResponse(
            {"error": "GROQ_API_KEY environment variable is not set on the server."},
            status=500,
        )

    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return JsonResponse({"error": "Invalid JSON body."}, status=400)

    question = (payload.get("question") or "").strip()
    if not question:
        return JsonResponse({"error": "Question is required."}, status=400)
    #Generating the schema 
    schema = ResumeSender.model_json_schema()
    system_prompt = (
        "You are an HR-facing portfolio assistant answering questions strictly from "
        f"this portfolio context:\n{PORTFOLIO_CONTEXT}\n"
        f"Return your response strictly matching this JSON schema: {schema}"
    )
    prompt = f"HR question about Kritish's portfolio: {question}"
    messages = [{"role":"system","content":system_prompt},{"role":"user","content":prompt}]
    
    response_format = {
        "type": "json_schema",
        "json_schema": {
            "name": "portfolio_answer",
            "schema": schema,
        },
    }
    try: 
        client = Groq(api_key = my_api_key)
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=messages,
            temperature=0.2,
            max_tokens=500,
            response_format=response_format,
        )
        raw_content = response.choices[0].message.content or "{}"
        parsed = ResumeSender.model_validate_json(raw_content)
        return JsonResponse({"answer": parsed.answer})
    except Exception as exc:
        return JsonResponse({"error": f"Groq API error: {exc}"}, status=502)
    





    
    
  