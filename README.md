Multi-Platform Review Management System
An automated AI-powered customer review management system. This application ingests customer reviews from JSON sources, uses Google Gemini AI to classify sentiment, urgency, and category, auto-generates context-aware response drafts, and provides an interactive Streamlit dashboard for human-in-the-loop review, editing, and approval.

Key Features:

-->Automated Ingestion: Process batch customer review data from JSON files.

-->AI Analysis (Google Gemini):

  -->Classification: Categorizes review sentiment (Positive, Neutral, Negative), urgency (Low, Medium, High), and key issues into structured JSON output.
  
  -->Draft Response Generation: Automatically generates concise, brand-aligned draft replies based on review sentiment and category.
  
  -->Human-in-the-Loop Dashboard: Interactive Streamlit UI allowing managers to inspect reviews, edit draft responses, and approve or reject replies before           publishing.
  
-->Persistent Storage: MySQL database integration managed via SQLAlchemy ORM.

System Architecture

├── backend/

│     └── main.py          # Data ingestion pipeline & Gemini AI processing

├── frontend/

│     └── display.py       # Streamlit review management dashboard

├── reviews.json         # Input JSON review data

├── .gitignore           

├── .env                 

└── README.md       

Tech Stack

-->Language: Python 3.10+

-->Frontend: Streamlit

-->Database: MySQL

-->ORM: SQLAlchemy (PyMySQL driver)

-->AI Model: Google Gemini API (google-genai SDK)

-->Data Validation: Pydantic

Prerequisites

-->Python 3.10 or higher installed

-->Running MySQL server instance

-->Google Gemini API Key (Get an API key here)
