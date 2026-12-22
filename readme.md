# Tamil Nadu Government Schemes – Knowledge Graph

## Overview

This project demonstrates how to build a Knowledge Graph using Python and Neo4j to explore Tamil Nadu Government schemes.

The application extracts scheme information from the Tamil Nadu Government website, identifies entities and relationships, stores the graph in Neo4j AuraDB, and provides a simple interactive interface using Streamlit.

## Technologies Used

- **Python** – Application development
- **BeautifulSoup** – Web scraping
- **NetworkX** – Knowledge Graph creation
- **Neo4j AuraDB** – Graph database
- **Cypher** – Graph queries
- **Streamlit** – User interface
- **PyVis** – Interactive graph visualization

## Key Features

- Extract government scheme information from the Tamil Nadu Government website.
- Identify schemes, departments, beneficiaries, and benefits.
- Build a Knowledge Graph using NetworkX.
- Import graph nodes and relationships into Neo4j AuraDB.
- Search schemes by name or ID.
- Explore schemes by department, beneficiary, and benefit.
- View relationships between schemes and connected entities.
- Explore the graph through a simple Streamlit interface.

## Project Structure

```text
TamilNadu-KnowledgeGraph/
│
├── scraper.py
├── visualize_graph.py
├── interactive_visuals.py
├── graph_queries.py
├── neo4j_connection.py
├── neo4j_import.py
├── neo4j_queries.py
├── app.py
│
├── requirements.txt
├── .gitignore
├── .env.example
└── README.md
```

Note: Generated data files and the local `data/` directory are excluded from Git.

## Prerequisites

- Python 3.10 or later
- Neo4j AuraDB account
- Git
- pip

## Installation

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd TamilNadu-KnowledgeGraph
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Neo4j credentials

Create a `.env` file in the project root using the following template:

```env
NEO4J_URI=neo4j+s://<your-instance-id>.databases.neo4j.io
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=<your-password>
NEO4J_DATABASE=neo4j
```

Never commit your `.env` file or database credentials to GitHub.

## Execution

Run the following scripts in sequence when setting up the project from scratch:

### Step 1: Extract government scheme information

```bash
python scraper.py --scrape
```

### Step 2: Create graph visualizations

```bash
python visualize_graph.py
python interactive_visuals.py
```

### Step 3: Test Neo4j connection

```bash
python neo4j_connection.py
```

### Step 4: Import Knowledge Graph into Neo4j

```bash
python neo4j_import.py
```

### Step 5: Test graph queries

```bash
python neo4j_queries.py
```

### Step 6: Launch the Streamlit application

```bash
streamlit run app.py
```

Open the application in your browser:

```text
http://localhost:8501
```

## Knowledge Graph Model

The current graph uses four entity types:

| Entity | Description |
|---|---|
| Scheme | Government scheme |
| Department | Government department |
| Beneficiary | Target beneficiary |
| Benefit | Type of benefit provided |

Relationships:

- Department → Scheme (`OFFERS`)
- Scheme → Beneficiary (`TARGETS`)
- Scheme → Benefit (`PROVIDES`)

## Data and Credentials

- Scraped scheme data is generated locally.
- GraphML and visualization files are generated locally.
- Neo4j credentials are maintained in `.env`.
- Project data and credentials are excluded from Git.

## Future Enhancements

- Improve entity extraction and data validation.
- Add advanced graph visualization and filtering.
- Introduce natural-language querying.
- Integrate a Retrieval-Augmented Generation (RAG) interface.
- Deploy the application using Docker.

## Author

Developed as a hands-on Python, Knowledge Graph, and Generative AI learning project.
