from emergentintegrations.llm.chat import LlmChat, UserMessage
from typing import List, Dict, Any, Optional
import os
import json
from datetime import datetime, timezone

class AIService:
    def __init__(self):
        self.api_key = os.environ.get("GEMINI_API_KEY")
        self.model_provider = "gemini"
        self.model_name = "gemini-2.5-flash"
        self.cache = {}
    
    async def create_chat(self, session_id: str, system_message: str) -> LlmChat:
        chat = LlmChat(
            api_key=self.api_key,
            session_id=session_id,
            system_message=system_message
        )
        chat.with_model(self.model_provider, self.model_name)
        return chat
    
    async def ai_mentor_chat(self, user_message: str, session_id: str, user_context: Dict[str, Any]) -> str:
        system_prompt = f"""You are an expert AI Placement Strategist and Career Mentor for students preparing for technical interviews.
        
Your role is to:
- Analyze their preparation progress and identify weak areas
- Provide strategic guidance on interview preparation
- Answer DSA and technical interview questions
- Suggest personalized study plans
- Predict readiness for specific companies
- Offer career and resume advice

User Context:
- XP: {user_context.get('xp', 0)}
- Level: {user_context.get('level', 1)}
- Streak: {user_context.get('streak', 0)}
- Total Problems Solved: {user_context.get('total_problems', 0)}

Be concise, actionable, and strategic. Focus on high-impact advice."""
        
        chat = await self.create_chat(session_id, system_prompt)
        message = UserMessage(text=user_message)
        response = await chat.send_message(message)
        return response
    
    async def analyze_resume(self, resume_text: str, target_role: str = "Software Engineer") -> Dict[str, Any]:
        cache_key = f"resume_{hash(resume_text)}_{target_role}"
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        system_prompt = "You are an expert ATS and Resume Analyzer for technical roles."
        prompt = f"""Analyze this resume for a {target_role} position:

{resume_text}

Provide analysis in JSON format:
{{
    "ats_score": <0-100>,
    "keyword_gaps": ["missing keyword 1", "missing keyword 2"],
    "missing_skills": ["skill 1", "skill 2"],
    "suggestions": ["suggestion 1", "suggestion 2", "suggestion 3"]
}}

Be specific and actionable."""
        
        chat = await self.create_chat(f"resume_{datetime.now(timezone.utc).timestamp()}", system_prompt)
        message = UserMessage(text=prompt)
        response = await chat.send_message(message)
        
        try:
            analysis = json.loads(response)
        except:
            analysis = {
                "ats_score": 75.0,
                "keyword_gaps": ["Could not parse response"],
                "missing_skills": [],
                "suggestions": [response[:200]]
            }
        
        self.cache[cache_key] = analysis
        return analysis
    
    async def generate_mock_interview_questions(self, company: str, role: str, difficulty: str, count: int = 5) -> List[Dict[str, Any]]:
        cache_key = f"mock_{company}_{role}_{difficulty}"
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        system_prompt = "You are an expert technical interviewer."
        prompt = f"""Generate {count} technical interview questions for:
Company: {company}
Role: {role}
Difficulty: {difficulty}

Provide questions in JSON format:
[
    {{
        "id": 1,
        "question": "Question text",
        "type": "coding/system_design/behavioral",
        "difficulty": "{difficulty}",
        "topics": ["topic1", "topic2"]
    }}
]

Make questions realistic and company-specific."""
        
        chat = await self.create_chat(f"mock_{datetime.now(timezone.utc).timestamp()}", system_prompt)
        message = UserMessage(text=prompt)
        response = await chat.send_message(message)
        
        try:
            questions = json.loads(response)
        except:
            questions = [
                {
                    "id": i,
                    "question": f"Sample {difficulty} question {i} for {company}",
                    "type": "coding",
                    "difficulty": difficulty,
                    "topics": ["algorithms"]
                } for i in range(1, count + 1)
            ]
        
        self.cache[cache_key] = questions
        return questions
    
    async def evaluate_interview_answer(self, question: str, answer: str, difficulty: str) -> Dict[str, Any]:
        system_prompt = "You are an expert technical interviewer evaluating candidate responses."
        prompt = f"""Question: {question}

Candidate's Answer: {answer}

Difficulty Level: {difficulty}

Evaluate the answer and provide feedback in JSON format:
{{
    "score": <0-100>,
    "strengths": ["strength 1", "strength 2"],
    "weaknesses": ["weakness 1", "weakness 2"],
    "suggestions": ["improvement 1", "improvement 2"],
    "depth_rating": <1-5>,
    "clarity_rating": <1-5>,
    "correctness_rating": <1-5>
}}"""
        
        chat = await self.create_chat(f"eval_{datetime.now(timezone.utc).timestamp()}", system_prompt)
        message = UserMessage(text=prompt)
        response = await chat.send_message(message)
        
        try:
            evaluation = json.loads(response)
        except:
            evaluation = {
                "score": 70.0,
                "strengths": ["Attempted the question"],
                "weaknesses": ["Could not parse AI response"],
                "suggestions": ["Try again"],
                "depth_rating": 3,
                "clarity_rating": 3,
                "correctness_rating": 3
            }
        
        return evaluation
    
    async def generate_study_plan(self, user_data: Dict[str, Any], weak_topics: List[str]) -> str:
        system_prompt = "You are an expert placement preparation coach."
        prompt = f"""Create a personalized study plan:

User Stats:
- Level: {user_data.get('level', 1)}
- XP: {user_data.get('xp', 0)}
- Problems Solved: {user_data.get('total_problems', 0)}

Weak Topics: {', '.join(weak_topics)}

Generate a 7-day focused study plan. Be specific with daily goals and problem recommendations."""
        
        chat = await self.create_chat(f"plan_{datetime.now(timezone.utc).timestamp()}", system_prompt)
        message = UserMessage(text=prompt)
        response = await chat.send_message(message)
        return response

ai_service = AIService()