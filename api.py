from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
import uuid
import os
from rag.ingest import PolicyIngestion
from rag.retrieve import PolicyRetrieval
from rag.extract_json import JSONExtractor
from engine.liability import LiabilityEngine
from engine.fuzzy_risk import FuzzyRiskEngine

app = FastAPI(title="XIRI ASK API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
ingestion = PolicyIngestion()
retrieval = PolicyRetrieval()
extractor = JSONExtractor()
liability_engine = LiabilityEngine()
risk_engine = FuzzyRiskEngine()

# Store processed policies in memory
processed_policies = {}

@app.post("/upload")
async def upload_policy(file: UploadFile = File(...)):
    try:
        # Save uploaded file temporarily
        policy_id = str(uuid.uuid4())
        temp_path = f"temp_{policy_id}.pdf"
        
        with open(temp_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # Process PDF
        text = ingestion.process_pdf(temp_path, policy_id)
        
        # Extract structured data
        policy_data = extractor.extract_policy_data(text)
        
        # Store in memory
        processed_policies[policy_id] = policy_data
        
        # Clean up temp file
        os.remove(temp_path)
        
        return {
            "policy_id": policy_id,
            "status": "success",
            "policy_data": policy_data
        }
    
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/analyze")
async def analyze_policy(policy_id: str):
    try:
        if policy_id not in processed_policies:
            return {"status": "error", "message": "Policy not found"}
        
        policy_data = processed_policies[policy_id]
        
        # Default scenario
        scenario = {
            'treatment_cost': 300000,
            'room_rent': 8000,
            'days': 5,
            'disease': 'diabetes',
            'within_waiting_period': False
        }
        
        # Calculate liability
        liability_result = liability_engine.simulate_hospitalization(policy_data, scenario)
        
        # Calculate risk probabilities
        risk_result = risk_engine.calculate_risk_probabilities(policy_data, liability_result)
        
        return {
            "status": "success",
            "policy_data": policy_data,
            "liability": liability_result,
            "risk": risk_result
        }
    
    except Exception as e:
        return {"status": "error", "message": str(e)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
