from fastapi import FastAPI, HTTPException, UploadFile, File
from pydantic import BaseModel, Field
import collections
import base64
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, ListFlowable, ListItem
from reportlab.lib.styles import getSampleStyleSheet
from io import BytesIO
from fastapi.responses import StreamingResponse
from reportlab.lib.units import inch
from fastapi.middleware.cors import CORSMiddleware

import json
import os
from dotenv import load_dotenv
from openai import OpenAI
from datetime import datetime
import re # Import the re module
import docx # Import python-docx
import pypdf # Import pypdf

app = FastAPI()

# Load environment variables from .env file
load_dotenv()

QWEN_API_KEY = os.getenv("QWEN_API_KEY")
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL") # No hardcoded default here
OPENAI_MODEL = os.getenv("OPENAI_MODEL")       # No hardcoded default here

# Validate essential environment variables
if not QWEN_API_KEY:
    raise RuntimeError("QWEN_API_KEY not found in .env. Please set your OpenRouter API key.")
if not OPENAI_BASE_URL:
    raise RuntimeError("OPENAI_BASE_URL not found in .env. Please set it to https://openrouter.ai/api/v1.")
if not OPENAI_MODEL:
    raise RuntimeError("OPENAI_MODEL not found in .env. Please set it to qwen/qwen3-coder:free.")

# Initialize the OpenAI client for Qwen model
client = OpenAI(
    api_key=QWEN_API_KEY,
    base_url=OPENAI_BASE_URL,
)

