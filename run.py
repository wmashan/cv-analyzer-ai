#!/usr/bin/env python3
"""
Startup script for CV Analyzer AI
"""

import os
import sys
import logging

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def check_environment():
    """Check if all required components are available"""
    logger.info("Checking environment...")
    
    required_dirs = ['src', 'uploads', 'templates']
    for dir_name in required_dirs:
        if not os.path.exists(dir_name):
            logger.error(f"Required directory missing: {dir_name}")
            return False
    
    required_files = [
        'src/__init__.py',
        'src/cv_analyzer.py',
        'src/dataset_handler.py',
        'src/skill_matcher.py',
        'src/document_parser.py',
        'src/llama_integration.py',
        'templates/index.html',
        'app.py'
    ]
    
    for file_name in required_files:
        if not os.path.exists(file_name):
            logger.error(f"Required file missing: {file_name}")
            return False
    
    logger.info("Environment check passed!")
    return True

def main():
    """Main startup function"""
    print("=" * 60)
    print("🧠 CV Analyzer AI - Startup Script")
    print("=" * 60)
    
    # Change to script directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    
    # Check environment
    if not check_environment():
        logger.error("Environment check failed. Please ensure all files are present.")
        sys.exit(1)
    
    # Import and run the Flask app
    try:
        logger.info("Starting CV Analyzer AI...")
        from app import app
        
        print("\n🚀 CV Analyzer AI is starting...")
        print("📍 Open your browser and go to: http://localhost:5001")
        print("💡 Upload a CV file (PDF or DOCX) to get started")
        print("⏹️  Press Ctrl+C to stop the server")
        print("=" * 60)
        
        # Run the Flask application
        app.run(debug=True, host='0.0.0.0', port=5001)
        
    except KeyboardInterrupt:
        print("\n\n🛑 CV Analyzer AI stopped by user")
    except Exception as e:
        logger.error(f"Error starting application: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()