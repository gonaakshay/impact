# Impact Analysis and Software Design Agent

This project is an AI-powered full-stack application designed to assist software architects and developers in performing detailed impact analyses and generating comprehensive software design recommendations. It takes either structured JSON input or unstructured document uploads (PDF, DOCX, TXT) describing a software system and a proposed change, then leverages an AI model to produce a detailed analysis and design, which can also be exported as a PDF report.

## Features

*   **Flexible Input:** Accept structured JSON or document uploads (PDF, DOCX, TXT) as input for analysis.
*   **AI-Powered Document Conversion:** Automatically convert unstructured document text into a structured JSON format using an AI model.
*   **Comprehensive Impact Analysis:** Provides technical, business, and operational impact assessments.
*   **Detailed Software Design:** Generates component breakdowns, data flow, and error handling strategies.
*   **Risk Assessment:** Identifies and assesses technical and business risks, along with mitigation strategies.
*   **Implementation Plan:** Outlines project phases, durations, deliverables, dependencies, and resource allocation.
*   **Interactive Frontend:** A React-based user interface for input and displaying results.
*   **PDF Report Generation:** Export the complete analysis as a well-formatted PDF document.

## Technologies Used

### Frontend
*   **React (JavaScript/JSX):** For building the dynamic user interface.
*   **Tailwind CSS:** For utility-first styling.
*   **Mermaid.js:** (Previously used for diagram rendering, though direct visual rendering is currently disabled, the backend still generates the Mermaid definition in the output.)

### Backend
*   **FastAPI (Python):** A modern, fast web framework for building the API.
*   **Pydantic:** For data validation and settings management.
*   **OpenAI API (Qwen Model via OpenRouter):** The core AI engine for analysis and document-to-JSON conversion.
*   **python-docx:** For extracting text from `.doc` and `.docx` files.
*   **pypdf:** For extracting text from `.pdf` files.
*   **ReportLab:** For generating PDF reports.
*   **python-dotenv:** For managing environment variables.

## Setup and Installation

Follow these steps to get the project up and running on your local machine.

### Prerequisites
*   **Python 3.8+:** For the backend.
*   **pip:** Python package installer (usually comes with Python).
*   **Node.js & npm:** For the frontend.

### 1. Clone the Repository (if not already done)
```bash
git clone <your-repository-url>
cd impact-analysis-software-design-agent # Or whatever your project root is named
```

### 2. Backend Setup

Navigate to the `backend` directory:
```bash
cd backend
```

**Install Python Dependencies:**
```bash
pip install -r requirements.txt
# Ensure python-docx and pypdf are also installed if not in requirements.txt initially
pip install python-docx pypdf
```

**Create a `.env` file:**
In the `backend` directory, create a file named `.env` and add your OpenAI (OpenRouter) API key and model details:
```
QWEN_API_KEY="YOUR_OPENROUTER_API_KEY"
OPENAI_BASE_URL="https://openrouter.ai/api/v1"
OPENAI_MODEL="qwen/qwen3-coder:free" # Or your preferred model
```
Replace `"YOUR_OPENROUTER_API_KEY"` with your actual API key.

**Start the Backend Server:**
```bash
python -m uvicorn main:app --reload
```
The backend server will typically run on `http://127.0.0.1:8000`.

### 3. Frontend Setup

Open a **new terminal** and navigate to the `frontend` directory:
```bash
cd frontend
```

**Install Node.js Dependencies:**
```bash
npm install
```

**Start the Frontend Development Server:**
```bash
npm start
```
The frontend application will typically open in your browser at `http://localhost:3000`. If port 3000 is in use, it will ask if you want to run it on another port; type `Y` and press Enter.

## Usage

Once both the backend and frontend servers are running:

1.  Open your web browser to `http://localhost:3000`.

2.  **To analyze JSON input:**
    *   Enter your structured JSON data into the provided textarea. (Refer to the "Input Structure" section below for the expected format).
    *   Click the "Analyze Impact" button.

3.  **To analyze a document:**
    *   Click on the file input to select a `.pdf`, `.doc`, `.docx`, or `.txt` file.
    *   The "Analyze Impact" button will change to "Upload Document and Analyze".
    *   Click "Upload Document and Analyze".

4.  **View Results:**
    *   A "Analyzing impact... Please wait." message will appear.
    *   After the analysis is complete, the "Analysis Results" section will display the AI-generated impact analysis, detailed design, risk assessment, and implementation plan.

5.  **Export Report:**
    *   Click the "Export Report (PDF)" button to download a PDF document containing the full analysis.

## Input Structure (JSON Example)

When providing JSON input (either directly or implicitly via document upload), the expected structure is:

```json
{
  "system": "Banking Application",
  "modules": [
    {
      "name": "Auth Service",
      "dependencies": ["User DB"]
    },
    {
      "name": "Payment Service",
      "dependencies": ["Auth Service", "Notification Service"] },
    {
      "name": "Notification Service",
      "dependencies": []
    }
  ],
  "change_request": {
    "module": "Payment Service",
    "modification": "Add UPI support"
  }
}
```

## Output Structure (Overview)

The application outputs a detailed JSON object with the following main sections:

*   **Status Information:** General details like `status`, `timestamp`, and `agent_type`.
*   **Impact Analysis:**
    *   `Technical Impact`: Complexity, effort estimate, dependencies, risks.
    *   `Business Impact`: Value delivery, time to market, resource requirements.
    *   `Operational Impact`: Maintenance, scalability, performance.
*   **Detailed Design:**
    *   `Components`: Name, responsibility, interfaces, dependencies.
    *   `Data Flow`: Source, destination, data, protocol.
    *   `Error Handling`: Strategies, logging, monitoring.
*   **Risk Assessment:**
    *   `Technical Risks`: Risk description, probability, impact, mitigation.
    *   `Business Risks`: Risk description, probability, impact, mitigation.
*   **Implementation Plan:**
    *   `Phases`: Phase name, duration, deliverables, dependencies.
    *   `Resource Allocation`: Developers, designers, testers, DevOps needed.
*   **`updated_diagram`**: (Base64 encoded Mermaid diagram definition string - though not visually rendered on frontend, it's still part of the data).

## Troubleshooting

*   **`uvicorn` not recognized:** Ensure you are in the `backend` directory and running `python -m uvicorn main:app --reload`.
*   **`npm start` errors:** Ensure you are in the `frontend` directory and have run `npm install`. If port 3000 is in use, accept the prompt to run on another port.
*   **`ModuleNotFoundError: No module named 'docx'` (or similar Python library):**
    1.  Stop the backend server (`Ctrl+C`).
    2.  Navigate to the `backend` directory.
    3.  Run `pip install python-docx pypdf` (or the missing library).
    4.  Restart the backend server.
*   **AI API Key Errors:** Double-check your `QWEN_API_KEY` in the `backend/.env` file. Ensure it's valid and you haven't exceeded any rate limits on OpenRouter.
