from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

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

class ImpactAnalysis(BaseModel):
    affected_modules: list[str]
    risk_level: str
    recommendations: list[str]

class DesignRecommendations(BaseModel):
    updated_diagram: str # This will be base64 encoded later
    patterns_used: list[str]

class Output(BaseModel):
    impact_analysis: ImpactAnalysis
    design_recommendations: DesignRecommendations

@app.get("/")
async def read_root():
    return {"message": "Impact Analysis and Software Design Agent Backend"}

@app.post("/analyze")
async def analyze_impact(input_data: Input):
    # Placeholder for impact analysis logic
    # This will be implemented in Week 3-4
    # For now, just return a dummy response
    return Output(
        impact_analysis=ImpactAnalysis(
            affected_modules=["Payment Service", "Auth Service", "Notification Service"],
            risk_level="High",
            recommendations=[
                "Introduce Adapter Pattern for UPI API integration",
                "Regression test Auth and Notification Service"
            ]
        ),
        design_recommendations=DesignRecommendations(
            updated_diagram="",
            patterns_used=["Adapter Pattern"]
        )
    )
