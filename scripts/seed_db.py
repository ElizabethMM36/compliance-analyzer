import weaviate
import weaviate.classes as wvc

# Connect to your local Docker container
client = weaviate.connect_to_local()

try:
    # 1. Define the Regulatory Regulation Collection
    client.collections.create(
        name="RegulatoryRule",
        description="A collection containing specific compliance clauses and industry rules",
        vectorizer_config=wvc.config.Configure.Vectorizer.text2vec_transformers(), # Tells Weaviate to use the local model
        properties=[
            wvc.config.Property(name="rule_id", data_type=wvc.config.DataType.TEXT),
            wvc.config.Property(name="framework", data_type=wvc.config.DataType.TEXT),
            wvc.config.Property(name="rule_text", data_type=wvc.config.DataType.TEXT),
        ]
    )
    print("Collection 'RegulatoryRule' created successfully.")

    # 2. Seed the database with reference regulations
    rules_collection = client.collections.get("RegulatoryRule")
    
    sample_rules = [
        {
            "rule_id": "RULE-2026-A",
            "framework": "Data Privacy Standard",
            "rule_text": "All vendor contracts processing identity or customer profiles must state an explicit liability cap matching or exceeding $2,000,000 for systemic data breaches. Any cap lower than this is explicitly non-compliant."
        },
        {
            "rule_id": "RULE-2026-B",
            "framework": "Financial Operations Metric",
            "rule_text": "Financial reports and project drafts must include a mandatory section titled 'Risk Analysis Matrices' detailing operational fallback metrics on a quarterly cadence."
        }
    ]

    with rules_collection.batch.dynamic() as batch:
        for rule in sample_rules:
            batch.add_object(properties=rule)
            
    print("Successfully seeded database with reference compliance rules.")

finally:
    client.close()