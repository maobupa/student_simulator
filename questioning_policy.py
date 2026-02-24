import os
import json
from typing import Dict, List, Tuple, Optional
from openai_client import OpenAIClient


class QuestioningPolicy:
    """
    A class that manages questioning policy based on student performance analysis.
    Analyzes student responses and generates appropriate follow-up questions.
    """
    
    def __init__(self, questions_file_path: str = None):
        """
        Initialize the QuestioningPolicy with a question bank.
        
        Args:
            questions_file_path: Path to the JSON file containing the question bank
        """
        if questions_file_path is None:
            questions_file_path = os.path.join(
                os.path.dirname(os.path.abspath(__file__)), "data", "questions.json"
            )
        # Use shared OpenAI client
        self.openai_client = OpenAIClient()
        self.client = self.openai_client.get_client()
        
        # Load question bank
        self.question_bank = self._load_question_bank(questions_file_path)
        
        # Initialize conversation history and difficulty tracking
        self.conversation_history = []
        self.current_difficulty_level = "Median"  # Start with median difficulty
        self.used_questions = set()  # Track used questions to avoid repetition
    
    def _load_question_bank(self, file_path: str) -> Dict:
        """Load the question bank from JSON file."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            raise FileNotFoundError(f"Question bank file not found: {file_path}")
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in question bank file: {e}")
    
    def analyze_response(self, student_response: str, original_question: str, topic: str) -> Tuple[int, int]:
        """
        Analyze a student's response using GPT to determine correctness and confidence scores.
        
        Args:
            student_response: The student's response to analyze
            original_question: The original question that was asked
            topic: The topic/category of the question
            
        Returns:
            Tuple of (correctness_score, confidence_score) as percentages (0-100)
        """
        
        analysis_prompt = f"""
        You are an expert probability instructor analyzing a student's response. Please evaluate the following:

        Original Question: {original_question}
        Topic: {topic}
        Student Response: {student_response}

        Please provide two scores as percentages (0-100):

        1. CORRECTNESS SCORE: How correct is the student's answer?
           - 90-100: Completely correct, demonstrates full understanding
           - 70-89: Mostly correct with minor errors or omissions
           - 50-69: Partially correct, shows some understanding but has significant gaps
           - 30-49: Mostly incorrect but shows some relevant knowledge
           - 0-29: Incorrect or shows no understanding

        2. CONFIDENCE SCORE: How confident does the student appear in their response?
           - 90-100: Very confident, clear and decisive
           - 70-89: Confident, mostly clear
           - 50-69: Moderately confident, some uncertainty
           - 30-49: Low confidence, shows uncertainty
           - 0-29: Very uncertain or confused

        Respond with ONLY two numbers separated by a comma (e.g., "75, 60").
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an expert probability instructor. Analyze student responses and provide correctness and confidence scores."},
                    {"role": "user", "content": analysis_prompt}
                ],
                temperature=0.1  # Low temperature for consistent scoring
            )
            
            # Parse the response to extract scores
            scores_text = response.choices[0].message.content.strip()
            try:
                correctness, confidence = map(int, scores_text.split(','))
                # Ensure scores are within valid range
                correctness = max(0, min(100, correctness))
                confidence = max(0, min(100, confidence))
                return correctness, confidence
            except ValueError:
                # Fallback if parsing fails
                return 50, 50
                
        except Exception as e:
            print(f"Error in analyze_response: {e}")
            return 50, 50  # Default fallback scores
    
    def apply_policy(self, correctness_score: int, confidence_score: int, current_question: str, topic: str, student_response: str = "") -> str:
        """
        Apply questioning policy to generate the next question based on analysis scores.
        
        Args:
            correctness_score: Correctness score (0-100)
            confidence_score: Confidence score (0-100)
            current_question: The current question that was asked
            topic: The topic/category of the question
            student_response: The student's response (used for all question types)
            
        Returns:
            The next question to ask
        """
        
        # Apply the questioning policy and update difficulty level
        if confidence_score >= 70 and correctness_score >= 70:
            # Harder questions - move up difficulty
            self._update_difficulty_level("up")
            return self._generate_harder_question(current_question, topic, student_response)
        elif correctness_score > 50 and confidence_score < 50:
            # Clarifying questions - keep same difficulty
            return self._generate_clarifying_question(current_question, topic, student_response)
        else:
            # Simpler questions - move down difficulty
            self._update_difficulty_level("down")
            return self._generate_simpler_question(current_question, topic, student_response)
    
    def _update_difficulty_level(self, direction: str):
        """Update the current difficulty level based on direction."""
        if direction == "up":
            if self.current_difficulty_level == "Easy":
                self.current_difficulty_level = "Median"
            elif self.current_difficulty_level == "Median":
                self.current_difficulty_level = "Difficult"
            # If already Difficult, stay at Difficult
        elif direction == "down":
            if self.current_difficulty_level == "Difficult":
                self.current_difficulty_level = "Median"
            elif self.current_difficulty_level == "Median":
                self.current_difficulty_level = "Easy"
            # If already Easy, stay at Easy
    
    def _generate_harder_question(self, current_question: str, topic: str, student_response: str) -> str:
        """Generate a harder question based on the current question and student response."""
        
        # First try to find a harder question from the question bank at current difficulty
        harder_question = self._get_question_from_bank(topic, self.current_difficulty_level)
        if harder_question:
            return harder_question
        
        # Get conversation context to avoid repetition
        context = self._get_conversation_context()
        
        # If no question in bank, generate one using GPT
        generation_prompt = f"""
        Based on the student's response, generate a MORE DIFFICULT follow-up question that builds upon their understanding.

        Current Question: {current_question}
        Student's Response: {student_response}
        Topic: {topic}
        Target Difficulty: {self.current_difficulty_level}
        
        Previous Questions in Conversation:
        {context}

        Requirements:
        - Make it more challenging and complex than the current question
        - Require deeper understanding of the concepts
        - Include more advanced applications or multi-step reasoning
        - Should test higher-order thinking skills
        - Base the question on what the student demonstrated in their response
        - You can either:
          a) Test the same concept at a higher level if they showed good understanding
          b) Test related but more advanced concepts if they mastered the basics
          c) Combine multiple concepts if they showed strong foundational knowledge
        - DO NOT repeat any of the previous questions
        - Ensure the question is distinctly different from all previous questions
        - Consider what concepts they're ready to tackle based on their response

        Generate a single, well-formed question that challenges them appropriately based on their demonstrated understanding.
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an expert probability instructor creating challenging questions. Always generate questions that are different from previous ones."},
                    {"role": "user", "content": generation_prompt}
                ],
                temperature=0.8  # Higher temperature for more variety
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"Error generating harder question: {e}")
            return "Let's try a more challenging version of that concept."
    
    def _generate_clarifying_question(self, current_question: str, topic: str, student_response: str) -> str:
        """Generate a clarifying question to help the student understand better."""
        
        generation_prompt = f"""
        The student seems to have some understanding but lacks confidence. Based on their specific response, generate a CLARIFYING question that will help you better understand their knowledge gaps and guide them to deeper understanding.

        Original Question: {current_question}
        Student's Response: {student_response}
        Topic: {topic}

        Requirements:
        - Base your clarifying question on the student's specific response
        - Probe deeper into concepts they mentioned or seemed uncertain about
        - Ask them to explain their reasoning step-by-step
        - Request more detailed explanation of specific parts they mentioned
        - Help identify exactly where their understanding might be unclear
        - Should be supportive and encouraging, not testing
        - Focus on understanding their thought process
        - Can ask them to elaborate on specific parts of their response
        - Can ask them to walk through their reasoning more carefully

        Generate a single, well-formed clarifying question that directly addresses their response and helps you understand their knowledge level better.
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a supportive probability instructor helping students understand concepts better. Always generate questions that are different from previous ones."},
                    {"role": "user", "content": generation_prompt}
                ],
                temperature=0.8  # Higher temperature for more variety
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"Error generating clarifying question: {e}")
            return "Can you walk me through your thinking on this step by step?"
    
    def _generate_simpler_question(self, current_question: str, topic: str, student_response: str) -> str:
        """Generate a simpler question based on the current question and student response."""
        
        # First try to find a simpler question from the question bank at current difficulty
        simpler_question = self._get_question_from_bank(topic, self.current_difficulty_level)
        if simpler_question:
            return simpler_question
        
        # Get conversation context to avoid repetition
        context = self._get_conversation_context()
        
        # If no question in bank, generate one using GPT
        generation_prompt = f"""
        Based on the student's response, generate a SIMPLER follow-up question that helps them build understanding from the basics.

        Current Question: {current_question}
        Student's Response: {student_response}
        Topic: {topic}
        Target Difficulty: {self.current_difficulty_level}
        
        Previous Questions in Conversation:
        {context}

        Requirements:
        - Make it more accessible and easier to understand
        - Focus on fundamental concepts
        - Use simpler language and examples
        - Should help build confidence
        - Base the question on what the student struggled with in their response
        - You can either:
          a) Break down the same concept into simpler parts if they found it too complex
          b) Test more basic related concepts if they showed gaps in fundamentals
          c) Use concrete examples if they struggled with abstract concepts
          d) Focus on building blocks they need to understand the original concept
        - DO NOT repeat any of the previous questions
        - Ensure the question is distinctly different from all previous questions
        - Consider what foundational knowledge they need based on their response

        Generate a single, well-formed question that helps them build understanding from where they are.
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an expert probability instructor creating accessible questions. Always generate questions that are different from previous ones."},
                    {"role": "user", "content": generation_prompt}
                ],
                temperature=0.8  # Higher temperature for more variety
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"Error generating simpler question: {e}")
            return "Let's start with a more basic version of this concept."
    
    def _get_conversation_context(self) -> str:
        """Get context of previous questions to avoid repetition."""
        if not self.conversation_history:
            return "No previous questions."
        
        context_lines = []
        for i, turn in enumerate(self.conversation_history[-3:], 1):  # Last 3 questions
            context_lines.append(f"{i}. {turn['original_question']}")
        
        return "\n".join(context_lines) if context_lines else "No previous questions."
    
    def _get_question_from_bank(self, topic: str, difficulty: str) -> Optional[str]:
        """Get a question from the bank for the given topic and difficulty level."""
        try:
            for category in self.question_bank.get("categories", []):
                if category["name"] == topic:
                    # Look for questions at the specified difficulty level
                    for question in category["questions"]:
                        if (question["difficulty"] == difficulty and 
                            question["question"] not in self.used_questions):
                            self.used_questions.add(question["question"])
                            return question["question"]
            return None
        except Exception:
            return None
    
    def select_next_questions(self, student_response: str, original_question: str, topic: str) -> str:
        """
        Public function that analyzes the student response and applies policy to select next question.
        
        Args:
            student_response: The student's response to analyze
            original_question: The original question that was asked
            topic: The topic/category of the question
            
        Returns:
            The next question to ask
        """
        # Analyze the response
        correctness_score, confidence_score = self.analyze_response(student_response, original_question, topic)
        
        # Apply policy to get next question (pass student response for clarifying questions)
        next_question = self.apply_policy(correctness_score, confidence_score, original_question, topic, student_response)
        
        # Save to conversation history
        self._save_to_history(original_question, student_response, correctness_score, confidence_score, next_question)
        
        return next_question
    
    def _save_to_history(self, original_question: str, student_response: str, 
                        correctness_score: int, confidence_score: int, next_question: str):
        """Save the conversation turn to history."""
        # Determine question type based on scores
        if confidence_score > 50 and correctness_score > 50:
            question_type = "HARDER"
        elif correctness_score >= 50 and confidence_score <= 50:
            question_type = "CLARIFYING"
        else:
            question_type = "SIMPLER"
        
        conversation_turn = {
            "original_question": original_question,
            "student_response": student_response,
            "correctness_score": correctness_score,
            "confidence_score": confidence_score,
            "next_question": next_question,
            "question_type": question_type,
            "timestamp": None  # Could add timestamp if needed
        }
        self.conversation_history.append(conversation_turn)
    
    def get_conversation_history(self) -> List[Dict]:
        """Get the complete conversation history."""
        return self.conversation_history.copy()
    
    def clear_conversation_history(self):
        """Clear the conversation history."""
        self.conversation_history = []
    
    def reset_questioning_state(self):
        """Reset the questioning policy state for a new conversation."""
        self.conversation_history = []
        self.current_difficulty_level = "Median"
        self.used_questions = set()
    
    def get_current_difficulty_level(self) -> str:
        """Get the current difficulty level."""
        return self.current_difficulty_level
    
    def get_question_bank(self) -> Dict:
        """Get the loaded question bank."""
        return self.question_bank.copy()
