from app.celery_app import celery_instance
from app.ai_client import evaluate_compliance
from docling.document_converter import DocumentConverter

import weaviate
import os
import json

@celery_instance.task(bind=True, name="tasks.process_compliance_audit")
def process_compliance_audit(self, file_path:str, document_name: str ):
    """
    Long-running worker task that handles local document parsing via Docling,
    queries the Weaviate cluster, and calls the Gemini reasoning layer.
    """
    # 1. Update task state to show processing has started
    self.update_state(state="PROCESSING" ,meta={"progress": "Parsing layout with Docling..."})
    if not os.path.exists(file_path):
        return {"status": "FAILED", "error": "Target upload file was lost before processing."}
    db_client = weaviate.connect_to_local()
    doc_converter = DocumentConverter()
    try:
        # 2. Extract structural markdown locally
        conversion_result = doc_converter.convert(file_path)
        extracted_markdown = conversion_result.document.export_to_markdown()

        # 3. Fetch compliance rules via Hybrid Search
        self.update_state(state="PROCESSING", meta={"progress": "Querying Weaviate vector index..."})
        rules_collection = db_client.collections.get("RegulatoryRule")

        response = rules_collection.query.hybrid(
            query=extracted_markdown[:500],
            limit=3
        )
        retrieved_context_list = []
        for obj in response.objects:
            props = obj.properties
            retrieved_context_list.append(f"[{props['rule_id']} under {props['framework']}]: {props['rule_text']}")
        regulatory_context = "\n".join(retrieved_context_list) or "No direct matching rules found."
        # 4. Request evaluation from the structured AI engine
        self.update_state(state="PROCESSING", meta={"progress": "Evaluating compliance using Gemini LLM..."})
        audit_report = evaluate_compliance(
            document_markdown=extracted_markdown, 
            regulatory_context=regulatory_context
        )
        
        # 5. Return serializable payload to be stored in Redis backend
        return {
            "status": "SUCCESS",
            "document_name": document_name,
            "retrieved_db_context_used": retrieved_context_list,
            "audit_report": audit_report.model_dump() # Converts Pydantic object to native dictionary
        }

    except Exception as e:
        return {"status": "FAILED", "error": str(e)}
        
    finally:
        db_client.close()
        # Always remove the temporary file to avoid cluttering disk space
        if os.path.exists(file_path):
            os.remove(file_path)





