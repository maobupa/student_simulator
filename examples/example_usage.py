#!/usr/bin/env python3
"""
Simple example showing how to use the StudentSimulator class.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from student_simulator import StudentSimulator

def main():
    # Initialize the simulator
    simulator = StudentSimulator()
    
    # Example 1: Student with high foundations but struggling with Bayes' theorem
    print("Example 1: Student with mixed mastery levels")
    print("=" * 50)
    
    mastery_levels = [85, 70, 60, 30]  # [Foundations, Core Rules, Conditional, Bayes]
    
    response = simulator.generate_response(
        question="What is the probability of rolling a 6 on a fair die?",
        topic="Basic Probability",
        mastery_levels=mastery_levels
    )
    
    print("Question: What is the probability of rolling a 6 on a fair die?")
    print("Mastery Levels:")
    categories = simulator.get_category_names()
    for i, category in enumerate(categories):
        print(f"  {category}: {mastery_levels[i]}%")
    print(f"\nStudent Response:\n{response}")
    
    print("\n" + "=" * 80 + "\n")
    
    # Example 2: Student with strong understanding across all areas
    print("Example 2: Student with strong understanding")
    print("=" * 50)
    
    mastery_levels = [95, 90, 88, 92]  # Strong across all areas
    
    response = simulator.generate_response(
        question="Explain how Bayes' theorem can be used to update probabilities with new information.",
        topic="Bayes' Theorem",
        mastery_levels=mastery_levels
    )
    
    print("Question: Explain how Bayes' theorem can be used to update probabilities with new information.")
    print("Mastery Levels:")
    for i, category in enumerate(categories):
        print(f"  {category}: {mastery_levels[i]}%")
    print(f"\nStudent Response:\n{response}")

if __name__ == "__main__":
    main()

