#!/usr/bin/env python3
"""
Test script to verify CV Analyzer functionality
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.dataset_handler import DatasetHandler
from src.skill_matcher import SkillMatcher
from src.document_parser import DocumentParser
from src.llama_integration import LlamaIntegration

def test_dataset_handler():
    """Test dataset loading and processing"""
    print("Testing Dataset Handler...")
    
    handler = DatasetHandler()
    
    try:
        success = handler.load_dataset()
        if success:
            print(f"✓ Dataset loaded successfully")
            print(f"✓ Found {len(handler.get_all_skills())} skills")
            print(f"✓ Found {len(handler.get_job_roles())} job roles")
        else:
            print("✗ Failed to load dataset")
    except Exception as e:
        print(f"✗ Dataset test failed: {str(e)}")
    
    print()

def test_skill_matcher():
    """Test skill extraction"""
    print("Testing Skill Matcher...")
    
    matcher = SkillMatcher()
    
    # Test text
    test_text = """
    John Doe
    Software Engineer with 5 years of experience in Python, JavaScript, React, and AWS.
    Proficient in Django, PostgreSQL, Docker, and Kubernetes.
    Experience with machine learning using TensorFlow and scikit-learn.
    """
    
    try:
        skills_result = matcher.extract_all_skills(test_text)
        print(f"✓ Extracted {len(skills_result['all_skills'])} skills")
        print(f"✓ Skills found: {skills_result['all_skills'][:10]}")
    except Exception as e:
        print(f"✗ Skill matcher test failed: {str(e)}")
    
    print()

def test_document_parser():
    """Test document parser"""
    print("Testing Document Parser...")
    
    parser = DocumentParser()
    
    try:
        # Test with sample text
        test_text = "John Doe\nEmail: john@example.com\nPhone: +1-123-456-7890"
        contact_info = parser.extract_contact_info(test_text)
        print(f"✓ Contact extraction works: {contact_info}")
        
        # Test supported formats
        print(f"✓ Supported formats: {parser.supported_formats}")
    except Exception as e:
        print(f"✗ Document parser test failed: {str(e)}")
    
    print()

def test_llama_integration():
    """Test Llama integration (optional)"""
    print("Testing Llama Integration...")
    
    try:
        llama = LlamaIntegration()
        # Just test initialization - actual model loading is optional
        print("✓ Llama integration module loaded")
        
        if llama.model:
            print("✓ Llama model is available")
        else:
            print("! Llama model not loaded (this is optional)")
    except Exception as e:
        print(f"! Llama integration test: {str(e)} (this is optional)")
    
    print()

def main():
    """Run all tests"""
    print("=" * 50)
    print("CV Analyzer - System Tests")
    print("=" * 50)
    print()
    
    test_dataset_handler()
    test_skill_matcher()
    test_document_parser()
    test_llama_integration()
    
    print("=" * 50)
    print("Tests completed!")
    print("Note: Some components (like Llama model) are optional")
    print("=" * 50)

if __name__ == "__main__":
    main()