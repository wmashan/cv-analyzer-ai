# CV Analyzer AI - Complete Setup Guide

## 📋 Overview

CV Analyzer AI is an intelligent application that uses **Llama 3.2** and **HuggingFace datasets** to analyze resumes and provide comprehensive insights about skills, job matching, and career recommendations.

## ✨ Features

- 🔍 **AI-Powered Skill Extraction** - Uses Llama 3.2 and spaCy for intelligent skill identification
- 🎯 **Job Role Matching** - Matches skills against 200+ IT job roles
- 📊 **CV Quality Assessment** - Provides detailed feedback and improvement suggestions  
- 🌟 **Personalized Recommendations** - Suggests career paths and skills to develop
- 📄 **Multi-Format Support** - Handles PDF and DOCX files
- 🌐 **Web Interface** - Easy-to-use web application
- 🔌 **RESTful API** - Programmatic access for integrations

## 🚀 Quick Start

### Prerequisites

- Python 3.8+ (recommended: Python 3.11+)
- 4GB+ RAM (for AI model processing)
- Internet connection (for initial dataset download)

### Installation

1. **Clone or Download the Project**
   ```bash
   cd "/path/to/CV analyzer"
   ```

2. **Run the Application**
   ```bash
   python run.py
   ```

3. **Open Your Browser**
   - Navigate to: `http://localhost:5001`
   - Upload a CV file (PDF or DOCX)
   - Get instant analysis!

The application will automatically:
- Create a virtual environment
- Install all required packages
- Download the HuggingFace dataset
- Start the web server

## 🏗️ Project Structure

```
CV analyzer/
├── src/                          # Core analysis modules
│   ├── cv_analyzer.py           # Main analysis orchestrator
│   ├── llama_integration.py     # Llama 3.2 model integration  
│   ├── dataset_handler.py       # HuggingFace dataset management
│   ├── document_parser.py       # PDF/DOCX text extraction
│   └── skill_matcher.py         # Skill extraction & matching
├── templates/                    # Web interface templates
│   ├── index.html              # Homepage
│   ├── upload.html             # CV upload page
│   ├── results.html            # Analysis results
│   └── about.html              # About page
├── uploads/                      # Temporary uploaded files
├── data/                        # Dataset cache
├── models/                      # Model configurations
├── app.py                       # Flask web application
├── run.py                       # Application launcher
├── test_system.py              # System tests
└── requirements.txt            # Python dependencies
```

## 🔧 Technical Components

### AI & Machine Learning
- **Llama 3.2** - Advanced language model for text analysis
- **spaCy** - Natural language processing library
- **Transformers** - Hugging Face transformers library
- **PyTorch** - Deep learning framework

### Data Processing  
- **HuggingFace Dataset** - IT_Job_Roles_Skills_Certifications_Dataset (423 skills, 200 job roles)
- **PyPDF2/pdfplumber** - PDF text extraction
- **python-docx** - Word document processing
- **pandas** - Data manipulation and analysis

### Web Framework
- **Flask** - Lightweight web framework
- **Bootstrap 5** - Responsive UI components
- **Font Awesome** - Icons and visual elements

## 📖 Usage Guide

### Web Interface

1. **Upload CV**
   - Go to "Analyze CV" page
   - Select PDF or DOCX file (max 16MB)
   - Optionally choose a target job role
   - Click "Analyze My CV"

2. **View Results**
   - Skills extracted and categorized
   - Job role compatibility scores
   - CV quality assessment
   - Improvement recommendations
   - Missing skills analysis

### API Usage

```python
import requests

# Upload and analyze CV
with open('sample_cv.pdf', 'rb') as f:
    response = requests.post(
        'http://localhost:5001/api/analyze',
        files={'file': f},
        data={'target_role': 'Software Engineer'}
    )
    
results = response.json()
print(f"Skills found: {results['skills']['total_skills_found']}")
```

### Available API Endpoints

- `POST /api/analyze` - Analyze uploaded CV
- `GET /api/job-roles` - Get available job roles  
- `GET /api/skills` - Get all available skills
- `GET /api/stats` - Get system statistics

## 🛠️ Configuration

### Environment Variables (.env)

```bash
# Llama model configuration
LLAMA_MODEL_PATH=./models/llama-3.2
LLAMA_MODEL_NAME=llama-3.2-3b

# Application settings
FLASK_DEBUG=True
UPLOAD_FOLDER=./uploads
MAX_FILE_SIZE=16777216

# Model parameters  
MAX_TOKENS=512
TEMPERATURE=0.7
```

### Llama 3.2 Setup (Optional)

The system works without Llama 3.2 but provides enhanced analysis with it:

1. **Download Model** (if you have a local Llama 3.2 model):
   ```bash
   mkdir models
   # Copy your Llama 3.2 model files to models/llama-3.2/
   ```

2. **Update Configuration**:
   - Set `LLAMA_MODEL_PATH` in .env file
   - Ensure sufficient RAM (8GB+ recommended)

## 🧪 Testing

### Run System Tests
```bash
python test_system.py
```

### Test Components
- ✅ Dataset loading and processing
- ✅ Skill extraction algorithms  
- ✅ Document parsing (PDF/DOCX)
- ✅ Contact information extraction
- ⚠️ Llama integration (optional)

## 📊 Dataset Information

**Source**: NxtGenIntern/IT_Job_Roles_Skills_Certifications_Dataset

**Content**:
- 200+ IT job roles
- 423 unique technical skills
- 184 certifications
- Job descriptions and requirements

**Categories**:
- Programming Languages
- Web Development
- Databases  
- Cloud & DevOps
- Data Science
- Tools & Technologies

## 🔒 Privacy & Security

- ✅ Files processed locally
- ✅ No permanent storage of uploaded CVs
- ✅ No data sharing with third parties
- ✅ Real-time analysis only
- ✅ Secure file handling

## 🚨 Troubleshooting

### Common Issues

**1. Port 5000 already in use**
```bash
# The app automatically uses port 5001
# Or modify port in run.py
```

**2. Model loading fails**
```bash
# Llama model is optional - system works without it
# Check logs for specific error messages
```

**3. Dataset download slow**
```bash
# First run downloads ~88KB dataset
# Subsequent runs use cached data
```

**4. PDF parsing errors**
```bash
# Try different PDF or convert to DOCX
# Check if PDF is text-based (not scanned image)
```

### Debug Mode

```bash
# Enable detailed logging
export FLASK_DEBUG=True
python run.py
```

## 📈 Performance

### System Requirements
- **Minimum**: 4GB RAM, 2GB free disk
- **Recommended**: 8GB+ RAM, 5GB free disk
- **With Llama 3.2**: 16GB+ RAM recommended

### Processing Speed
- **PDF/DOCX parsing**: ~1-2 seconds
- **Skill extraction**: ~2-3 seconds  
- **Job matching**: ~1 second
- **Total analysis**: ~5-10 seconds

## 🔄 Updates & Maintenance

### Update Dependencies
```bash
pip install -r requirements.txt --upgrade
```

### Clear Cache
```bash
rm -rf data/hf_cache
rm -rf uploads/*
```

## 🤝 Contributing

Feel free to contribute improvements:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📞 Support

For issues or questions:
- Check troubleshooting section
- Run `python test_system.py` for diagnostics
- Review application logs for error details

## 🎉 Success! 

You now have a fully functional AI-powered CV analyzer! 

🌟 **Next Steps**:
- Upload your CV and see the analysis
- Try different target job roles
- Explore the API endpoints
- Customize the analysis parameters

Happy analyzing! 🚀