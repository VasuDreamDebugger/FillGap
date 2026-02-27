from typing import List, Dict, Any
from app.services.embeddings import embedding_service

class RolePredictionService:
    def __init__(self):
        # 10 predefined tech roles with descriptive skill templates
        self.role_templates = {
            "Frontend Developer": "Expert in React, Vue, CSS, JavaScript, HTML, TypeScript, and Responsive Web Design.",
            "Backend Developer": "Skilled in Python, Node.js, Go, SQL, NoSQL databases, API Design, and Docker containerization.",
            "Fullstack Developer": "Proficient in both Frontend and Backend, JavaScript, React, Node.js, SQL, REST, and GraphQL architectures.",
            "Data Scientist": "Experienced in Python, R, Machine Learning, Statistics, Pandas, Scikit-learn, and Data Visualization.",
            "ML Engineer": "Specialized in Python, PyTorch, TensorFlow, MLOps, Deep Learning frameworks, and Model Deployment.",
            "DevOps Engineer": "Expert in Kubernetes, Docker, Terraform, CI/CD pipelines, AWS, Azure cloud, and Linux administration.",
            "Security Engineer": "Focused on Penetration Testing, Encryption, Network Security, IAM, SIEM, and Security Compliance.",
            "Data Engineer": "Skilled in Spark, ETL processes, Airflow, SQL, Hadoop, and Big Data Warehousing.",
            "Mobile Developer": "Proficient in Swift, Kotlin, Flutter, React Native, and Mobile UI/UX development.",
            "Embedded Systems Engineer": "Expert in C, C++, Microcontrollers, RTOS, Firmware development, and PCB Design."
        }
        
        # Cache embeddings for performance
        self.role_embeddings = {
            role: embedding_service.generate_embedding(template)
            for role, template in self.role_templates.items()
        }

    def predict_roles(self, resume_embedding: List[float], top_n: int = 5) -> List[Dict[str, Any]]:
        """
        Compares resume embedding against role templates and returns ranked matches.
        """
        predictions = []
        
        for role, role_vec in self.role_embeddings.items():
            similarity = embedding_service.cosine_similarity(resume_embedding, role_vec)
            # Convert similarity (-1 to 1) to a confidence percentage (0 to 100)
            # Since vectors are normalized, similarity is between 0 and 1 for text mostly
            confidence = max(0, int(similarity * 100))
            
            predictions.append({
                "role": role,
                "confidence": confidence
            })
            
        # Sort by confidence descending
        predictions.sort(key=lambda x: x["confidence"], reverse=True)
        
        return predictions[:top_n]

# Singleton instance
role_prediction_service = RolePredictionService()