origins = [
    "http://localhost",
    "http://localhost:3000",
    "http://127.0.0.1",
    "http://127.0.0.1:8000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Module(BaseModel):
    name: str
    dependencies: list[str]

class ChangeRequest(BaseModel):
    module: str
    modification: str

class Input(BaseModel):
    system: str
    modules: list[Module]
    change_request: ChangeRequest

# --- New Pydantic Models for Detailed Output (matching shared JSON structure) ---
class TechnicalImpact(BaseModel):
    complexity: str
    effort_estimate: str
    dependencies: list[str]
    risks: list[str]

class BusinessImpact(BaseModel):
    value_delivery: str
    time_to_market: str
    resource_requirements: str

class OperationalImpact(BaseModel):
    maintenance: str
    scalability: str
    performance: str

class ImpactAnalysisDetailed(BaseModel):
    technical_impact: TechnicalImpact
    business_impact: BusinessImpact
    operational_impact: OperationalImpact

class Component(BaseModel):
    name: str
    responsibility: str
    interfaces: list[str]
    dependencies: list[str]

class DataFlow(BaseModel):
    source: str = Field(alias="from")
    to: str
    data: str
    protocol: str

class ErrorHandling(BaseModel):
    strategies: list[str]
    logging: str
    monitoring: str

class RiskDetail(BaseModel):
    risk: str
    probability: str
    impact: str
    mitigation: str

class RiskAssessment(BaseModel):
    technical_risks: list[RiskDetail]
    business_risks: list[RiskDetail]

class ImplementationPhase(BaseModel):
    phase: str
    duration: str
    deliverables: list[str]
    dependencies: list[str]

class ResourceAllocation(BaseModel):
    developers: int
    designers: int
    testers: int
    devops: int

class ImplementationPlan(BaseModel):
    phases: list[ImplementationPhase]
    resource_allocation: ResourceAllocation

class DetailedDesign(BaseModel):
    components: list[Component]
    data_flow: list[DataFlow]
    error_handling: ErrorHandling

class SoftwareDesign(BaseModel):
    impact_analysis: ImpactAnalysisDetailed
    detailed_design: DetailedDesign
    risk_assessment: RiskAssessment
    implementation_plan: ImplementationPlan

class Data(BaseModel):
    software_design: SoftwareDesign
    updated_diagram: str | None = None # Add the updated_diagram field here


class Output(BaseModel):
    data: Data
    status: str
    timestamp: str
    agent_type: str

@app.get("/")
async def read_root():
    return {"message": "Impact Analysis and Software Design Agent Backend"}

# Updated generate_mermaid_diagram to use the new Component model from AI output
def generate_mermaid_diagram_from_components(components: list[Component]) -> str:
    if not components: # Handle empty components list
        return "graph TD\n  A[No components provided for diagram]\n"

    diagram = "graph TD\n"
    all_component_names = {c.name for c in components}
    
    for comp in components:
        # Sanitize component name using Python's re module
        comp_id = re.sub(r'[^a-zA-Z0-9_]', '', comp.name.replace(' ', '_'))
        diagram += f"  {comp_id}[\"{comp.name}\"]\n"
        
        for dep_name in comp.dependencies:
            # Sanitize dependency name using Python's re module
            dep_id = re.sub(r'[^a-zA-Z0-9_]', '', dep_name.replace(' ', '_'))
            # Ensure dependent node is declared if not a primary component
            if dep_name not in all_component_names:
                diagram += f"  {dep_id}[\"{dep_name}\"]\n"
            diagram += f"  {dep_id} --> {comp_id}\n"
            
    return diagram

@app.post("/analyze")
async def analyze_impact(input_data: Input):
    # Define the expected JSON schema for the Qwen model
    expected_json_schema = {
        "data": {
            "software_design": {
                "impact_analysis": {
                    "technical_impact": {
                        "complexity": "string",
                        "effort_estimate": "string",
                        "dependencies": ["string"],
                        "risks": ["string"]
                    },
                    "business_impact": {
                        "value_delivery": "string",
                        "time_to_market": "string",
                        "resource_requirements": "string"
                    },
                    "operational_impact": {
                        "maintenance": "string",
                        "scalability": "string",
                        "performance": "string"
                    }
                },
                "detailed_design": {
                    "components": [
                        {
                            "name": "string",
                            "responsibility": "string",
                            "interfaces": ["string"],
                            "dependencies": ["string"]
                        }
                    ],
                    "data_flow": [
                        {
                            "from": "string",
                            "to": "string",
                            "data": "string",
                            "protocol": "string"
                        }
                    ],
                    "error_handling": {
                        "strategies": ["string"],
                        "logging": "string",
                        "monitoring": "string"
                    }
                },
                "risk_assessment": {
                    "technical_risks": [
                        {
                            "risk": "string",
                            "probability": "string",
                            "impact": "string",
                            "mitigation": "string"
                        }
                    ],
                    "business_risks": [
                        {
                            "risk": "string",
                            "probability": "string",
                            "impact": "string",
                            "mitigation": "string"
                        }
                    ]
                },
                "implementation_plan": {
                    "phases": [
                        {
                            "phase": "string",
                            "duration": "string",
                            "deliverables": ["string"],
                            "dependencies": ["string"]
                        }
                    ],
                    "resource_allocation": {
                        "developers": "number",
                        "designers": "number",
                        "testers": "number",
                        "devops": "number"
                    }
                }
            } # End of software_design
        },
        "status": "string",
        "timestamp": "string",
        "agent_type": "string"
    }

    # Construct a detailed prompt for the Qwen model including the full schema
    modules_json_str = json.dumps([m.dict() for m in input_data.modules])
    change_request_json_str = json.dumps(input_data.change_request.dict())
    
    prompt_message = (
        f"You are an expert software architect and impact analysis agent. "
        f"Given the system: '{input_data.system}'. "
        f"Modules: {modules_json_str}. "
        f"Change Request: {change_request_json_str}. "
        "Perform a detailed impact analysis and provide comprehensive software design recommendations. "
        "Your response MUST be a JSON object conforming strictly to the following schema. "
        "Provide concrete and realistic values for all fields. If a field is not applicable or cannot be determined, use 'N/A' or an empty array as appropriate for its type. "
        "For resource_allocation developers, designers, testers, devops, use integer numbers. "
        f"Schema: {json.dumps(expected_json_schema, indent=2)}"
    )

    full_parsed_output: Output  # Declare the type for robustness

    try:
        completion = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {"role": "system", "content": "You are an expert software architect and impact analysis agent that outputs structured JSON. Always adhere to the provided JSON schema. Ensure all fields are present, using 'N/A' or empty arrays if values are not determined."},
                {"role": "user", "content": prompt_message}
            ],
            response_format={ "type": "json_object" }
        )
        qwen_raw_response = completion.choices[0].message.content
        qwen_output = json.loads(qwen_raw_response)

        # Attempt to parse the full output directly into the Output model
        full_parsed_output = Output(**qwen_output)

    except Exception as e:
        # Fallback to a clear error response if Qwen API call or parsing fails
        print(f"Error calling Qwen API or parsing response: {e}")
        # Create a fallback output that matches the expected detailed structure
        fallback_data = Data(
            software_design=SoftwareDesign(
                impact_analysis=ImpactAnalysisDetailed(
                    technical_impact=TechnicalImpact(
                        complexity="N/A",
                        effort_estimate="N/A",
                        dependencies=["Could not get AI-driven dependencies. Check API key, rate limits, and network."],
                        risks=["Could not get AI-driven risks. Check API key, rate limits, and network."]
                    ),
                    business_impact=BusinessImpact(
                        value_delivery="N/A",
                        time_to_market="N/A",
                        resource_requirements="N/A",
                    ),
                    operational_impact=OperationalImpact(
                        maintenance="N/A", scalability="N/A", performance="N/A"
                    ),
                ),
                detailed_design=DetailedDesign(
                    components=[],
                    data_flow=[],
                    error_handling=ErrorHandling(
                        strategies=[], logging="N/A", monitoring="N/A"
                    ),
                ),
                risk_assessment=RiskAssessment(technical_risks=[], business_risks=[]),
                implementation_plan=ImplementationPlan(
                    phases=[],
                    resource_allocation=ResourceAllocation(
                        developers=0, designers=0, testers=0, devops=0
                    ),
                ),
            ),
            updated_diagram=None # Set updated_diagram to None in fallback
        )
        full_parsed_output = Output(
            data=fallback_data,
            status="error",  # Indicate an error status
            timestamp=datetime.now().isoformat(),
            agent_type="impact_analysis_software_design",
        )

    # Generate Mermaid diagram using components from the AI's detailed design
    mermaid_diagram = generate_mermaid_diagram_from_components(
        full_parsed_output.data.software_design.detailed_design.components
    )
    encoded_diagram = base64.b64encode(mermaid_diagram.encode("utf-8")).decode("utf-8")

    # Set the updated_diagram on the data object
    full_parsed_output.data.updated_diagram = encoded_diagram

    return full_parsed_output

