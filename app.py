#!/usr/bin/env python3
"""
Flask backend for Student Simulator web application.
"""

import json
import random
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from student_simulator import StudentSimulator
from questioning_policy import QuestioningPolicy

app = Flask(__name__)
CORS(app)  # Enable CORS for React frontend

# Initialize the student simulator
simulator = StudentSimulator()

# Disable caching for development to avoid initial 304s
@app.after_request
def add_no_cache_headers(response):
    response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response

# Load questions from JSON file
def load_questions():
    """Load questions from questions.json file."""
    try:
        with open('data/questions.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return None

@app.route('/api/categories', methods=['GET'])
def get_categories():
    """Get concept categories and their details."""
    try:
        categories = simulator.get_concept_categories()
        category_names = simulator.get_category_names()
        
        return jsonify({
            'success': True,
            'categories': categories,
            'category_names': category_names
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/questions/random', methods=['POST'])
def get_random_question():
    """Get a random question from any topic and difficulty."""
    try:
        data = request.get_json()
        mastery_levels = data.get('mastery_levels', [])
        
        if len(mastery_levels) != 4:
            return jsonify({
                'success': False,
                'error': 'Must provide exactly 4 mastery levels'
            }), 400
        
        questions_data = load_questions()
        if not questions_data:
            return jsonify({
                'success': False,
                'error': 'Questions file not found'
            }), 500
        
        # Collect all questions from all categories
        all_questions = []
        for category in questions_data['categories']:
            for question in category['questions']:
                all_questions.append({
                    'question': question['question'],
                    'topic': category['name'],
                    'difficulty': question['difficulty'],
                    'answer': question['answer']
                })
        
        # Randomly select one question
        selected_question = random.choice(all_questions)
        
        # Generate student response
        response = simulator.generate_response(
            question=selected_question['question'],
            topic=selected_question['topic'],
            mastery_levels=mastery_levels
        )
        
        return jsonify({
            'success': True,
            'question': selected_question,
            'student_response': response
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/questions/select', methods=['POST'])
def get_selected_question():
    """Get a specific question by topic and difficulty."""
    try:
        data = request.get_json()
        mastery_levels = data.get('mastery_levels', [])
        topic = data.get('topic')
        difficulty = data.get('difficulty')
        
        if len(mastery_levels) != 4:
            return jsonify({
                'success': False,
                'error': 'Must provide exactly 4 mastery levels'
            }), 400
        
        if not topic or not difficulty:
            return jsonify({
                'success': False,
                'error': 'Must provide topic and difficulty'
            }), 400
        
        questions_data = load_questions()
        if not questions_data:
            return jsonify({
                'success': False,
                'error': 'Questions file not found'
            }), 500
        
        # Find the specific question
        selected_question = None
        for category in questions_data['categories']:
            if category['name'] == topic:
                for question in category['questions']:
                    if question['difficulty'] == difficulty:
                        selected_question = {
                            'question': question['question'],
                            'topic': category['name'],
                            'difficulty': question['difficulty'],
                            'answer': question['answer']
                        }
                        break
                break
        
        if not selected_question:
            return jsonify({
                'success': False,
                'error': f'Question not found for topic "{topic}" and difficulty "{difficulty}"'
            }), 404
        
        # Generate student response
        response = simulator.generate_response(
            question=selected_question['question'],
            topic=selected_question['topic'],
            mastery_levels=mastery_levels
        )
        
        return jsonify({
            'success': True,
            'question': selected_question,
            'student_response': response
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/oral-exam/start', methods=['POST'])
def start_oral_exam():
    """Start an oral exam session with a random topic."""
    try:
        data = request.get_json()
        mastery_levels = data.get('mastery_levels', [])
        
        if len(mastery_levels) != 4:
            return jsonify({
                'success': False,
                'error': 'Must provide exactly 4 mastery levels'
            }), 400
        
        questions_data = load_questions()
        if not questions_data:
            return jsonify({
                'success': False,
                'error': 'Questions file not found'
            }), 500
        
        # Randomly select a topic
        selected_category = random.choice(questions_data['categories'])
        topic_name = selected_category['name']
        
        # Get questions for this topic in difficulty order
        easy_question = None
        median_question = None
        difficult_question = None
        
        for question in selected_category['questions']:
            if question['difficulty'] == 'Easy':
                easy_question = question
            elif question['difficulty'] == 'Median':
                median_question = question
            elif question['difficulty'] == 'Difficult':
                difficult_question = question
        
        # Create exam session
        exam_session = {
            'topic': topic_name,
            'mastery_levels': mastery_levels,
            'questions': {
                'easy': easy_question,
                'median': median_question,
                'difficult': difficult_question
            },
            'current_stage': 'easy',
            'completed_stages': []
        }
        
        return jsonify({
            'success': True,
            'exam_session': exam_session
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/oral-exam/question', methods=['POST'])
def get_oral_exam_question():
    """Get the current question for an oral exam session."""
    try:
        data = request.get_json()
        exam_session = data.get('exam_session')
        stage = data.get('stage')  # 'easy', 'median', 'difficult'
        
        if not exam_session or not stage:
            return jsonify({
                'success': False,
                'error': 'Must provide exam_session and stage'
            }), 400
        
        # Get the question for the current stage
        question_data = exam_session['questions'].get(stage)
        if not question_data:
            return jsonify({
                'success': False,
                'error': f'No question found for stage: {stage}'
            }), 404
        
        # Format the question
        question = {
            'question': question_data['question'],
            'topic': exam_session['topic'],
            'difficulty': question_data['difficulty'],
            'answer': question_data['answer']
        }
        
        # Generate student response
        response = simulator.generate_response(
            question=question['question'],
            topic=question['topic'],
            mastery_levels=exam_session['mastery_levels']
        )
        
        return jsonify({
            'success': True,
            'question': question,
            'student_response': response,
            'stage': stage
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/questions/list', methods=['GET'])
def get_questions_list():
    """Get all available questions organized by topic and difficulty."""
    try:
        questions_data = load_questions()
        if not questions_data:
            return jsonify({
                'success': False,
                'error': 'Questions file not found'
            }), 500
        
        # Organize questions by topic and difficulty
        organized_questions = {}
        for category in questions_data['categories']:
            topic_name = category['name']
            organized_questions[topic_name] = {
                'easy': [],
                'median': [],
                'difficult': []
            }
            
            for question in category['questions']:
                difficulty = question['difficulty'].lower()
                if difficulty in organized_questions[topic_name]:
                    organized_questions[topic_name][difficulty].append({
                        'question': question['question'],
                        'answer': question['answer']
                    })
        
        return jsonify({
            'success': True,
            'questions': organized_questions
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/adaptive-exam/start', methods=['POST'])
def start_adaptive_exam():
    """Start an adaptive oral exam: pick a random topic and return the first median question + student response."""
    try:
        data = request.get_json()
        mastery_levels = data.get('mastery_levels', [])
        total_turns = data.get('total_turns', 3)

        if len(mastery_levels) != 4:
            return jsonify({'success': False, 'error': 'Must provide exactly 4 mastery levels'}), 400

        questions_data = load_questions()
        if not questions_data:
            return jsonify({'success': False, 'error': 'Questions file not found'}), 500

        # Pick a random topic and find a median difficulty question
        selected_category = random.choice(questions_data['categories'])
        topic_name = selected_category['name']

        initial_question = None
        for question in selected_category['questions']:
            if question['difficulty'] == 'Median':
                initial_question = question['question']
                break
        if not initial_question:
            initial_question = selected_category['questions'][0]['question']

        # Generate the first student response
        student_response = simulator.generate_response(
            question=initial_question,
            topic=topic_name,
            mastery_levels=mastery_levels
        )

        return jsonify({
            'success': True,
            'topic': topic_name,
            'question': initial_question,
            'student_response': student_response,
            'total_turns': total_turns
        })

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/adaptive-exam/next', methods=['POST'])
def next_adaptive_exam():
    """
    Analyze the student's last response using QuestioningPolicy, generate the next
    adaptive question, and return a new student response to that question.
    """
    try:
        data = request.get_json()
        mastery_levels = data.get('mastery_levels', [])
        topic = data.get('topic')
        question = data.get('question')
        student_response = data.get('student_response')
        # All questions asked so far (used to prevent repetition across turns)
        previous_questions = data.get('previous_questions', [])
        # Difficulty level at the end of the previous turn (default: Median for the first call)
        current_difficulty = data.get('current_difficulty', 'Median')

        if len(mastery_levels) != 4:
            return jsonify({'success': False, 'error': 'Must provide exactly 4 mastery levels'}), 400
        if not all([topic, question, student_response]):
            return jsonify({'success': False, 'error': 'Must provide topic, question, and student_response'}), 400

        # Run the questioning policy to analyze the response and pick the next question
        policy = QuestioningPolicy()

        # Restore the difficulty level reached at the end of the previous turn so that
        # _update_difficulty_level() progresses from the correct starting point rather
        # than always resetting to Median.
        policy.current_difficulty_level = current_difficulty

        # Seed the policy with all previously asked questions so it can avoid repeating them.
        # used_questions prevents the question bank from re-serving the same question.
        # conversation_history gives _get_conversation_context() the context it needs when
        # falling back to GPT generation.
        for q in previous_questions:
            policy.used_questions.add(q)
            policy.conversation_history.append({'original_question': q})

        next_question = policy.select_next_questions(student_response, question, topic)

        history = policy.get_conversation_history()
        last_turn = history[-1] if history else {}

        analysis = {
            'correctness': last_turn.get('correctness_score', 0),
            'confidence': last_turn.get('confidence_score', 0),
            'question_type': last_turn.get('question_type', 'UNKNOWN'),
            'next_difficulty': policy.get_current_difficulty_level()
        }

        # Generate the student response to the next question
        next_student_response = simulator.generate_response(
            question=next_question,
            topic=topic,
            mastery_levels=mastery_levels
        )

        return jsonify({
            'success': True,
            'analysis': analysis,
            'next_question': next_question,
            'next_student_response': next_student_response
        })

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/frontend/<path:filename>')
def serve_frontend(filename):
    """Serve the frontend HTML file."""
    return send_from_directory('frontend', filename)

@app.route('/')
def index():
    """Redirect to frontend."""
    return send_from_directory('frontend', 'index.html')

if __name__ == '__main__':
    app.run(debug=True, port=5000)
