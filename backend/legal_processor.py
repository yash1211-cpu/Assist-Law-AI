import google.generativeai as genai
import os
import re
import PyPDF2
import docx
from dotenv import load_dotenv
import datetime

# Load environment variables
load_dotenv()

# Configure Gemini API
api_key = os.getenv("GEMINI_API_KEY")
if api_key:
    genai.configure(api_key=api_key)

# COMPREHENSIVE LEGAL DATABASE - ALL MAJOR INDIAN LAW DOMAINS
LEGAL_DATABASE = {
    'family_law': {
        'keywords': ['divorce', 'marriage', 'maintenance', 'alimony', 'custody', 'adoption', 
                    'dowry', 'domestic violence', 'matrimonial', 'matrimony', 'child custody',
                    'maintenance', 'restitution of conjugal rights', 'nullity of marriage'],
        'acts': [
            'Hindu Marriage Act 1955', 'Special Marriage Act 1954', 'Hindu Adoption and Maintenance Act 1956',
            'Domestic Violence Act 2005', 'Dowry Prohibition Act 1961', 'Guardian and Wards Act 1890',
            'Hindu Minority and Guardianship Act 1956', 'Muslim Personal Law (Shariat) Application Act 1937'
        ],
        'landmark_cases': [
            'Shayara Bano v. Union of India (2017) - Triple Talaq declared unconstitutional',
            'Saroj Rani v. Sudarshan Kumar (1984) - Restitution of Conjugal Rights',
            'Vishaka v. State of Rajasthan (1997) - Sexual harassment at workplace',
            'Daniel Latifi v. Union of India (2001) - Muslim women\'s maintenance rights'
        ],
        'procedures': [
            'Divorce petitions filed in Family Court', 'Mutual consent divorce takes 6-18 months',
            'Contested divorce can take 2-5 years', 'Maintenance determined based on spouse\'s income'
        ]
    },

    'property_law': {
        'keywords': ['property', 'land', 'real estate', 'registration', 'transfer', 'title', 'lease',
                    'mortgage', 'sale deed', 'gift deed', 'will', 'succession', 'inheritance', 'partition',
                    'easement', 'tenancy', 'landlord', 'tenant', 'eviction', 'encumbrance'],
        'acts': [
            'Transfer of Property Act 1882', 'Registration Act 1908', 'Indian Stamp Act 1899',
            'RERA Act 2016', 'Land Acquisition Act 1894', 'Hindu Succession Act 1956',
            'Indian Succession Act 1925', 'Specific Relief Act 1963'
        ],
        'landmark_cases': [
            'State of West Bengal v. Bela Banerjee (1954) - Compensation in land acquisition',
            'K.S. Puttaswamy v. Union of India (2017) - Right to Property',
            'Smt. Sitabai v. Smt. Ramchandra (1969) - Hindu women\'s property rights'
        ],
        'procedures': [
            'Property registration mandatory for transactions above ₹100',
            'Stamp duty varies by state (4-8% of property value)',
            'Title verification essential before purchase',
            'Mutation required after registration'
        ]
    },

    'criminal_law': {
        'keywords': ['criminal', 'crime', 'ipc', 'bail', 'fir', 'theft', 'assault', 'cheating', 'fraud',
                    'murder', 'rape', 'kidnapping', 'extortion', 'forgery', 'counterfeiting', 'criminal breach',
                    'attempt', 'abetment', 'conspiracy', 'culpable homicide', 'dowry death', 'cruelty'],
        'acts': [
            'Indian Penal Code 1860', 'Code of Criminal Procedure 1973', 'Indian Evidence Act 1872',
            'NDPS Act 1985', 'SC/ST Act 1989', 'Protection of Children from Sexual Offences Act 2012',
            'Arms Act 1959', 'Prevention of Corruption Act 1988'
        ],
        'landmark_cases': [
            'M.C. Mehta v. Union of India (1987) - Oleum Gas Leak case',
            'Nirbhaya Case (2012) - Criminal Law Amendment',
            'K.M. Nanavati v. State of Maharashtra (1962) - Last case of jury trial in India',
            'State of Maharashtra v. Madhukar Narayan Mardikar (1991) - Rape laws'
        ],
        'procedures': [
            'FIR for cognizable offenses', 'Bail applications in appropriate court',
            'Charge sheet within 60-90 days', 'Trial in Sessions Court for serious offenses'
        ]
    },

    'constitutional_law': {
        'keywords': ['constitution', 'fundamental rights', 'writ', 'article', 'pil', 'right to information',
                    'directive principles', 'fundamental duties', 'amendment', 'basic structure',
                    'judicial review', 'separat ion of powers', 'federalism'],
        'acts': [
            'Constitution of India', 'Right to Information Act 2005',
            'Administrative Tribunals Act 1985', 'Contempt of Courts Act 1971'
        ],
        'landmark_cases': [
            'Kesavananda Bharati v. State of Kerala (1973) - Basic Structure Doctrine',
            'Maneka Gandhi v. Union of India (1978) - Due Process and Personal Liberty',
            'A.K. Gopalan v. State of Madras (1950) - First major constitutional case',
            'S.R. Bommai v. Union of India (1994) - Federalism and President\'s Rule'
        ],
        'procedures': [
            'Writ petitions under Article 226 (High Court) and Article 32 (Supreme Court)',
            'PIL for enforcement of fundamental rights',
            'Constitutional benches for important questions of law'
        ]
    },

    'cyber_law': {
        'keywords': ['cyber', 'internet', 'online', 'digital', 'data protection', 'social media',
                    'hacking', 'cyber crime', 'digital signature', 'electronic contract',
                    'data privacy', 'cyber security', 'online fraud', 'digital evidence'],
        'acts': [
            'Information Technology Act 2000', 'Digital Personal Data Protection Act 2023',
            'Indian Telegraph Act 1885', 'Copyright Act 1957 (digital aspects)'
        ],
        'landmark_cases': [
            'Shreya Singhal v. Union of India (2015) - Section 66A struck down',
            'Justice K.S. Puttaswamy v. Union of India (2017) - Right to Privacy',
            'Sabu Mathew George v. Union of India (2017) - Online content regulation'
        ],
        'procedures': [
            'Complaints to Cyber Crime Cells', 'Digital evidence preservation under Section 65B Evidence Act',
            'Adjudicating officers for compensation claims', 'Appeals to Cyber Appellate Tribunal'
        ]
    },

    'consumer_law': {
        'keywords': ['consumer', 'complaint', 'deficiency', 'service', 'warranty', 'refund',
                    'unfair trade practice', 'product liability', 'consumer court', 'compensation',
                    'defective product', 'medical negligence', 'deficiency in service'],
        'acts': [
            'Consumer Protection Act 2019', 'Sale of Goods Act 1930',
            'Competition Act 2002', 'Legal Metrology Act 2009'
        ],
        'landmark_cases': [
            'Indian Medical Association v. V.P. Shantha (1995) - Medical services under consumer law',
            'Laxmi Engineering Works v. P.S.G. Industrial Institute (1995) - Deficiency in service',
            'Morgan Stanley Mutual Fund v. Kartick Das (1994) - Unfair trade practices'
        ],
        'procedures': [
            'Complaints to District Consumer Commission (up to ₹1 crore)',
            'State Commission (₹1 crore to ₹10 crores)', 'National Commission (above ₹10 crores)',
            'Time limit: 2 years from cause of action'
        ]
    },

    'employment_law': {
        'keywords': ['employment', 'job', 'termination', 'salary', 'wages', 'contract', 'esi', 'pf',
                    'gratuity', 'bonus', 'resignation', 'dismissal', 'retrenchment', 'industrial dispute',
                    'minimum wages', 'equal remuneration', 'sexual harassment', 'maternity benefit'],
        'acts': [
            'Industrial Disputes Act 1947', 'Employees\' Provident Funds Act 1952',
            'Employees\' State Insurance Act 1948', 'Payment of Gratuity Act 1972',
            'Payment of Bonus Act 1965', 'Maternity Benefit Act 1961',
            'Equal Remuneration Act 1976', 'Minimum Wages Act 1948'
        ],
        'landmark_cases': [
            'Bangalore Water Supply v. A. Rajappa (1978) - Definition of industry',
            'Workmen of American Express v. Management (1985) - Retrenchment compensation',
            'Vishaka v. State of Rajasthan (1997) - Sexual harassment guidelines'
        ],
        'procedures': [
            'Registration under various labor laws', 'Maintenance of statutory registers',
            'Returns filing with authorities', 'Industrial disputes through conciliation and arbitration'
        ]
    },

    'corporate_law': {
        'keywords': ['company', 'incorporation', 'director', 'shareholder', 'board', 'meeting', 'resolution',
                    'winding up', 'insolvency', 'bankruptcy', 'merger', 'acquisition', 'takeover', 'sebi',
                    'stock exchange', 'incorporation', 'memorandum', 'articles', 'compliance'],
        'acts': [
            'Companies Act 2013', 'Insolvency and Bankruptcy Code 2016',
            'Securities Contracts Regulation Act 1956', 'SEBI Act 1992',
            'Competition Act 2002', 'Foreign Exchange Management Act 1999'
        ],
        'landmark_cases': [
            'Salomon v. Salomon & Co. Ltd. (1897) - Corporate personality',
            'DLF Limited v. Competition Commission of India (2018) - Competition law',
            'Vodafone International Holdings v. Union of India (2012) - Tax avoidance'
        ],
        'procedures': [
            'Incorporation through SPICe+ form', 'Annual filings with ROC',
            'Board meetings at least 4 times yearly', 'Shareholder meetings and resolutions'
        ]
    },

    'environmental_law': {
        'keywords': ['environment', 'pollution', 'forest', 'wildlife', 'conservation', 'climate', 'carbon',
                    'waste management', 'air pollution', 'water pollution', 'noise pollution', 'environment clearance',
                    'ngt', 'national green tribunal', 'sustainable development'],
        'acts': [
            'Environment Protection Act 1986', 'Water (Prevention and Control of Pollution) Act 1974',
            'Air (Prevention and Control of Pollution) Act 1981', 'Forest Conservation Act 1980',
            'Wildlife Protection Act 1972', 'National Green Tribunal Act 2010'
        ],
        'landmark_cases': [
            'M.C. Mehta v. Union of India (1986) - Oleum Gas Leak and absolute liability',
            'Vellore Citizens Welfare Forum v. Union of India (1996) - Polluter pays principle',
            'T.N. Godavarman Thirumulpad v. Union of India (1997) - Forest conservation'
        ],
        'procedures': [
            'Environment Impact Assessment for projects', 'Consent from Pollution Control Boards',
            'Applications to National Green Tribunal', 'Public interest litigation for enforcement'
        ]
    },

    'taxation_law': {
        'keywords': ['tax', 'income tax', 'gst', 'vat', 'customs', 'excise', 'deduction', 'exemption',
                    'assessment', 'appeal', 'return', 'audit', 'tds', 'tax evasion', 'tax avoidance',
                    'double taxation', 'transfer pricing', 'black money'],
        'acts': [
            'Income Tax Act 1961', 'Goods and Services Tax Act 2017',
            'Customs Act 1962', 'Central Goods and Services Tax Act 2017',
            'Integrated Goods and Services Tax Act 2017', 'Black Money Act 2015'
        ],
        'landmark_cases': [
            'Union of India v. Azadi Bachao Andolan (2003) - Tax treaties and avoidance',
            'CIT v. B.C. Srinivasa Setty (1981) - Capital gains computation',
            'Godrej & Boyce Mfg. Co. Ltd. v. Commissioner of Income Tax (2017) - Transfer pricing'
        ],
        'procedures': [
            'Income tax returns filing by July 31st', 'GST returns monthly/quarterly',
            'Assessment proceedings by tax authorities', 'Appeals to Commissioner, ITAT, High Court, Supreme Court'
        ]
    }
}