# Helper function to extract text from different document types
async def extract_text_from_document(file: UploadFile) -> str:
    file_extension = file.filename.split(".")[-1].lower()
    content = ""

    if file_extension == "txt":
        content = (await file.read()).decode("utf-8")
    elif file_extension == "pdf":
        # PyPDF2 for PDF parsing
        reader = pypdf.PdfReader(BytesIO(await file.read()))
        for page in reader.pages:
            content += page.extract_text() or ""
    elif file_extension in ["doc", "docx"]:
        # python-docx for Word documents
        doc = docx.Document(BytesIO(await file.read()))
        for paragraph in doc.paragraphs:
            content += paragraph.text + "\n"
    else:
        raise HTTPException(status_code=400, detail="Unsupported file type")
    return content

@app.post("/upload-document-and-analyze", response_model=Output)
async def upload_document_and_analyze(file: UploadFile = File(...)):
    extracted_text = await extract_text_from_document(file)

    # Use Qwen model to convert extracted text to Input JSON format
    json_conversion_prompt = (
        f"The following document content describes a software system and a change request. "
        f"Convert this information into a JSON object strictly conforming to the following schema: "
        f"{json.dumps(Input.model_json_schema(), indent=2)}\n\nDocument Content:\n{extracted_text}"
    )

    try:
        completion = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {"role": "system", "content": "You are an expert at extracting software system and change request information from unstructured text and formatting it as JSON. Always adhere to the provided JSON schema."},
                {"role": "user", "content": json_conversion_prompt}
            ],
            response_format={ "type": "json_object" }
        )
        json_output_str = completion.choices[0].message.content
        input_data_dict = json.loads(json_output_str)
        
        # Validate the AI-generated JSON against the Input Pydantic model
        input_data = Input(**input_data_dict)

        # Now call the existing analyze_impact function with the AI-generated Input
        return await analyze_impact(input_data)

    except Exception as e:
        print(f"Error during document conversion or analysis: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing document: {e}")


