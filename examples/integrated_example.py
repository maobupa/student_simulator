#!/usr/bin/env python3
"""
Integrated example showing how to use both StudentSimulator and QuestioningPolicy together.
This demonstrates the complete workflow: generating student responses and following up with
appropriate questions based on performance analysis.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from student_simulator import StudentSimulator
from questioning_policy import QuestioningPolicy


def select_topic():
    """Allow user to select from available topics."""
    topics = [
        "Foundations of Probability",
        "Core Rules and Relationships", 
        "Conditional and Compositional Rules",
        "Bayesian Inference and Applications"
    ]
    
    print("\nAvailable topics:")
    for i, topic in enumerate(topics, 1):
        print(f"{i}. {topic}")
    
    while True:
        try:
            choice = int(input(f"\nSelect a topic (1-{len(topics)}): "))
            if 1 <= choice <= len(topics):
                return topics[choice - 1]
            else:
                print(f"Please enter a number between 1 and {len(topics)}")
        except ValueError:
            print("Please enter a valid number")


def get_median_question_from_topic(policy, topic):
    """Get a median difficulty question from the specified topic."""
    return policy._get_question_from_bank(topic, "Median")


def get_mastery_levels():
    """Allow user to customize mastery levels or use defaults."""
    print("\nStudent mastery levels (0-100% for each category):")
    print("0: Foundations of Probability")
    print("1: Core Rules and Relationships")  
    print("2: Conditional and Compositional Rules")
    print("3: Bayesian Inference and Applications")
    
    use_default = input("\nUse default mastery levels? (y/n): ").lower().strip()
    
    if use_default == 'y' or use_default == 'yes':
        return [75, 60, 45, 30]  # Default values
    else:
        mastery_levels = []
        categories = [
            "Foundations of Probability",
            "Core Rules and Relationships",
            "Conditional and Compositional Rules", 
            "Bayesian Inference and Applications"
        ]
        
        for i, category in enumerate(categories):
            while True:
                try:
                    level = int(input(f"Enter mastery level for {category} (0-100): "))
                    if 0 <= level <= 100:
                        mastery_levels.append(level)
                        break
                    else:
                        print("Please enter a value between 0 and 100")
                except ValueError:
                    print("Please enter a valid number")
        
        return mastery_levels


def main():
    """Demonstrate integrated usage of StudentSimulator and QuestioningPolicy."""
    
    print("="*80)
    print("INTEGRATED STUDENT SIMULATION AND QUESTIONING POLICY DEMO")
    print("="*80)
    
    # Check if running in non-interactive mode
    import sys
    non_interactive = "--non-interactive" in sys.argv
    
    # Initialize both components
    print("\n1. Initializing components...")
    simulator = StudentSimulator()
    policy = QuestioningPolicy()
    
    # Select topic and mastery levels
    if non_interactive:
        # Use defaults for non-interactive mode
        topic = "Foundations of Probability"
        student_mastery = [75, 60, 45, 30]
        print(f"Non-interactive mode: Using topic '{topic}' and default mastery levels")
    else:
        topic = select_topic()
        student_mastery = get_mastery_levels()
    
    print(f"\nStudent mastery levels:")
    print(f"  - Foundations of Probability: {student_mastery[0]}%")
    print(f"  - Core Rules and Relationships: {student_mastery[1]}%")
    print(f"  - Conditional and Compositional Rules: {student_mastery[2]}%")
    print(f"  - Bayesian Inference and Applications: {student_mastery[3]}%")
    print(f"Selected topic: {topic}")
    print(f"Starting difficulty level: {policy.get_current_difficulty_level()}")
    
    # Get initial median question from the selected topic
    initial_question = get_median_question_from_topic(policy, topic)
    if not initial_question:
        print(f"Warning: No median questions found for topic '{topic}'. Using fallback question.")
        initial_question = f"Let's start with a question about {topic}."
    
    print(f"\n2. Initial question: {initial_question}")
    
    # Simulate conversation for several turns
    current_question = initial_question
    max_turns = 4
    
    print(f"\n3. Simulating conversation for {max_turns} turns...")
    print("Note: Clarifying questions now probe deeper into student responses!")
    print("-" * 60)
    
    for turn in range(max_turns):
        print(f"\n--- Turn {turn + 1} ---")
        print(f"Question: {current_question}")
        
        # Generate student response
        student_response = simulator.generate_response(
            question=current_question,
            topic=topic,
            mastery_levels=student_mastery
        )
        print(f"Student Response: {student_response}...")
        
        # Analyze response and get next question
        next_question = policy.select_next_questions(
            student_response=student_response,
            original_question=current_question,
            topic=topic
        )
        
        print(f"Next Question: {next_question}")
        print(f"Difficulty Level: {policy.get_current_difficulty_level()}")
        
        # Get the question type from the last conversation turn
        if policy.get_conversation_history():
            last_turn = policy.get_conversation_history()[-1]
            question_type = last_turn.get('question_type', 'UNKNOWN')
            correctness = last_turn['correctness_score']
            confidence = last_turn['confidence_score']
            
            print(f"Question Type: {question_type} QUESTION (based on scores: correctness={correctness}%, confidence={confidence}%)")
        
        # Update for next iteration
        current_question = next_question
    
    # Display final conversation history
    print(f"\n4. Final conversation history:")
    print("-" * 60)
    
    history = policy.get_conversation_history()
    for i, turn in enumerate(history, 1):
        print(f"\nTurn {i}:")
        print(f"  Original Question: {turn['original_question'][:100]}...")
        print(f"  Student Response: {turn['student_response'][:100]}...")
        print(f"  Analysis Scores - Correctness: {turn['correctness_score']}%, Confidence: {turn['confidence_score']}%")
        print(f"  Question Type: {turn.get('question_type', 'UNKNOWN')} QUESTION")
        print(f"  Next Question: {turn['next_question'][:100]}...")
    
    print(f"\n5. Summary:")
    print(f"Total conversation turns: {len(history)}")
    print(f"Final difficulty level: {policy.get_current_difficulty_level()}")
    print(f"Used questions from bank: {len(policy.used_questions)}")
    
    # Show difficulty progression
    if len(history) > 1:
        print(f"\nDifficulty progression:")
        print(f"  Started at: Median")
        print(f"  Ended at: {policy.get_current_difficulty_level()}")
    
    # Demonstrate reset functionality
    print(f"\n6. Resetting questioning policy for new conversation...")
    policy.reset_questioning_state()
    print(f"Reset difficulty level: {policy.get_current_difficulty_level()}")
    print(f"Reset conversation history length: {len(policy.get_conversation_history())}")
    
    print(f"\n" + "="*80)
    print("DEMO COMPLETED - Ready for new conversation!")
    print("="*80)


if __name__ == "__main__":
    main()