def extract_text_from_pdf(file_path):
    """Extract text from PDF files with improved error handling"""
    try:
        text = ""
        with open(file_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            
            # Check if PDF is encrypted
            if reader.is_encrypted:
                try:
                    reader.decrypt('')  # Try empty password first
                except:
                    return "Error: PDF is encrypted and cannot be read."
            
            # Extract text from each page
            for page in reader.pages:
                try:
                    page_text = page.extract_text()
                    if page_text:  # Only add if text was extracted
                        text += page_text + "\n"
                except Exception as e:
                    print(f"Warning: Could not extract text from page: {str(e)}")
                    continue
        
        # Check if we got any text
        if not text.strip():
            return "Error: No text could be extracted from the PDF. It might be a scanned document or image-based PDF."
            
        return text
        
    except Exception as e:
        return f"Error reading PDF: {str(e)}"

def extract_text_from_docx(file_path):
    """Extract text from DOCX files"""
    try:
        doc = docx.Document(file_path)
        text = ""
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        return text
    except Exception as e:
        return f"Error reading DOCX: {str(e)}"

def analyze_legal_document(file_path, file_extension):
    """Analyze uploaded legal documents"""
    try:
        # Extract text based on file type
        if file_extension.lower() == '.pdf':
            document_text = extract_text_from_pdf(file_path)
        elif file_extension.lower() in ['.docx', '.doc']:
            document_text = extract_text_from_docx(file_path)
        else:
            return "Unsupported file format. Please upload PDF or DOCX files."
        
        if document_text.startswith("Error"):
            return document_text
        
        # Use Gemini to analyze the document
        model = genai.GenerativeModel('models/gemini-1.5-flash')
        
        prompt = f"""
        Analyze this legal document and provide a comprehensive summary:
        
        DOCUMENT CONTENT:
        {document_text[:4000]}  # Limit to first 4000 characters
        
        Please provide:
        1. Document type and purpose
        2. Key clauses and provisions
        3. Potential legal implications
        4. Recommendations for review
        5. Relevant Indian laws that apply
        
        Focus on Indian legal context and be concise.
        """
        
        response = model.generate_content(prompt)
        return response.text
        
    except Exception as e:
        return f"Document analysis failed: {str(e)}"

def is_legal_question(query):
    """Check if the question is related to law"""
    query_lower = query.lower().strip()
    
    # Check if the query contains legal keywords
    legal_keywords = ['law', 'legal', 'act', 'section', 'court', 'judge', 'lawyer', 'advocate', 
                     'case', 'judgment', 'order', 'petition', 'suit', 'fir', 'bail', 'arrest',
                     'contract', 'agreement', 'divorce', 'marriage', 'property', 'will', 'inheritance',
                     'crime', 'criminal', 'ipc', 'crpc', 'evidence', 'constitution', 'rights',
                     'consumer', 'complaint', 'employment', 'wages', 'termination', 'tax', 'gst',
                     'company', 'incorporation', 'director', 'environment', 'pollution', 'cyber']
    
    # Check if any legal keyword is in the query
    if any(keyword in query_lower for keyword in legal_keywords):
        return True
    
    # Check against our legal database keywords
    for category, data in LEGAL_DATABASE.items():
        if any(keyword in query_lower for keyword in data['keywords']):
            return True
    
    return False

def is_greeting(query):
    """Check if the message is just a greeting"""
    greetings = ['hello', 'hi', 'hey', 'greetings', 'good morning', 'good afternoon', 'good evening']
    return query.lower().strip() in greetings

def is_too_vague(query):
    """Check if the query is too vague to answer properly"""
    vague_terms = ['law', 'laws', 'legal', 'indian law', 'indian laws', 'what law', 'tell me about law']
    return query.lower().strip() in vague_terms

def is_short_question(query):
    """Check if the question is short and basic"""
    short_questions = ['what is law', 'what is constitution', 'what is ipc', 'what is crpc',
                      'what is evidence act', 'what is consumer court', 'what is divorce',
                      'what is bail', 'what is fir', 'what is contract', 'what is property law']
    return query.lower().strip() in short_questions

def get_legal_context(query):
    """Get specialized context based on the legal domain"""
    query_lower = query.lower()
    
    # Check if it's a short question that needs a concise answer
    if is_short_question(query):
        return {
            'category': 'short_answer',
            'context': f"""
            You are a legal expert providing concise answers to basic legal questions.
            
            The user asked: "{query}"
            
            Provide a clear, simple answer in 2-3 sentences maximum.
            Focus on the essential definition and purpose.
            Avoid detailed explanations of sections, acts, or case laws.
            Keep it very brief and easy to understand.
            """
        }
    
    for category, data in LEGAL_DATABASE.items():
        if any(keyword in query_lower for keyword in data['keywords']):
            return {
                'category': category,
                'context': f"""
                You are a senior expert in Indian {category.replace('_', ' ').title()} Law with 20+ years of experience.
                
                LEGISLATIVE FRAMEWORK: {', '.join(data['acts'])}
                LANDMARK PRECEDENTS: {', '.join(data['landmark_cases'][:3])}
                KEY PROCEDURES: {', '.join(data['procedures'][:2])}
                
                Provide comprehensive, authoritative information with:
                1. Specific sections from relevant Acts with explanations
                2. Reference to landmark Supreme Court and High Court judgments
                3. Current procedural requirements and timelines
                4. Practical steps for compliance or legal action
                5. Recent amendments and judicial interpretations
                6. Comparative analysis with other jurisdictions if relevant
                
                Current Legal Year: {datetime.datetime.now().year}
                """
            }
    
    # General legal context for broad questions
    return {
        'category': 'general_law',
        'context': f"""
        You are a Supreme Court senior advocate with expertise in all branches of Indian law.
        
        The user asked: "{query}"
        
        Provide a helpful overview of Indian laws and legal system.
        Explain the main areas of law and how they can help with different situations.
        Suggest specific types of legal questions the user might ask.
        
        Be friendly and encouraging while maintaining professional authority.
        """
    }

def process_legal_query(query, uploaded_file=None, file_extension=None):
    """
    Process legal queries with comprehensive legal knowledge across all domains
    """
    # First check if this is a non-legal question
    if not is_legal_question(query) and not is_greeting(query) and uploaded_file is None:
        return generate_non_legal_response()
    
    # Handle document analysis if file is uploaded
    if uploaded_file and file_extension:
        # Create temporary file
        import tempfile
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_extension) as tmp_file:
            tmp_file.write(uploaded_file)
            tmp_path = tmp_file.name
        
        try:
            analysis_result = analyze_legal_document(tmp_path, file_extension)
            return analysis_result
        finally:
            # Clean up temporary file
            try:
                os.unlink(tmp_path)
            except:
                pass
    
    # Handle greetings with short response
    if is_greeting(query):
        return "Hello! I'm your comprehensive Indian legal assistant. How can I help you with legal matters today?"
    
    # Handle vague questions with helpful guidance
    if is_too_vague(query):
        return generate_helpful_guidance()
    
    # Check if API key is available
    if not api_key:
        return generate_helpful_guidance()
    
    try:
        # Use the correct model name
        model = genai.GenerativeModel('models/gemini-1.5-flash')
        
        # Get specialized context based on query
        context_info = get_legal_context(query)
        legal_context = context_info['context']
        category = context_info['category']
        
        full_prompt = f"""
        {legal_context}
        
        Instructions:
        - Provide helpful, accurate information about Indian law
        - Be concise and easy to understand  
        - Suggest related questions the user might ask
        - Always recommend consulting a lawyer for specific cases
        - Keep it friendly and approachable
        - Use simple language without excessive legal jargon
        """
        
        # Generate response
        response = model.generate_content(full_prompt)
        return response.text
        
    except Exception as e:
        # Enhanced comprehensive fallback
        return generate_helpful_guidance()

