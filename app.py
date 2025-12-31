"""
Flask Web Application for CV Analyzer
"""

import os
import json
from flask import Flask, request, render_template, redirect, url_for, flash, jsonify
from flask_cors import CORS
from werkzeug.utils import secure_filename
from werkzeug.exceptions import RequestEntityTooLarge
import logging

# Import our CV analyzer modules
from src.cv_analyzer import CVAnalyzer

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.secret_key = 'cv-analyzer-secret-key-change-in-production'
CORS(app)

# Configuration
UPLOAD_FOLDER = 'uploads'
MAX_FILE_SIZE = 16 * 1024 * 1024  # 16MB
ALLOWED_EXTENSIONS = {'pdf', 'docx', 'doc'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

# Ensure upload directory exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Initialize CV Analyzer
cv_analyzer = CVAnalyzer()
cv_analyzer_initialized = False

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def initialize_analyzer():
    """Initialize the CV analyzer"""
    global cv_analyzer_initialized
    if not cv_analyzer_initialized:
        logger.info("Initializing CV Analyzer...")
        if cv_analyzer.initialize():
            logger.info("CV Analyzer initialized successfully")
            cv_analyzer_initialized = True
        else:
            logger.error("Failed to initialize CV Analyzer")
    return cv_analyzer_initialized

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/upload', methods=['GET', 'POST'])
def upload_file():
    """Handle file upload"""
    # Initialize analyzer if needed
    if not initialize_analyzer():
        flash('System initialization failed. Please try again.', 'error')
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        # Check if file was uploaded
        if 'file' not in request.files:
            flash('No file selected', 'error')
            return redirect(request.url)
        
        file = request.files['file']
        
        if file.filename == '':
            flash('No file selected', 'error')
            return redirect(request.url)
        
        if file and allowed_file(file.filename):
            try:
                filename = secure_filename(file.filename)
                file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(file_path)
                
                # Get target role if specified
                target_role = request.form.get('target_role', '').strip()
                if not target_role:
                    target_role = None
                
                # Analyze the CV
                results = cv_analyzer.analyze_cv(file_path, target_role)
                
                if results['success']:
                    return render_template('results.html', 
                                         results=results, 
                                         filename=filename)
                else:
                    flash(f'Analysis failed: {results.get("error", "Unknown error")}', 'error')
                    return redirect(url_for('upload_file'))
                    
            except RequestEntityTooLarge:
                flash('File too large. Maximum size is 16MB.', 'error')
                return redirect(request.url)
            except Exception as e:
                logger.error(f"Error processing file: {str(e)}")
                flash(f'Error processing file: {str(e)}', 'error')
                return redirect(request.url)
        else:
            flash('Invalid file type. Only PDF, DOCX files are allowed.', 'error')
            return redirect(request.url)
    
    # GET request - show upload form
    initialize_analyzer()  # Make sure it's initialized
    job_roles = cv_analyzer.dataset_handler.get_job_roles() if cv_analyzer_initialized else []
    return render_template('upload.html', job_roles=job_roles)

@app.route('/api/analyze', methods=['POST'])
def api_analyze():
    """API endpoint for CV analysis"""
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'success': False, 'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'success': False, 'error': 'Invalid file type'}), 400
        
        # Save file
        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        
        # Get target role from form data
        target_role = request.form.get('target_role', '').strip()
        if not target_role:
            target_role = None
        
        # Analyze CV
        results = cv_analyzer.analyze_cv(file_path, target_role)
        
        # Clean up uploaded file
        try:
            os.remove(file_path)
        except:
            pass
        
        return jsonify(results)
        
    except Exception as e:
        logger.error(f"API analysis error: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/job-roles')
def api_job_roles():
    """API endpoint to get available job roles"""
    try:
        if initialize_analyzer():
            job_roles = cv_analyzer.dataset_handler.get_job_roles()
            return jsonify({'success': True, 'job_roles': job_roles})
        else:
            return jsonify({'success': False, 'error': 'Analyzer not initialized'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/skills')
def api_skills():
    """API endpoint to get available skills"""
    try:
        if initialize_analyzer():
            skills = list(cv_analyzer.dataset_handler.get_all_skills())
            return jsonify({'success': True, 'skills': skills})
        else:
            return jsonify({'success': False, 'error': 'Analyzer not initialized'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/stats')
def api_stats():
    """API endpoint for analyzer statistics"""
    try:
        stats = cv_analyzer.get_skill_statistics()
        return jsonify({'success': True, 'statistics': stats})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/about')
def about():
    """About page"""
    initialize_analyzer()
    stats = cv_analyzer.get_skill_statistics() if cv_analyzer_initialized else {}
    return render_template('about.html', stats=stats)

@app.errorhandler(413)
def too_large(e):
    """Handle file too large error"""
    flash('File too large. Maximum size is 16MB.', 'error')
    return redirect(url_for('upload_file'))

@app.errorhandler(404)
def not_found(e):
    """Handle 404 errors"""
    return render_template('404.html'), 404

@app.errorhandler(500)
def server_error(e):
    """Handle 500 errors"""
    return render_template('500.html'), 500

if __name__ == '__main__':
    # Create necessary directories
    os.makedirs('uploads', exist_ok=True)
    os.makedirs('templates', exist_ok=True)
    
    # Run the app
    app.run(debug=True, host='0.0.0.0', port=5000)