@app.post("/generate-report")
async def generate_report(analysis_output: Output):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []

    # Title
    story.append(Paragraph("Impact Analysis and Software Design Report", styles['h1']))
    story.append(Spacer(1, 0.2 * inch))

    # Get data from the nested structure
    sd = analysis_output.data.software_design

    # Impact Analysis Section
    story.append(Paragraph("Impact Analysis", styles['h2']))
    story.append(Paragraph(f"Technical Impact:", styles['h3']))
    story.append(Paragraph(f"Complexity: <b>{sd.impact_analysis.technical_impact.complexity}</b>", styles['Normal']))
    story.append(Paragraph(f"Effort Estimate: <b>{sd.impact_analysis.technical_impact.effort_estimate}</b>", styles['Normal']))
    story.append(Paragraph("Dependencies:", styles['Normal']))
    if sd.impact_analysis.technical_impact.dependencies:
        tech_deps_list = ListFlowable(
            [ListItem(Paragraph(dep, styles['Normal'])) for dep in sd.impact_analysis.technical_impact.dependencies],
            bulletText='\u2022 ',
            start=1
        )
        story.append(tech_deps_list)
    else:
        story.append(Paragraph("None", styles['Normal']))
    story.append(Paragraph("Risks:", styles['Normal']))
    if sd.impact_analysis.technical_impact.risks:
        tech_risks_list = ListFlowable(
            [ListItem(Paragraph(risk, styles['Normal'])) for risk in sd.impact_analysis.technical_impact.risks],
            bulletText='\u2022 ',
            start=1
        )
        story.append(tech_risks_list)
    else:
        story.append(Paragraph("None", styles['Normal']))
    story.append(Spacer(1, 0.1 * inch))

    story.append(Paragraph(f"Business Impact:", styles['h3']))
    story.append(Paragraph(f"Value Delivery: <b>{sd.impact_analysis.business_impact.value_delivery}</b>", styles['Normal']))
    story.append(Paragraph(f"Time to Market: <b>{sd.impact_analysis.business_impact.time_to_market}</b>", styles['Normal']))
    story.append(Paragraph(f"Resource Requirements: <b>{sd.impact_analysis.business_impact.resource_requirements}</b>", styles['Normal']))
    story.append(Spacer(1, 0.1 * inch))

    story.append(Paragraph(f"Operational Impact:", styles['h3']))
    story.append(Paragraph(f"Maintenance: <b>{sd.impact_analysis.operational_impact.maintenance}</b>", styles['Normal']))
    story.append(Paragraph(f"Scalability: <b>{sd.impact_analysis.operational_impact.scalability}</b>", styles['Normal']))
    story.append(Paragraph(f"Performance: <b>{sd.impact_analysis.operational_impact.performance}</b>", styles['Normal']))
    story.append(Spacer(1, 0.2 * inch))

    # Detailed Design Section
    story.append(Paragraph("Detailed Design", styles['h2']))
    story.append(Paragraph(f"Components:", styles['h3']))
    if sd.detailed_design.components:
        components_list = ListFlowable(
            [ListItem(Paragraph(f"{comp.name}: {comp.responsibility} (Interfaces: {comp.interfaces}, Dependencies: {comp.dependencies})", styles['Normal'])) for comp in sd.detailed_design.components],
            bulletText='\u2022 ',
            start=1
        )
        story.append(components_list)
    else:
        story.append(Paragraph("None", styles['Normal']))
    story.append(Spacer(1, 0.1 * inch))

    story.append(Paragraph(f"Data Flow:", styles['h3']))
    if sd.detailed_design.data_flow:
        data_flow_list = ListFlowable(
            [ListItem(Paragraph(f"{flow.source} to {flow.to}: {flow.data} ({flow.protocol})", styles['Normal'])) for flow in sd.detailed_design.data_flow],
            bulletText='\u2022 ',
            start=1
        )
        story.append(data_flow_list)
    else:
        story.append(Paragraph("None", styles['Normal']))
    story.append(Spacer(1, 0.1 * inch))

    story.append(Paragraph(f"Error Handling:", styles['h3']))
    story.append(Paragraph(f"Strategies: <b>{', '.join(sd.detailed_design.error_handling.strategies) or 'None'}</b>", styles['Normal']))
    story.append(Paragraph(f"Logging: <b>{sd.detailed_design.error_handling.logging}</b>", styles['Normal']))
    story.append(Paragraph(f"Monitoring: <b>{sd.detailed_design.error_handling.monitoring}</b>", styles['Normal']))
    story.append(Spacer(1, 0.2 * inch))

    # Risk Assessment Section
    story.append(Paragraph("Risk Assessment", styles['h2']))
    story.append(Paragraph(f"Technical Risks:", styles['h3']))
    if sd.risk_assessment.technical_risks:
        tech_risks_assessment_list = ListFlowable(
            [ListItem(Paragraph(f"{risk.risk} (Probability: {risk.probability}, Impact: {risk.impact}) - Mitigation: {risk.mitigation}", styles['Normal'])) for risk in sd.risk_assessment.technical_risks],
            bulletText='\u2022 ',
            start=1
        )
        story.append(tech_risks_assessment_list)
    else:
        story.append(Paragraph("None", styles['Normal']))
    story.append(Spacer(1, 0.1 * inch))

    story.append(Paragraph(f"Business Risks:", styles['h3']))
    if sd.risk_assessment.business_risks:
        biz_risks_assessment_list = ListFlowable(
            [ListItem(Paragraph(f"{risk.risk} (Probability: {risk.probability}, Impact: {risk.impact}) - Mitigation: {risk.mitigation}", styles['Normal'])) for risk in sd.risk_assessment.business_risks],
            bulletText='\u2022 ',
            start=1
        )
        story.append(biz_risks_assessment_list)
    else:
        story.append(Paragraph("None", styles['Normal']))
    story.append(Spacer(1, 0.2 * inch))

    # Implementation Plan Section
    story.append(Paragraph("Implementation Plan", styles['h2']))
    story.append(Paragraph(f"Phases:", styles['h3']))
    if sd.implementation_plan.phases:
        phases_list = ListFlowable(
            [ListItem(Paragraph(f"{phase.phase} ({phase.duration}) - Deliverables: {', '.join(phase.deliverables)} (Dependencies: {', '.join(phase.dependencies)})", styles['Normal'])) for phase in sd.implementation_plan.phases],
            bulletText='\u2022 ',
            start=1
        )
        story.append(phases_list)
    else:
        story.append(Paragraph("None", styles['Normal']))
    story.append(Spacer(1, 0.1 * inch))

    story.append(Paragraph(f"Resource Allocation:", styles['h3']))
    story.append(Paragraph(f"Developers: <b>{sd.implementation_plan.resource_allocation.developers}</b>", styles['Normal']))
    story.append(Paragraph(f"Designers: <b>{sd.implementation_plan.resource_allocation.designers}</b>", styles['Normal']))
    story.append(Paragraph(f"Testers: <b>{sd.implementation_plan.resource_allocation.testers}</b>", styles['Normal']))
    story.append(Paragraph(f"DevOps: <b>{sd.implementation_plan.resource_allocation.devops}</b>", styles['Normal']))
    story.append(Spacer(1, 0.2 * inch))

    # Add diagram as text for now, as direct image rendering needs more setup
    # The diagram_text will now be generated from components in the generate_report function
    if sd.detailed_design.components:
        diagram_text = generate_mermaid_diagram_from_components(sd.detailed_design.components)
        story.append(Paragraph("Updated System Diagram (Mermaid Code):", styles['Normal']))
        story.append(Paragraph(f"<font face=\"Courier\">{diagram_text}</font>", styles['Code']))
        story.append(Spacer(1, 0.1 * inch))

    doc.build(story)
    buffer.seek(0)
    return StreamingResponse(buffer, media_type="application/pdf", headers={"Content-Disposition": "attachment; filename=\"impact_analysis_report.pdf\""})