def generate_helpful_guidance():
    """Generate helpful guidance for vague or general questions"""
    return """
    I'd be happy to help you with Indian legal matters! 🇮🇳⚖️

    Here are some common legal areas I can assist with:

    🏠 **Family Law** - Divorce, marriage, custody, adoption
    📝 **Property Law** - Registration, transfers, real estate
    ⚖️ **Criminal Law** - FIR, bail, IPC sections, crimes
    📜 **Constitutional Law** - Fundamental rights, PILs, writs
    💻 **Cyber Law** - Online crimes, data protection
    🛒 **Consumer Law** - Complaints, deficiencies, refunds
    💼 **Employment Law** - Labor rights, termination, wages
    🏢 **Corporate Law** - Company formation, compliance
    🌳 **Environmental Law** - Pollution, conservation
    📊 **Taxation Law** - Income tax, GST, filing

    You could ask me questions like:
    - "How to file for divorce in India?"
    - "What is the process for property registration?"
    - "How to file an FIR for theft?"
    - "What are my fundamental rights under the Constitution?"
    - "How to file a consumer complaint?"
    - "What are the labor laws for employees in India?"

    What specific legal topic would you like to know about?
    """

def generate_non_legal_response():
    """Generate response for non-legal questions"""
    return """
    I specialize exclusively in Indian legal matters and cannot answer questions outside this domain.

    For general questions, I recommend using these AI assistants:
    
    🤖 ChatGPT: https://chat.openai.com/
    (Copy and paste this URL into your browser)
    
    🔍 DeepSeek: https://www.deepseek.com/
    (Copy and paste this URL into your browser)

    Feel free to ask me any questions about Indian law - I'd be happy to help with legal matters!
    """

def should_respond_to_query(query):
    """Determine if we should respond to this query"""
    query_lower = query.lower().strip()
    
    # Don't respond to very short meaningless queries
    meaningless = ['', 'test', 'aaa', '123', 'asdf', 'xyz']
    if query_lower in meaningless:
        return False
        
    # Don't respond to obvious non-legal queries  
    non_legal = ['weather', 'joke', 'song', 'movie', 'sports', 'recipe', 'game']
    if any(term in query_lower for term in non_legal):
        return False
        
    return True