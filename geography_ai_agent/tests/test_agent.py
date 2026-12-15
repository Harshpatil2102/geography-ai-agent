import unittest
from agent import GeographyAgent, GeographyResult, fallback_result, validate_result

class TestGeographyAgent(unittest.TestCase):
    def test_valid_capital_result(self):
        data = {
            "question": "What is the capital of India?",
            "answer": "New Delhi",
            "country": "India",
            "category": "capital_city",
            "success": True,
            "message": "New Delhi is the capital of India."
        }
        result = validate_result(data)
        self.assertEqual(result["answer"], "New Delhi")
        self.assertTrue(result["success"])

    def test_fallback_is_valid_structure(self):
        result = fallback_result("", "Please enter a geography question.")
        validated = GeographyResult.model_validate(result)
        self.assertFalse(validated.success)
        self.assertIsNone(validated.answer)

    def test_invalid_category_is_rejected(self):
        data = {
            "question": "Test", "answer": "X", "country": "Y",
            "category": "sports", "success": True, "message": "Test"
        }
        with self.assertRaises(Exception):
            validate_result(data)

    def test_empty_question_does_not_call_api(self):
        agent = GeographyAgent()
        result = agent.answer("   ")
        self.assertFalse(result["success"])
        self.assertIn("enter", result["message"].lower())

    def test_long_question_does_not_call_api(self):
        agent = GeographyAgent()
        result = agent.answer("x" * 501)
        self.assertFalse(result["success"])
        self.assertIn("too long", result["message"].lower())

if __name__ == "__main__":
    unittest.main()
