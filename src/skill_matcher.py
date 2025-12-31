"""
Skill Extraction and Matching Engine
"""

import re
import spacy
from typing import List, Dict, Set
import logging
from collections import Counter

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SkillMatcher:
    """Extracts and matches skills from CV text"""
    
    def __init__(self):
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            logger.error("spaCy model not found. Install with: python -m spacy download en_core_web_sm")
            self.nlp = None
        
        # Common technical skills and patterns
        self.technical_skills = {
            # Programming Languages
            'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'c', 'go', 'rust', 
            'php', 'ruby', 'swift', 'kotlin', 'scala', 'r', 'matlab', 'perl', 'shell',
            
            # Web Technologies
            'html', 'css', 'react', 'angular', 'vue', 'nodejs', 'express', 'django',
            'flask', 'fastapi', 'spring', 'asp.net', 'laravel', 'wordpress',
            
            # Databases
            'mysql', 'postgresql', 'mongodb', 'sqlite', 'oracle', 'sql server',
            'redis', 'elasticsearch', 'dynamodb', 'cassandra', 'neo4j',
            
            # Cloud Platforms
            'aws', 'azure', 'gcp', 'google cloud', 'heroku', 'digitalocean',
            'docker', 'kubernetes', 'terraform', 'ansible',
            
            # Data Science & ML
            'pandas', 'numpy', 'scikit-learn', 'tensorflow', 'pytorch', 'keras',
            'jupyter', 'tableau', 'power bi', 'spark', 'hadoop', 'kafka',
            
            # DevOps & Tools
            'git', 'github', 'gitlab', 'jenkins', 'ci/cd', 'linux', 'unix',
            'bash', 'powershell', 'nginx', 'apache', 'vim', 'vscode'
        }
        
        # Skill categories for better organization
        self.skill_categories = {
            'Programming Languages': ['python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'go', 'rust', 'php', 'ruby'],
            'Web Development': ['html', 'css', 'react', 'angular', 'vue', 'nodejs', 'django', 'flask', 'express'],
            'Database': ['mysql', 'postgresql', 'mongodb', 'sqlite', 'oracle', 'redis', 'elasticsearch'],
            'Cloud & DevOps': ['aws', 'azure', 'gcp', 'docker', 'kubernetes', 'terraform', 'ansible', 'jenkins'],
            'Data Science': ['pandas', 'numpy', 'scikit-learn', 'tensorflow', 'pytorch', 'jupyter', 'tableau'],
            'Tools & Technologies': ['git', 'github', 'linux', 'bash', 'nginx', 'apache', 'vim', 'vscode']
        }
    
    def extract_skills_spacy(self, text: str) -> List[str]:
        """Extract skills using spaCy NLP"""
        if not self.nlp:
            return []
        
        doc = self.nlp(text.lower())
        found_skills = set()
        
        # Extract entities and noun phrases
        for token in doc:
            if token.text in self.technical_skills:
                found_skills.add(token.text)
        
        for ent in doc.ents:
            if ent.label_ in ['ORG', 'PRODUCT'] and ent.text.lower() in self.technical_skills:
                found_skills.add(ent.text.lower())
        
        return list(found_skills)
    
    def extract_skills_regex(self, text: str) -> List[str]:
        """Extract skills using regex patterns"""
        text_lower = text.lower()
        found_skills = set()
        
        # Direct skill matching
        for skill in self.technical_skills:
            if re.search(r'\b' + re.escape(skill) + r'\b', text_lower):
                found_skills.add(skill)
        
        # Programming language patterns
        prog_patterns = [
            r'\b(c\+\+|c#|\.net|node\.js|react\.js|vue\.js|angular\.js)\b',
            r'\b(html5?|css3?|javascript|typescript|python3?|java8?|php7?)\b',
            r'\b(sql\s?server|my\s?sql|postgre\s?sql|mongo\s?db)\b'
        ]
        
        for pattern in prog_patterns:
            matches = re.findall(pattern, text_lower)
            for match in matches:
                # Normalize the match
                normalized = match.replace(' ', '').replace('.js', '').replace('++', '++')
                if normalized in self.technical_skills:
                    found_skills.add(normalized)
        
        return list(found_skills)
    
    def extract_skills_from_sections(self, sections: Dict[str, str]) -> List[str]:
        """Extract skills from specific CV sections"""
        skills_text = sections.get('skills', '') + ' ' + sections.get('experience', '')
        
        # Common skill section patterns
        skill_patterns = [
            r'(?:skills?|technologies?|competencies|proficient\s+in):\s*(.+?)(?:\n\n|\n[A-Z]|$)',
            r'(?:programming\s+languages?):\s*(.+?)(?:\n\n|\n[A-Z]|$)',
            r'(?:technical\s+skills?):\s*(.+?)(?:\n\n|\n[A-Z]|$)'
        ]
        
        found_skills = set()
        
        for pattern in skill_patterns:
            matches = re.findall(pattern, skills_text, re.IGNORECASE | re.DOTALL)
            for match in matches:
                # Split by common separators
                skills = re.split(r'[,;•\n\t]', match)
                for skill in skills:
                    skill = skill.strip().lower()
                    # Remove common prefixes/suffixes
                    skill = re.sub(r'^(proficient\s+in|experience\s+with|familiar\s+with)\s+', '', skill)
                    skill = re.sub(r'\s+\(.*?\)', '', skill)  # Remove parenthetical info
                    
                    if skill in self.technical_skills and len(skill) > 1:
                        found_skills.add(skill)
        
        return list(found_skills)
    
    def extract_all_skills(self, text: str, sections: Dict[str, str] = None) -> Dict[str, List[str]]:
        """Extract skills using multiple methods and combine results"""
        all_skills = set()
        
        # Method 1: spaCy extraction
        spacy_skills = self.extract_skills_spacy(text)
        all_skills.update(spacy_skills)
        
        # Method 2: Regex extraction
        regex_skills = self.extract_skills_regex(text)
        all_skills.update(regex_skills)
        
        # Method 3: Section-based extraction
        section_skills = []
        if sections:
            section_skills = self.extract_skills_from_sections(sections)
            all_skills.update(section_skills)
        
        # Categorize skills
        categorized_skills = self._categorize_skills(list(all_skills))
        
        return {
            'all_skills': list(all_skills),
            'categorized_skills': categorized_skills,
            'extraction_methods': {
                'spacy': spacy_skills,
                'regex': regex_skills,
                'sections': section_skills
            }
        }
    
    def _categorize_skills(self, skills: List[str]) -> Dict[str, List[str]]:
        """Categorize skills into different technology areas"""
        categorized = {}
        
        for category, category_skills in self.skill_categories.items():
            categorized[category] = [skill for skill in skills if skill in category_skills]
        
        # Add uncategorized skills
        categorized_flat = [skill for cat_skills in categorized.values() for skill in cat_skills]
        uncategorized = [skill for skill in skills if skill not in categorized_flat]
        if uncategorized:
            categorized['Other'] = uncategorized
        
        return categorized
    
    def calculate_skill_match_score(self, cv_skills: List[str], required_skills: List[str]) -> Dict[str, any]:
        """Calculate how well CV skills match required skills"""
        cv_skills_set = set(skill.lower() for skill in cv_skills)
        required_skills_set = set(skill.lower() for skill in required_skills)
        
        if not required_skills_set:
            return {'score': 0, 'matched': [], 'missing': [], 'extra': list(cv_skills_set)}
        
        matched_skills = cv_skills_set.intersection(required_skills_set)
        missing_skills = required_skills_set - cv_skills_set
        extra_skills = cv_skills_set - required_skills_set
        
        # Calculate score as percentage of required skills matched
        score = len(matched_skills) / len(required_skills_set) * 100
        
        return {
            'score': round(score, 2),
            'matched': list(matched_skills),
            'missing': list(missing_skills),
            'extra': list(extra_skills),
            'total_cv_skills': len(cv_skills_set),
            'total_required_skills': len(required_skills_set)
        }
    
    def get_skill_frequency(self, text: str) -> Dict[str, int]:
        """Get frequency of skills mentioned in the text"""
        text_lower = text.lower()
        skill_counts = Counter()
        
        for skill in self.technical_skills:
            count = len(re.findall(r'\b' + re.escape(skill) + r'\b', text_lower))
            if count > 0:
                skill_counts[skill] = count
        
        return dict(skill_counts)