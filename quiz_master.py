#!/usr/bin/env python3
"""
QuizMaster - OOP Terminal Quiz Game
Run: python quiz_master.py
"""

import json
import os
import random
import sys
from typing import List

# ----------------------------
# Question class
# ----------------------------
class Question:
    def __init__(self, question_text: str, options: List[str], correct_option: int):
        self.question_text = question_text
        self.options = options
        self.correct_option = correct_option  # index (0-based)

    def is_correct(self, answer_index: int) -> bool:
        return answer_index == self.correct_option


# ----------------------------
# Quiz class
# ----------------------------
class Quiz:
    def __init__(self, category: str):
        self.category = category
        self.questions: List[Question] = []
        self.score = 0

    def load_questions(self, filepath: str):
        """Load questions from a JSON file. Expects format shown in questions.json"""
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Questions file not found: {filepath}")

        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        if self.category not in data:
            raise KeyError(f"Category '{self.category}' not found in question file.")

        loaded = 0
        for q in data[self.category]:
            # validate
            question_text = q.get("question")
            options = q.get("options")
            answer = q.get("answer")
            if question_text is None or options is None or answer is None:
                continue
            if not isinstance(options, list) or not isinstance(answer, int):
                continue
            self.questions.append(Question(question_text, options, answer))
            loaded += 1

        if loaded == 0:
            raise ValueError(f"No valid questions loaded for category '{self.category}'.")

    def start_quiz(self, shuffle: bool = False):
        """Run the quiz in the terminal"""
        if not self.questions:
            print("No questions loaded.")
            return

        if shuffle:
            random.shuffle(self.questions)

        print(f"\n--- Starting Quiz: {self.category} ---\n")
        self.score = 0

        for idx, q in enumerate(self.questions, start=1):
            print(f"Q{idx}: {q.question_text}")
            for i, opt in enumerate(q.options, start=1):
                print(f"   {i}. {opt}")

            # Input loop
            while True:
                user = input("Enter option number (or 'q' to quit): ").strip()
                if user.lower() == "q":
                    print("Quiz aborted by user.")
                    self.show_result(partial=True, answered=idx-1)
                    return
                if not user.isdigit():
                    print("Please enter a number corresponding to the option.")
                    continue
                choice = int(user) - 1
                if 0 <= choice < len(q.options):
                    break
                print("Invalid option number. Try again.")

            if q.is_correct(choice):
                print("✅ Correct!\n")
                self.score += 1
            else:
                correct_text = q.options[q.correct_option]
                print(f"❌ Wrong. Correct answer: {correct_text}\n")

        # finished all questions
        self.show_result(partial=False, answered=len(self.questions))

    def show_result(self, partial: bool = False, answered: int = 0):
        total = len(self.questions)
        print("\n--- Quiz Result ---")
        if total == 0:
            print("No questions were present in the quiz.")
            return
        print(f"Answered: {answered}/{total}")
        print(f"Score: {self.score}/{total}")
        percent = (self.score / total) * 100
        print(f"Percentage: {percent:.2f}%")

        # Feedback
        if percent == 100:
            print("🌟 Excellent! Perfect score!")
        elif percent >= 80:
            print("👍 Great job!")
        elif percent >= 50:
            print("🙂 Not bad — keep practicing!")
        else:
            print("💪 Try again — you'll improve!")

        if partial:
            print("\n(Partial result shown — quiz was quit early.)")


# ----------------------------
# QuizManager class
# ----------------------------
class QuizManager:
    def __init__(self, question_file: str = "questions.json"):
        self.question_file = question_file

    def list_categories(self) -> List[str]:
        if not os.path.exists(self.question_file):
            raise FileNotFoundError(f"Questions file not found: {self.question_file}")
        with open(self.question_file, "r", encoding="utf-8") as f:
            data = json.load(f)
        return list(data.keys())

    def run(self):
        try:
            categories = self.list_categories()
        except Exception as e:
            print(f"Error: {e}")
            return

        if not categories:
            print("No categories found in questions file.")
            return

        print("\n--- Welcome to QuizMaster ---")
        print("Available Categories:")
        for i, c in enumerate(categories, start=1):
            print(f" {i}. {c}")

        # pick category
        while True:
            choice = input("Choose a category number (or 'q' to quit): ").strip()
            if choice.lower() == "q":
                print("Goodbye.")
                return
            if not choice.isdigit():
                print("Please enter a valid number.")
                continue
            idx = int(choice) - 1
            if 0 <= idx < len(categories):
                selected = categories[idx]
                break
            print("Invalid choice. Try again.")

        quiz = Quiz(selected)
        try:
            quiz.load_questions(self.question_file)
        except Exception as e:
            print(f"Failed to load questions: {e}")
            return

        # ask whether to shuffle
        shuffle_choice = input("Shuffle questions? (y/N): ").strip().lower()
        shuffle = shuffle_choice == "y"

        quiz.start_quiz(shuffle=shuffle)


if __name__ == "__main__":
    manager = QuizManager("questions.json")
    manager.run()
