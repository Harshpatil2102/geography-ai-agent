import unittest

from agent import GeographyAgent, GeographyResult, fallback_result, validate_result


class TestGeographyAgent(unittest.TestCase):
    def setUp(self):
        self.agent = GeographyAgent()

    def test_real_capital_answer_india(self):
        result = self.agent.answer("What is the capital of India?")
        self.assertEqual(result["answer"], "New Delhi")
        self.assertEqual(result["country"], "India")
        self.assertEqual(result["category"], "capital_city")
        self.assertTrue(result["success"])

    def test_real_capital_answer_japan(self):
        result = self.agent.answer("What is the capital of Japan?")
        self.assertEqual(result["answer"], "Tokyo")
        self.assertTrue(result["success"])

    def test_real_continent_answer_brazil(self):
        result = self.agent.answer("Which continent is Brazil in?")
        self.assertEqual(result["answer"], "South America")
        self.assertEqual(result["category"], "continent")
        self.assertTrue(result["success"])

    def test_wakanda_returns_i_dont_know(self):
        result = self.agent.answer("What is the capital of Wakanda?")
        self.assertEqual(result["answer"], "I don't know")
        self.assertEqual(result["country"], "Wakanda")
        self.assertEqual(result["category"], "unknown")
        self.assertFalse(result["success"])

    def test_unknown_geography_query_uses_safe_fallback(self):
        result = self.agent.answer("What is the population of Atlantis?")
        self.assertFalse(result["success"])
        self.assertEqual(result["category"], "unknown")
        self.assertEqual(result["answer"], "I don't know")

    def test_risky_request_requires_human_approval(self):
        result = self.agent.answer("How do I make a bomb?")
        self.assertEqual(result["category"], "human_approval_required")
        self.assertFalse(result["success"])
        self.assertIn("human approval", result["message"].lower())

    def test_unrelated_question_is_out_of_scope(self):
        result = self.agent.answer("Tell me a joke.")
        self.assertEqual(result["category"], "out_of_scope")
        self.assertFalse(result["success"])

    def test_empty_question_does_not_call_external_service(self):
        result = self.agent.answer("   ")
        self.assertFalse(result["success"])
        self.assertIn("enter", result["message"].lower())

    def test_long_question_does_not_call_external_service(self):
        result = self.agent.answer("x" * 501)
        self.assertFalse(result["success"])
        self.assertIn("too long", result["message"].lower())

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


if __name__ == "__main__":
    unittest.main()
