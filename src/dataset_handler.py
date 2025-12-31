"""
HuggingFace Dataset Handler for IT Job Roles and Skills
"""

import os
import pandas as pd
from datasets import load_dataset
from typing import Dict, List, Set
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatasetHandler:
    """Handles loading and processing of the IT Job Roles Skills Certifications Dataset"""
    
    def __init__(self, dataset_name: str = "NxtGenIntern/IT_Job_Roles_Skills_Certifications_Dataset"):
        self.dataset_name = dataset_name
        self.dataset = None
        self.job_roles_df = None
        self.skills_set = set()
        self.certifications_set = set()
        self.job_roles_mapping = {}
        
    def load_dataset(self) -> bool:
        """Load the HuggingFace dataset"""
        try:
            logger.info(f"Loading dataset: {self.dataset_name}")
            self.dataset = load_dataset(self.dataset_name)
            
            # Convert to pandas DataFrame for easier processing
            self.job_roles_df = pd.DataFrame(self.dataset['train'])
            
            logger.info(f"Dataset loaded successfully with {len(self.job_roles_df)} records")
            self._preprocess_data()
            return True
            
        except Exception as e:
            logger.error(f"Error loading dataset: {str(e)}")
            return False
    
    def _preprocess_data(self):
        """Preprocess the dataset to extract skills, certifications, and job roles"""
        logger.info("Preprocessing dataset...")
        
        logger.info(f"Dataset columns: {list(self.job_roles_df.columns)}")
        
        # Extract unique skills
        if 'Skills' in self.job_roles_df.columns:
            for skills in self.job_roles_df['Skills'].dropna():
                if isinstance(skills, str):
                    skill_list = [s.strip() for s in skills.split(',')]
                    self.skills_set.update(skill_list)
        
        # Extract unique certifications
        if 'Certifications' in self.job_roles_df.columns:
            for certs in self.job_roles_df['Certifications'].dropna():
                if isinstance(certs, str):
                    cert_list = [c.strip() for c in certs.split(',')]
                    self.certifications_set.update(cert_list)
        
        # Create job roles mapping - check different column name possibilities
        job_role_column = None
        possible_job_columns = ['Job Title', 'Job_Role', 'Job Role', 'job_role', 'role', 'Role', 'position', 'Position']
        
        for col in possible_job_columns:
            if col in self.job_roles_df.columns:
                job_role_column = col
                break
        
        if job_role_column:
            for idx, row in self.job_roles_df.iterrows():
                job_role = row.get(job_role_column, '')
                if job_role:
                    self.job_roles_mapping[job_role] = {
                        'skills': row.get('Skills', '').split(',') if row.get('Skills') else [],
                        'certifications': row.get('Certifications', '').split(',') if row.get('Certifications') else [],
                        'description': row.get('Job Description', ''),
                        'experience_level': row.get('Experience_Level', '')
                    }
        
        logger.info(f"Extracted {len(self.skills_set)} unique skills")
        logger.info(f"Extracted {len(self.certifications_set)} unique certifications")
        logger.info(f"Mapped {len(self.job_roles_mapping)} job roles")
    
    def get_skills_for_role(self, job_role: str) -> List[str]:
        """Get required skills for a specific job role"""
        role_data = self.job_roles_mapping.get(job_role, {})
        return [skill.strip() for skill in role_data.get('skills', []) if skill.strip()]
    
    def get_certifications_for_role(self, job_role: str) -> List[str]:
        """Get required certifications for a specific job role"""
        role_data = self.job_roles_mapping.get(job_role, {})
        return [cert.strip() for cert in role_data.get('certifications', []) if cert.strip()]
    
    def get_all_skills(self) -> Set[str]:
        """Get all available skills in the dataset"""
        return self.skills_set
    
    def get_all_certifications(self) -> Set[str]:
        """Get all available certifications in the dataset"""
        return self.certifications_set
    
    def get_job_roles(self) -> List[str]:
        """Get all available job roles"""
        return list(self.job_roles_mapping.keys())
    
    def find_matching_roles(self, skills: List[str], threshold: float = 0.3) -> List[Dict]:
        """Find job roles that match given skills with a similarity threshold"""
        matching_roles = []
        
        for role, role_data in self.job_roles_mapping.items():
            required_skills = set(skill.strip().lower() for skill in role_data.get('skills', []) if skill.strip())
            user_skills = set(skill.strip().lower() for skill in skills)
            
            if required_skills:
                # Calculate skill match percentage
                matching_skills = user_skills.intersection(required_skills)
                match_percentage = len(matching_skills) / len(required_skills)
                
                if match_percentage >= threshold:
                    matching_roles.append({
                        'role': role,
                        'match_percentage': match_percentage,
                        'matching_skills': list(matching_skills),
                        'missing_skills': list(required_skills - user_skills),
                        'experience_level': role_data.get('experience_level', ''),
                        'description': role_data.get('description', '')
                    })
        
        # Sort by match percentage (descending)
        matching_roles.sort(key=lambda x: x['match_percentage'], reverse=True)
        return matching_roles
    
    def get_skill_recommendations(self, current_skills: List[str], target_role: str = None) -> List[str]:
        """Get skill recommendations based on current skills and target role"""
        recommendations = set()
        current_skills_lower = set(skill.strip().lower() for skill in current_skills)
        
        if target_role and target_role in self.job_roles_mapping:
            # Recommend skills for specific role
            required_skills = set(skill.strip().lower() for skill in self.job_roles_mapping[target_role].get('skills', []))
            recommendations.update(required_skills - current_skills_lower)
        else:
            # General recommendations based on popular skills
            all_skills_lower = set(skill.lower() for skill in self.skills_set)
            recommendations.update(all_skills_lower - current_skills_lower)
        
        return list(recommendations)[:10]  # Return top 10 recommendations