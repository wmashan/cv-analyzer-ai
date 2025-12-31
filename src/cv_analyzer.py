"""
Main CV Analyzer Engine
"""

import os
import logging
from typing import Dict, List, Optional
from datetime import datetime

from .document_parser import DocumentParser
from .skill_matcher import SkillMatcher
from .llama_integration import LlamaIntegration
from .dataset_handler import DatasetHandler

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CVAnalyzer:
    """Main CV Analysis Engine that orchestrates all components"""
    
    def __init__(self, llama_model_path: str = None):
        self.document_parser = DocumentParser()
        self.skill_matcher = SkillMatcher()
        self.llama_integration = LlamaIntegration(llama_model_path)
        self.dataset_handler = DatasetHandler()
        
        self.is_initialized = False
        
    def initialize(self) -> bool:
        """Initialize all components"""
        logger.info("Initializing CV Analyzer...")
        
        try:
            # Load dataset
            if not self.dataset_handler.load_dataset():
                logger.error("Failed to load dataset")
                return False
            
            # Load Llama model (optional - if fails, continue without)
            try:
                if self.llama_integration.load_model():
                    logger.info("Llama model loaded successfully")
                else:
                    logger.warning("Llama model not available - continuing without AI analysis")
            except Exception as e:
                logger.warning(f"Llama model initialization failed: {str(e)} - continuing without AI analysis")
            
            self.is_initialized = True
            logger.info("CV Analyzer initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize CV Analyzer: {str(e)}")
            return False
    
    def analyze_cv(self, file_path: str, target_role: str = None) -> Dict[str, any]:
        """Perform complete CV analysis"""
        if not self.is_initialized:
            raise RuntimeError("CV Analyzer not initialized. Call initialize() first.")
        
        logger.info(f"Analyzing CV: {file_path}")
        
        results = {
            'timestamp': datetime.now().isoformat(),
            'file_path': file_path,
            'target_role': target_role,
            'success': False,
            'error': None
        }
        
        try:
            # Step 1: Extract text from document
            logger.info("Step 1: Extracting text from document...")
            text = self.document_parser.extract_text(file_path)
            
            if not text:
                results['error'] = "Failed to extract text from document"
                return results
            
            results['extracted_text_length'] = len(text)
            
            # Step 2: Parse CV sections
            logger.info("Step 2: Parsing CV sections...")
            sections = self.document_parser.extract_sections(text)
            contact_info = self.document_parser.extract_contact_info(text)
            
            results['contact_info'] = contact_info
            results['sections'] = {k: len(v) for k, v in sections.items()}  # Store section lengths
            
            # Step 3: Extract skills using multiple methods
            logger.info("Step 3: Extracting skills...")
            skill_analysis = self.skill_matcher.extract_all_skills(text, sections)
            
            # Step 4: AI-powered skill extraction (if available)
            ai_skills = []
            cv_quality_analysis = {}
            
            if self.llama_integration.model:
                logger.info("Step 4: AI-powered analysis...")
                try:
                    ai_skills = self.llama_integration.extract_skills_from_cv(text)
                    cv_quality_analysis = self.llama_integration.analyze_cv_quality(text)
                except Exception as e:
                    logger.warning(f"AI analysis failed: {str(e)}")
            
            # Combine skills from different extraction methods
            all_skills = list(set(skill_analysis['all_skills'] + ai_skills))
            
            results['skills'] = {
                'extracted_skills': all_skills,
                'categorized_skills': skill_analysis['categorized_skills'],
                'ai_extracted_skills': ai_skills,
                'skill_extraction_methods': skill_analysis['extraction_methods'],
                'total_skills_found': len(all_skills)
            }
            
            # Step 5: Job role matching
            logger.info("Step 5: Matching with job roles...")
            job_matches = self.dataset_handler.find_matching_roles(all_skills, threshold=0.2)
            
            results['job_matches'] = job_matches[:10]  # Top 10 matches
            
            # Step 6: Skill gap analysis for target role
            if target_role:
                logger.info(f"Step 6: Analyzing skill gaps for {target_role}...")
                target_skills = self.dataset_handler.get_skills_for_role(target_role)
                skill_gap = self.skill_matcher.calculate_skill_match_score(all_skills, target_skills)
                
                results['target_role_analysis'] = {
                    'role': target_role,
                    'required_skills': target_skills,
                    'skill_match': skill_gap,
                    'recommendations': self.dataset_handler.get_skill_recommendations(all_skills, target_role)
                }
            
            # Step 7: CV quality assessment
            results['quality_analysis'] = cv_quality_analysis
            
            # Step 8: General recommendations
            logger.info("Step 8: Generating recommendations...")
            
            # Job recommendations based on skills
            job_recommendations = []
            if self.llama_integration.model:
                try:
                    job_recommendations = self.llama_integration.generate_job_recommendations(
                        all_skills, experience_level="mid"
                    )
                except Exception as e:
                    logger.warning(f"Job recommendation generation failed: {str(e)}")
            
            results['recommendations'] = {
                'job_roles': job_recommendations,
                'skill_recommendations': self.dataset_handler.get_skill_recommendations(all_skills)[:10],
                'missing_contact_info': self._get_missing_contact_info(contact_info)
            }
            
            results['success'] = True
            logger.info("CV analysis completed successfully")
            
        except Exception as e:
            logger.error(f"Error during CV analysis: {str(e)}")
            results['error'] = str(e)
        
        return results
    
    def _get_missing_contact_info(self, contact_info: Dict[str, any]) -> List[str]:
        """Identify missing contact information"""
        missing = []
        
        if not contact_info.get('email'):
            missing.append('email')
        if not contact_info.get('phone'):
            missing.append('phone')
        if not contact_info.get('linkedin'):
            missing.append('linkedin')
        
        return missing
    
    def get_skill_statistics(self) -> Dict[str, any]:
        """Get statistics about available skills in the dataset"""
        if not self.is_initialized:
            return {}
        
        return {
            'total_skills': len(self.dataset_handler.get_all_skills()),
            'total_job_roles': len(self.dataset_handler.get_job_roles()),
            'total_certifications': len(self.dataset_handler.get_all_certifications()),
            'skill_categories': list(self.skill_matcher.skill_categories.keys())
        }
    
    def compare_cvs(self, cv_paths: List[str], target_role: str = None) -> Dict[str, any]:
        """Compare multiple CVs"""
        results = {
            'comparison_timestamp': datetime.now().isoformat(),
            'target_role': target_role,
            'cv_analyses': [],
            'comparison_summary': {}
        }
        
        # Analyze each CV
        for cv_path in cv_paths:
            analysis = self.analyze_cv(cv_path, target_role)
            results['cv_analyses'].append({
                'file_path': cv_path,
                'analysis': analysis
            })
        
        # Generate comparison summary
        if len(results['cv_analyses']) > 1:
            results['comparison_summary'] = self._generate_comparison_summary(results['cv_analyses'])
        
        return results
    
    def _generate_comparison_summary(self, analyses: List[Dict]) -> Dict[str, any]:
        """Generate a comparison summary of multiple CVs"""
        summary = {
            'total_cvs': len(analyses),
            'successful_analyses': sum(1 for a in analyses if a['analysis'].get('success', False)),
            'skill_comparison': {},
            'quality_comparison': {}
        }
        
        # Compare skills across CVs
        all_cv_skills = []
        for analysis in analyses:
            if analysis['analysis'].get('success') and analysis['analysis'].get('skills'):
                skills = analysis['analysis']['skills'].get('extracted_skills', [])
                all_cv_skills.append({
                    'cv': analysis['file_path'],
                    'skills': skills,
                    'skill_count': len(skills)
                })
        
        summary['skill_comparison'] = all_cv_skills
        
        return summary