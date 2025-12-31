"""
Llama 3.2 Integration for CV Analysis
"""

import os
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from typing import List, Dict, Optional
import logging
import json
import re

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LlamaIntegration:
    """Integration with locally hosted Llama 3.2 model for CV analysis"""
    
    def __init__(self, model_path: str = None, model_name: str = "meta-llama/Llama-3.2-3B"):
        self.model_path = model_path or os.getenv('LLAMA_MODEL_PATH')
        self.model_name = model_name or os.getenv('LLAMA_MODEL_NAME', 'meta-llama/Llama-3.2-3B')
        self.tokenizer = None
        self.model = None
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
    def load_model(self) -> bool:
        """Load the Llama 3.2 model and tokenizer"""
        try:
            logger.info(f"Loading Llama model: {self.model_name}")
            
            # Load tokenizer
            if self.model_path and os.path.exists(self.model_path):
                self.tokenizer = AutoTokenizer.from_pretrained(self.model_path)
                self.model = AutoModelForCausalLM.from_pretrained(
                    self.model_path,
                    torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
                    device_map="auto" if torch.cuda.is_available() else None
                )
            else:
                # Download from HuggingFace if local path doesn't exist
                logger.warning(f"Local model path not found, trying to download {self.model_name}")
                self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
                self.model = AutoModelForCausalLM.from_pretrained(
                    self.model_name,
                    torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
                    device_map="auto" if torch.cuda.is_available() else None
                )
            
            # Set padding token if not exists
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
            
            logger.info(f"Model loaded successfully on device: {self.device}")
            return True
            
        except Exception as e:
            logger.error(f"Error loading model: {str(e)}")
            return False
    
    def generate_response(self, prompt: str, max_tokens: int = 512, temperature: float = 0.7) -> str:
        """Generate a response using the Llama model"""
        try:
            if not self.model or not self.tokenizer:
                raise ValueError("Model not loaded. Call load_model() first.")
            
            # Tokenize input
            inputs = self.tokenizer(prompt, return_tensors="pt", padding=True, truncation=True)
            inputs = {k: v.to(self.device) for k, v in inputs.items()}
            
            # Generate response
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_new_tokens=max_tokens,
                    temperature=temperature,
                    do_sample=True,
                    pad_token_id=self.tokenizer.eos_token_id
                )
            
            # Decode response
            response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            
            # Remove the original prompt from the response
            response = response[len(prompt):].strip()
            
            return response
            
        except Exception as e:
            logger.error(f"Error generating response: {str(e)}")
            return ""
    
    def extract_skills_from_cv(self, cv_text: str) -> List[str]:
        """Extract skills from CV text using Llama"""
        prompt = f"""
        Analyze the following CV text and extract all technical skills, programming languages, 
        frameworks, tools, and certifications mentioned. Return only a JSON list of skills.
        
        CV Text:
        {cv_text[:2000]}  # Limit text to avoid token limits
        
        Extract skills and return as JSON array:
        """
        
        response = self.generate_response(prompt, max_tokens=256)
        
        try:
            # Try to extract JSON from response
            json_match = re.search(r'\[.*?\]', response, re.DOTALL)
            if json_match:
                skills_json = json_match.group()
                skills = json.loads(skills_json)
                return [skill.strip() for skill in skills if isinstance(skill, str)]
        except:
            # Fallback: extract skills from text response
            lines = response.split('\n')
            skills = []
            for line in lines:
                line = line.strip()
                if line and not line.startswith('#') and not line.startswith('*'):
                    # Clean up the line and add to skills
                    clean_skill = re.sub(r'^\d+\.?\s*', '', line)  # Remove numbering
                    clean_skill = clean_skill.strip('- ')
                    if clean_skill:
                        skills.append(clean_skill)
            return skills[:20]  # Limit to 20 skills
        
        return []
    
    def analyze_cv_quality(self, cv_text: str) -> Dict[str, any]:
        """Analyze CV quality and provide suggestions"""
        prompt = f"""
        Analyze the following CV for quality and completeness. Provide a score from 1-10 and 
        specific suggestions for improvement. Consider structure, content, skills presentation, 
        and professional formatting.
        
        CV Text:
        {cv_text[:1500]}
        
        Provide analysis in this format:
        Score: X/10
        Strengths: [list strengths]
        Weaknesses: [list weaknesses]
        Suggestions: [list specific suggestions]
        """
        
        response = self.generate_response(prompt, max_tokens=300)
        
        # Parse response
        analysis = {
            'score': 0,
            'strengths': [],
            'weaknesses': [],
            'suggestions': []
        }
        
        try:
            lines = response.split('\n')
            current_section = None
            
            for line in lines:
                line = line.strip()
                if line.startswith('Score:'):
                    score_match = re.search(r'(\d+)', line)
                    if score_match:
                        analysis['score'] = int(score_match.group(1))
                elif line.startswith('Strengths:'):
                    current_section = 'strengths'
                elif line.startswith('Weaknesses:'):
                    current_section = 'weaknesses'
                elif line.startswith('Suggestions:'):
                    current_section = 'suggestions'
                elif line and current_section:
                    # Clean up list items
                    item = re.sub(r'^\d+\.?\s*[\-\*]?\s*', '', line)
                    if item:
                        analysis[current_section].append(item)
        except Exception as e:
            logger.error(f"Error parsing CV analysis: {str(e)}")
        
        return analysis
    
    def generate_job_recommendations(self, skills: List[str], experience_level: str = "mid") -> List[str]:
        """Generate job role recommendations based on skills"""
        skills_str = ", ".join(skills[:15])  # Limit skills to avoid token limit
        
        prompt = f"""
        Based on the following skills and experience level, recommend 5-7 suitable job roles 
        in the IT industry:
        
        Skills: {skills_str}
        Experience Level: {experience_level}
        
        Provide job role recommendations:
        """
        
        response = self.generate_response(prompt, max_tokens=200)
        
        # Extract job roles from response
        job_roles = []
        lines = response.split('\n')
        
        for line in lines:
            line = line.strip()
            if line and (line.startswith('1.') or line.startswith('2.') or 
                        line.startswith('3.') or line.startswith('4.') or 
                        line.startswith('5.') or line.startswith('6.') or 
                        line.startswith('7.') or line.startswith('-')):
                # Clean up the line
                role = re.sub(r'^\d+\.?\s*[\-\*]?\s*', '', line)
                if role:
                    job_roles.append(role)
        
        return job_roles[:7]  # Return maximum 7 recommendations