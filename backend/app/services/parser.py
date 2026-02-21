"""
PDF parsing service for extracting text from resumes and job descriptions
"""
import pdfplumber
import io
import re
from typing import Optional, Dict, List, Any

class PDFParser:
    """Service for parsing PDF files and extracting structured information"""
    
    @staticmethod
    async def extract_text(file_content: bytes) -> Optional[str]:
        """
        Extract text from PDF bytes
        
        Args:
            file_content: PDF file as bytes
            
        Returns:
            Extracted text or None if failed
        """
        try:
            with pdfplumber.open(io.BytesIO(file_content)) as pdf:
                text = ''
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + '\n'
                
                # Clean up text
                text = re.sub(r'\s+', ' ', text)  # Replace multiple spaces
                text = re.sub(r'\n\s*\n', '\n\n', text)  # Clean line breaks
                
                return text.strip()
        except Exception as e:
            print(f"❌ Error parsing PDF: {e}")
            return None
    
    @staticmethod
    def extract_sections(text: str) -> Dict[str, Any]:
        """
        Extract common sections from resume text
        
        Args:
            text: Raw resume text
            
        Returns:
            Dictionary with extracted sections
        """
        sections = {
            'education': [],
            'experience': [],
            'skills': [],
            'summary': '',
            'contact': {}
        }
        
        # Common section headers with variations
        patterns = {
            'education': r'(?i)(education|academic|qualifications?|educational background|academic background)[\s\n]+(.*?)(?=\n\s*(?:experience|work|skills|projects|$))',
            'experience': r'(?i)(experience|work experience|employment|work history|professional experience|career)[\s\n]+(.*?)(?=\n\s*(?:education|skills|projects|$))',
            'skills': r'(?i)(skills?|technical skills|core competencies|technologies|expertise)[\s\n]+(.*?)(?=\n\s*(?:experience|education|projects|$))',
            'summary': r'(?i)(summary|professional summary|profile|objective|career objective|about me)[\s\n]+(.*?)(?=\n\s*(?:experience|education|skills|$))'
        }
        
        for section, pattern in patterns.items():
            matches = re.findall(pattern, text, re.DOTALL | re.IGNORECASE)
            if matches:
                if section == 'summary':
                    sections[section] = matches[0][1].strip() if len(matches[0]) > 1 else ''
                else:
                    sections[section] = [m[1].strip() for m in matches if len(m) > 1 and m[1].strip()]
        
        # Extract email
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, text)
        if emails:
            sections['contact']['email'] = emails[0]
        
        # Extract phone
        phone_pattern = r'[\+\(]?[1-9][0-9 .\-\(\)]{8,}[0-9]'
        phones = re.findall(phone_pattern, text)
        if phones:
            sections['contact']['phone'] = phones[0]
        
        return sections
    
    @staticmethod
    def extract_skills(text: str) -> List[str]:
        """
        Extract potential skills from text using keyword matching
        
        Args:
            text: Raw text
            
        Returns:
            List of found skills
        """
        # Comprehensive skills list
        skill_keywords = [
            # Programming Languages
            'python', 'java', 'javascript', 'typescript', 'c\\+\\+', 'c#', 'ruby', 'php', 'swift', 'kotlin',
            'go', 'rust', 'scala', 'perl', 'r', 'matlab', 'julia',
            
            # Frontend
            'react', 'angular', 'vue', 'svelte', 'jquery', 'html', 'css', 'sass', 'less', 'bootstrap',
            'tailwind', 'redux', 'next.js', 'gatsby', 'webpack', 'babel',
            
            # Backend
            'node.js', 'express', 'django', 'flask', 'spring', 'spring boot', 'asp.net', 'laravel',
            'rails', 'fastapi', 'graphql', 'rest api', 'grpc',
            
            # Databases
            'sql', 'mysql', 'postgresql', 'mongodb', 'redis', 'elasticsearch', 'cassandra', 'dynamodb',
            'oracle', 'sqlite', 'mariadb', 'firebase', 'supabase',
            
            # Cloud & DevOps
            'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins', 'gitlab ci', 'github actions',
            'terraform', 'ansible', 'prometheus', 'grafana', 'linux', 'bash',
            
            # Data Science & ML
            'machine learning', 'deep learning', 'ai', 'data science', 'tensorflow', 'pytorch',
            'keras', 'scikit-learn', 'pandas', 'numpy', 'scipy', 'tableau', 'power bi',
            
            # Mobile
            'android', 'ios', 'flutter', 'react native', 'xamarin',
            
            # Soft Skills
            'leadership', 'management', 'communication', 'teamwork', 'problem solving',
            'agile', 'scrum', 'project management', 'product management'
        ]
        
        text_lower = text.lower()
        found_skills = []
        
        for skill in skill_keywords:
            # Handle special characters in regex
            pattern = skill.replace('+', '\\+').replace('#', '\\#')
            if re.search(r'\b' + pattern + r'\b', text_lower):
                found_skills.append(skill.replace('\\', ''))
        
        return sorted(list(set(found_skills)))  # Remove duplicates and sort
    
    @staticmethod
    def estimate_experience(text: str) -> float:
        """
        Estimate years of experience from text
        
        Args:
            text: Raw text
            
        Returns:
            Estimated years of experience
        """
        # Patterns for experience mentions
        patterns = [
            r'(\d+)\+?\s*years?',
            r'(\d+)\s*yr',
            r'experience of (\d+)',
            r'(\d+)\s*years? experience',
            r'worked for (\d+)\s*years?',
            r'(\d+)\+?\s*years? of experience'
        ]
        
        total_years = 0
        found_years = []
        
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                try:
                    years = float(match if isinstance(match, str) else match[0])
                    if 0 < years < 50:  # Sanity check
                        found_years.append(years)
                except:
                    pass
        
        if found_years:
            # Take the highest reasonable value
            total_years = max(found_years)
        
        return total_years