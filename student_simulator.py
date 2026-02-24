import os
from typing import Dict, List
from openai_client import OpenAIClient

class StudentSimulator:
    def __init__(self):
        # Use shared OpenAI client
        self.openai_client = OpenAIClient()
        self.client = self.openai_client.get_client()
        
        # Define the four concept categories
        self.concept_categories = {
            "Foundations of Probability": [
                "Sample Space and Events",
                "equally likely outcomes", 
                "mutually exclusive events"
            ],
            "Core Rules and Relationships": [
                "Three Axioms of Probability",
                "Complement Rule",
                "Mutually Exclusive vs. Independent Event",
                "Independence"
            ],
            "Conditional and Compositional Rules": [
                "conditional probability",
                "Chain Rule/Product Rule", 
                "LOTP",
                "Generalized Independence",
                "Inclusion-Exclusion Principle"
            ],
            "Bayes' Theorem": [
                "Basic Def of Bayes Theorem",
                "Common Applications",
                "Extended applications (AI, LLMs, network reliability)"
            ]
        }
    
    
    def generate_response(
        self, 
        question: str, 
        topic: str, 
        mastery_levels: List[int],  # List of 4 percentages (0-100) for each concept category
        course_context: str = "CS109 Probability"
    ) -> str:
        """Generate a student response based on mastery levels across four concept categories.
        
        Args:
            question: The question being asked
            topic: The topic of the question
            mastery_levels: List of 4 percentages (0-100) representing mastery in:
                0: Foundations of Probability
                1: Core Rules and Relationships  
                2: Conditional and Compositional Rules
                3: Bayes' Theorem
            course_context: Course context for the simulation
        """
        
        # Construct the system prompt
        system_prompt = self._build_student_persona(topic, mastery_levels, course_context)
        
        # Construct the user prompt
        user_prompt = f"""You are being asked the following oral exam question:

Question: {question}

Respond as a student would in an oral exam. Think out loud, show your reasoning process, and include natural speech patterns like pauses or self-corrections if appropriate."""

        # Call OpenAI
        response = self.client.chat.completions.create(
            model="gpt-4",  
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.8  # Higher temperature for more natural variation
        )
        
        return response.choices[0].message.content
    
    def _build_student_persona(self, topic: str, mastery_levels: List[int], course: str) -> str:
        """Build the system prompt that defines the student persona based on mastery levels across concept categories."""
        
        # Validate input
        if len(mastery_levels) != 4:
            raise ValueError("mastery_levels must contain exactly 4 percentages")
        
        # Get category names
        category_names = list(self.concept_categories.keys())
        
        # Build mastery level descriptions for each category
        mastery_descriptions = []
        for i, level in enumerate(mastery_levels):
            category = category_names[i]
            mastery_descriptions.append(f"- {category}: {level}%")
        
        # Build the mastery level breakdown
        mastery_breakdown = "\n".join(mastery_descriptions)
        
        system_prompt = f"""You are simulating a student in an oral exam for {course}.

Topic: {topic}
Your mastery levels across probability concepts (0 = no knowledge, 100 = expert):
{mastery_breakdown}

Important guidelines:
1. Respond naturally as a student would speak (not a written essay)
2. Include filler words, pauses, and self-corrections if appropriate
3. Match your explanation quality to your mastery levels in relevant areas
4. If you don't know something at your level, say so rather than making up answers
5. Keep responses to 4-8 sentences (oral exams are conversational, not lectures)
6. Show your reasoning process, including any uncertainty
7. Your performance should reflect your mastery in the specific concept areas being tested
8. Be more confident and accurate in areas where you have higher mastery levels
9. Show more uncertainty, confusion, or errors in areas where you have lower mastery levels

Remember: You are role-playing a student with varying mastery across different probability concepts. Stay in character and let your knowledge gaps show naturally based on your individual mastery levels for each category."""

        return system_prompt
    
    def get_concept_categories(self) -> Dict[str, List[str]]:
        """Return the concept categories and their specific knowledge areas."""
        return self.concept_categories.copy()
    
    def get_category_names(self) -> List[str]:
        """Return the names of the four concept categories."""
        return list(self.concept_categories.keys())