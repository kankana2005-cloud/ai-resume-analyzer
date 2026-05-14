from flask import Flask, request, jsonify
from flask_cors import CORS
import PyPDF2
import re

app = Flask(__name__)
CORS(app)

def extract_text_from_pdf(pdf_file):
    """Extract text from uploaded PDF"""
    text = ""
    try:
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        for page in pdf_reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text
        return text
    except Exception as e:
        return f"Error: {str(e)}"

def analyze_resume(resume_text, job_description):
    """Analyze resume against job description"""
    
    resume_lower = resume_text.lower()
    job_lower = job_description.lower()
    
    # Comprehensive skill database
    skills = {
        'python', 'java', 'javascript', 'react', 'angular', 'vue', 'node.js', 
        'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'sql', 'mongodb',
        'django', 'flask', 'spring', 'html', 'css', 'typescript', 'c++', 'c#',
        'php', 'ruby', 'swift', 'kotlin', 'go', 'rust', 'tensorflow', 'pytorch',
        'pandas', 'numpy', 'git', 'jenkins', 'agile', 'scrum', 'leadership',
        'communication', 'problem solving', 'project management', 'excel', 'power bi'
    }
    
    # Find skills mentioned in job description
    required_skills = []
    for skill in skills:
        if skill in job_lower:
            required_skills.append(skill)
    
    # Find which required skills are in resume
    matching_skills = []
    missing_skills = []
    
    for skill in required_skills:
        if skill in resume_lower:
            matching_skills.append(skill)
        else:
            missing_skills.append(skill)
    
    # Calculate match percentage
    if len(required_skills) > 0:
        match_percentage = int((len(matching_skills) / len(required_skills)) * 100)
    else:
        match_percentage = 50
    
    # Generate strengths
    strengths = []
    if len(matching_skills) > 0:
        strengths.append(f"✓ Has {len(matching_skills)} required skills")
        if matching_skills:
            strengths.append(f"✓ Skills found: {', '.join(matching_skills[:5])}")
    
    # Generate improvements
    improvements = []
    if len(missing_skills) > 0:
        improvements.append(f"✗ Missing {len(missing_skills)} key skills: {', '.join(missing_skills[:5])}")
    
    # Check resume quality
    word_count = len(resume_text.split())
    if word_count < 100:
        improvements.append("✗ Resume is too short - add more details")
    elif word_count > 500:
        strengths.append("✓ Comprehensive resume with good detail")
    
    # Overall feedback
    if match_percentage >= 70:
        overall = f"🎉 Excellent match! Your resume matches {match_percentage}% of the required skills. You're strongly qualified!"
    elif match_percentage >= 40:
        overall = f"👍 Good match at {match_percentage}%. Focus on adding the missing skills highlighted below."
    else:
        overall = f"⚠️ Low match ({match_percentage}%). Consider updating your resume with keywords from the job description."
    
    return {
        "match_percentage": match_percentage,
        "matching_skills": matching_skills,
        "missing_skills": missing_skills,
        "strengths": strengths if strengths else ["Resume uploaded successfully"],
        "improvements": improvements if improvements else ["Continue building relevant skills"],
        "overall_feedback": overall
    }

@app.route('/analyze', methods=['POST'])
def analyze_resume_endpoint():
    try:
        if 'resume' not in request.files:
            return jsonify({"error": "No resume file provided"}), 400
        
        resume_file = request.files['resume']
        job_description = request.form.get('job_description', '')
        
        if resume_file.filename == '':
            return jsonify({"error": "No file selected"}), 400
        
        if not job_description.strip():
            return jsonify({"error": "Job description cannot be empty"}), 400
        
        # Extract text from PDF
        resume_text = extract_text_from_pdf(resume_file)
        
        if "Error" in resume_text:
            return jsonify({"error": resume_text}), 400
        
        # Analyze
        result = analyze_resume(resume_text, job_description)
        
        print(f"✅ Match: {result['match_percentage']}% - Found {len(result['matching_skills'])} matching skills")
        
        return jsonify(result)
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "healthy"})

if __name__ == '__main__':
    print("="*50)
    print("🚀 AI Resume Analyzer is running!")
    print("📍 Backend: http://localhost:5000")
    print("📁 Open frontend/index.html in your browser")
    print("="*50)
    app.run(debug=True, port=5000)