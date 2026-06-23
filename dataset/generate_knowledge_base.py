import json
import random
from pathlib import Path

# Configuration
OUTPUT_FILE = Path(__file__).parent / "knowledge_base.jsonl"
CHUNKS_PER_DOMAIN = 85
DOMAINS = [
    "AI & Machine Learning", "Software Engineering", "Data Engineering",
    "Cloud Infrastructure", "DevOps & SRE", "Cybersecurity",
    "Finance & Economics", "Healthcare & Biomedical", "Legal & Compliance",
    "Scientific Research", "Product & Business", "General World Knowledge"
]

SUB_DOMAINS = {
    "AI & Machine Learning": ["LLMs", "RAG", "Computer Vision", "Reinforcement Learning", "Ethics"],
    "Software Engineering": ["Design Patterns", "Microservices", "Testing", "API Design", "Frontend"],
    "Data Engineering": ["ETL", "Data Lakes", "Pipelines", "Storage", "Streaming"],
    "Cloud Infrastructure": ["AWS", "GCP", "Kubernetes", "Serverless", "Networking"],
    "DevOps & SRE": ["CI/CD", "Monitoring", "Incident Response", "Terraform", "SLAs"],
    "Cybersecurity": ["Zero Trust", "Phishing", "Encryption", "SOC", "Network Security"],
    "Finance & Economics": ["Quantitative Finance", "Banking", "Cryptocurrency", "Macroeconomics", "Fintech"],
    "Healthcare & Biomedical": ["Genomics", "Epidemiology", "Radiology", "Telemedicine", "FDA Compliance"],
    "Legal & Compliance": ["GDPR", "Intellectual Property", "Contracts", "Corporate Law", "Litigation"],
    "Scientific Research": ["Physics", "Chemistry", "Biology", "Astronomy", "Methodology"],
    "Product & Business": ["Marketing", "Strategy", "Venture Capital", "Supply Chain", "SaaS Ops"],
    "General World Knowledge": ["Geography", "History", "Physics", "Culture", "Literature"]
}

TECH_KEYWORDS = ["modular", "scalable", "distributed", "asynchronous", "optimized", "redundant", "secure", "automated"]

def generate_sentence(domain, keyword):
    templates = [
        f"The implementation of {keyword} systems in {domain} is critical for long-term reliability.",
        f"A core challenge in {domain} involves managing {keyword} complexity across heterogeneous environments.",
        f"Recent advancements in {domain} have highlighted the importance of {keyword} architectures.",
        f"Experts recommend a {keyword} approach when dealing with multi-step workflows in {domain}.",
        f"Effective {domain} strategies leverage {keyword} components to reduce operational overhead.",
    ]
    return random.choice(templates)

def generate_knowledge_base():
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    chunks = []
    chunk_id = 1

    for domain in DOMAINS:
        sub_domain_list = SUB_DOMAINS.get(domain, ["General"])
        for i in range(CHUNKS_PER_DOMAIN):
            sub_domain = random.choice(sub_domain_list)
            keyword = random.choice(TECH_KEYWORDS)
            
            # Construct a unique content block
            sentences = [generate_sentence(domain, keyword) for _ in range(5)]
            content = " ".join(sentences) + f" This specifically addresses {sub_domain} issues within the {domain} framework. Document version {random.randint(1, 10)}.0."
            
            title = f"{sub_domain}: {keyword.capitalize()} Framework Analysis"
            difficulty = random.choice(["Beginner", "Intermediate", "Advanced"])
            
            chunk = {
                "chunk_id": f"kb_{chunk_id:04d}",
                "domain": domain.lower().replace(" ", "_"),
                "sub_domain": sub_domain.lower().replace(" ", "_"),
                "title": title,
                "content": content,
                "source_type": "technical_doc",
                "difficulty": difficulty,
                "tags": [domain.lower(), sub_domain.lower(), keyword],
                "metadata": {
                    "word_count": len(content.split()),
                    "has_code": random.choice([True, False]),
                    "has_numbers": True,
                    "created_at": "2026-06-23"
                }
            }
            chunks.append(chunk)
            chunk_id += 1

    with open(OUTPUT_FILE, "w") as f:
        for chunk in chunks:
            f.write(json.dumps(chunk) + "\n")

    print(f"Successfully generated {len(chunks)} chunks in {OUTPUT_FILE}")

if __name__ == "__main__":
    generate_knowledge_base()
