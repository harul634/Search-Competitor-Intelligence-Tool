"""
ONE OAK FLOW - INTERACTIVE DASHBOARD V12
=========================================
Team NorthStar | ASU W.P. Carey School of Business | MSBA 2025

COLOR SCHEME:
- Primary: #057ce1 (Deep Blue)
- Secondary: #01b5f0 (Sky Blue)  
- Accent: #00e7fb (Cyan)

FEATURES:
- Enter any company name
- Shows TOP 5 COMPETITORS with LOGOS
- Auto-analyzes PRIMARY competitor
- Complete comparison
- N-GRAM ANALYSIS: Top 10 common keywords with trend lines & Venn diagram
- Full 6-month data coverage (June - November 2025)

USAGE:
streamlit run one_oak_flow_dashboard_v12.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import requests
import time
from collections import Counter
from textblob import TextBlob
import re
import warnings

warnings.filterwarnings('ignore')

# ============================================================================
# COMPANY LOGOS - Using logo.wine (reliable PNG source)
# ============================================================================
COMPANY_LOGOS = {
    # Major OTAs
    'airbnb': 'https://www.logo.wine/a/logo/Airbnb/Airbnb-Logo.wine.svg',
    'vrbo': 'https://www.logo.wine/a/logo/Vrbo/Vrbo-Logo.wine.svg',
    'booking': 'https://www.logo.wine/a/logo/Booking.com/Booking.com-Logo.wine.svg',
    'booking.com': 'https://www.logo.wine/a/logo/Booking.com/Booking.com-Logo.wine.svg',
    'expedia': 'https://www.logo.wine/a/logo/Expedia/Expedia-Logo.wine.svg',
    'hotels.com': 'https://www.logo.wine/a/logo/Hotels.com/Hotels.com-Logo.wine.svg',
    'agoda': 'https://www.logo.wine/a/logo/Agoda/Agoda-Logo.wine.svg',
    'tripadvisor': 'https://www.logo.wine/a/logo/Tripadvisor/Tripadvisor-Logo.wine.svg',
    
    # Hotel Chains
    'marriott': 'https://www.logo.wine/a/logo/Marriott_International/Marriott_International-Logo.wine.svg',
    'hilton': 'https://www.logo.wine/a/logo/Hilton_Hotels_%26_Resorts/Hilton_Hotels_%26_Resorts-Logo.wine.svg',
    
    # Property Management & Others
    'vacasa': 'https://www.logo.wine/a/logo/Vacasa/Vacasa-Logo.wine.svg',
    'sonder': 'https://www.logo.wine/a/logo/Sonder_(company)/Sonder_(company)-Logo.wine.svg',
    'kayak': 'https://www.logo.wine/a/logo/Kayak.com/Kayak.com-Logo.wine.svg',
    'trivago': 'https://www.logo.wine/a/logo/Trivago/Trivago-Logo.wine.svg',
    'priceline': 'https://www.logo.wine/a/logo/Priceline.com/Priceline.com-Logo.wine.svg',
    'homeaway': 'https://www.logo.wine/a/logo/HomeAway/HomeAway-Logo.wine.svg',
    
    # Default - empty string means show company initial
    'default': ''
}

def get_company_logo(company_name):
    """Get logo URL for a company"""
    company_lower = company_name.lower().strip()
    
    # Check for exact match
    if company_lower in COMPANY_LOGOS:
        return COMPANY_LOGOS[company_lower]
    
    # Check for partial match
    for key in COMPANY_LOGOS:
        if key in company_lower or company_lower in key:
            return COMPANY_LOGOS[key]
    
    # Return empty (will show company initial instead)
    return COMPANY_LOGOS['default']

# Page configuration
st.set_page_config(
    page_title="ONEOAK - Competitor Gap Analysis",
    page_icon="🌊",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS - New Color Theme (#057ce1, #01b5f0, #00e7fb)
st.markdown("""
    <style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
    
    /* Main app background - light blue gradient */
    .stApp {
        background: linear-gradient(180deg, #f0f9ff 0%, #e6f4ff 50%, #d9efff 100%);
        font-family: 'Inter', sans-serif;
    }
    
    /* Hide default Streamlit header */
    header[data-testid="stHeader"] {
        background: transparent;
    }
    
    /* Main container */
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1200px;
    }
    
    /* Logo and brand header */
    .brand-header {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 20px;
        margin-bottom: 10px;
    }
    
    .brand-name {
        font-size: 3.5rem;
        font-weight: 800;
        color: #1a1a2e;
        letter-spacing: -1px;
        font-family: 'Inter', sans-serif;
    }
    
    .wave-icon {
        font-size: 3rem;
    }
    
    .brand-url {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 30px;
        font-weight: 400;
    }
    
    /* Subtitle */
    .subtitle {
        text-align: center;
        color: #057ce1;
        font-size: 0.95rem;
        font-weight: 500;
        letter-spacing: 1px;
        text-transform: uppercase;
        margin-bottom: 15px;
    }
    
    /* Main headline */
    .main-headline {
        text-align: center;
        font-size: 2.8rem;
        font-weight: 700;
        color: #1a1a2e;
        line-height: 1.2;
        margin-bottom: 15px;
    }
    
    /* Description text */
    .description {
        text-align: center;
        font-size: 1.1rem;
        color: #666;
        max-width: 700px;
        margin: 0 auto 40px auto;
        line-height: 1.6;
    }
    
    /* Input container styling */
    .input-container {
        background: white;
        border-radius: 12px;
        padding: 8px 20px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
        border: 1px solid #e0f2ff;
        margin-bottom: 15px;
    }
    
    /* Text inputs */
    .stTextInput > div > div > input {
        background: white;
        border: 2px solid #e0f2ff;
        border-radius: 10px;
        padding: 15px 20px;
        font-size: 1rem;
        color: #333;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #057ce1;
        box-shadow: 0 0 0 3px rgba(5, 124, 225, 0.15);
    }
    
    .stTextInput > div > div > input::placeholder {
        color: #999;
    }
    
    /* Input labels */
    .input-label {
        color: #057ce1;
        font-size: 0.85rem;
        font-weight: 600;
        margin-bottom: 5px;
    }
    
    /* Primary button */
    .stButton > button {
        background: linear-gradient(135deg, #057ce1 0%, #01b5f0 100%);
        color: white;
        border: none;
        border-radius: 25px;
        padding: 12px 35px;
        font-size: 1rem;
        font-weight: 600;
        cursor: pointer;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(5, 124, 225, 0.3);
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(5, 124, 225, 0.4);
    }
    
    /* Add competitor link */
    .add-competitor {
        color: #057ce1;
        font-size: 0.95rem;
        font-weight: 500;
        cursor: pointer;
    }
    
    /* Feature cards at bottom */
    .feature-section {
        margin-top: 60px;
        padding-top: 40px;
        border-top: 1px solid #e0f2ff;
    }
    
    .feature-title {
        text-align: center;
        font-size: 1.5rem;
        font-weight: 600;
        color: #1a1a2e;
        margin-bottom: 40px;
    }
    
    .feature-card {
        text-align: center;
        padding: 30px 20px;
        background: white;
        border-radius: 16px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.05);
        transition: transform 0.3s ease;
    }
    
    .feature-card:hover {
        transform: translateY(-5px);
    }
    
    .feature-icon {
        font-size: 3rem;
        margin-bottom: 15px;
    }
    
    .feature-name {
        font-size: 1rem;
        font-weight: 600;
        color: #1a1a2e;
    }
    
    /* Competitor boxes */
    .competitor-box {
        background-color: white;
        padding: 20px;
        border-radius: 12px;
        border-left: 4px solid #01b5f0;
        margin: 12px 0;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
    }
    
    .primary-competitor {
        background: linear-gradient(135deg, #e6f4ff 0%, #d9efff 100%);
        border-left: 4px solid #057ce1;
    }
    
    /* Metrics styling */
    [data-testid="metric-container"] {
        background: white;
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.05);
    }
    
    /* Tabs styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: white;
        padding: 10px;
        border-radius: 12px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
    }
    
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 12px 24px;
        font-weight: 500;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #057ce1 0%, #01b5f0 100%);
        color: white;
    }
    
    /* Section headers */
    .section-header {
        font-size: 1.8rem;
        font-weight: 700;
        color: #1a1a2e;
        margin: 30px 0 20px 0;
    }
    
    /* Cards for results */
    .result-card {
        background: white;
        border-radius: 16px;
        padding: 25px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.05);
        margin-bottom: 20px;
    }
    
    /* Dataframe styling */
    .stDataFrame {
        border-radius: 12px;
        overflow: hidden;
    }
    
    /* Progress bar */
    .stProgress > div > div > div {
        background: linear-gradient(135deg, #057ce1 0%, #01b5f0 100%);
    }
    
    /* Success/Info/Warning messages */
    .stSuccess, .stInfo {
        background: white;
        border-radius: 10px;
        border-left: 4px solid #057ce1;
    }
    
    /* Sidebar if needed */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1a2e 0%, #2d2d44 100%);
    }
    
    [data-testid="stSidebar"] .stMarkdown {
        color: white;
    }
    
    /* Download buttons */
    .stDownloadButton > button {
        background: white;
        color: #057ce1;
        border: 2px solid #057ce1;
        border-radius: 25px;
        font-weight: 600;
    }
    
    .stDownloadButton > button:hover {
        background: #057ce1;
        color: white;
    }
    
    /* Divider */
    hr {
        border: none;
        height: 1px;
        background: linear-gradient(90deg, transparent, #c9e5ff, transparent);
        margin: 30px 0;
    }
    </style>
""", unsafe_allow_html=True)

# ============================================================================
# COLOR CONSTANTS
# ============================================================================
COLORS = {
    'primary': '#057ce1',      # Deep Blue
    'secondary': '#01b5f0',    # Sky Blue
    'accent': '#00e7fb',       # Cyan
    'dark': '#1a1a2e',
    'white': '#ffffff'
}

# ============================================================================
# TEXT PROCESSING
# ============================================================================

STOP_WORDS = {
    # Common English stop words
    'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
    'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'been',
    'be', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
    'should', 'may', 'might', 'can', 'this', 'that', 'these', 'those', 'i',
    'you', 'he', 'she', 'it', 'we', 'they', 'what', 'which', 'who', 'when',
    'where', 'why', 'how', 'all', 'each', 'every', 'both', 'few', 'more',
    'most', 'other', 'some', 'such', 'no', 'nor', 'not', 'only', 'own',
    'same', 'so', 'than', 'too', 'very', 'one', 'two', 'three', 'said',
    'says', 'like', 'get', 'go', 'new', 'year', 'years', 'also', 'make',
    
    # HTML/Web artifacts
    'chars', 'quot', 'read', 'https', 'http', 'www', 'com', 'html', 'href',
    'blank', 'target', 'window', 'open', 'click', 'link', 'url', 'amp',
    'nbsp', 'div', 'span', 'class', 'style', 'script', 'img', 'src',
    'return', 'false', 'true', 'null', 'undefined', 'function', 'var',
    'const', 'let', 'async', 'await', 'export', 'import', 'default',
    
    # Years and dates (not meaningful for analysis)
    '2020', '2021', '2022', '2023', '2024', '2025', '2026', '2027',
    'january', 'february', 'march', 'april', 'may', 'june', 'july',
    'august', 'september', 'october', 'november', 'december',
    'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday',
    
    # Generic/meaningless words
    'just', 'now', 'even', 'still', 'well', 'back', 'after', 'before',
    'over', 'under', 'again', 'further', 'then', 'once', 'here', 'there',
    'any', 'about', 'into', 'through', 'during', 'while', 'being', 'having',
    'doing', 'made', 'found', 'many', 'much', 'way', 'ways', 'thing', 'things',
    'something', 'nothing', 'everything', 'anything', 'someone', 'anyone',
    'time', 'times', 'today', 'tomorrow', 'yesterday', 'week', 'month',
    'first', 'last', 'next', 'best', 'good', 'great', 'right', 'high', 'long',
    'little', 'big', 'small', 'large', 'old', 'young', 'early', 'late',
    
    # Common news/article words
    'news', 'article', 'report', 'story', 'update', 'latest', 'breaking',
    'posted', 'published', 'written', 'author', 'source', 'according',
    'press', 'release', 'statement', 'announced', 'says', 'told', 'asked',
    'people', 'person', 'company', 'companies', 'business', 'businesses',
    'market', 'markets', 'industry', 'service', 'services', 'product', 'products',
    
    # Partial/truncated words (often from snippets)
    'expe', 'trav', 'book', 'hote', 'comp', 'serv', 'cont', 'info',
    
    # Common but not meaningful
    'use', 'used', 'using', 'help', 'want', 'need', 'know', 'think',
    'see', 'look', 'come', 'take', 'give', 'find', 'tell', 'try',
    'leave', 'call', 'keep', 'let', 'begin', 'seem', 'show', 'hear',
    'play', 'run', 'move', 'live', 'believe', 'hold', 'bring', 'happen',
    'write', 'provide', 'sit', 'stand', 'lose', 'pay', 'meet', 'include',
    'continue', 'set', 'learn', 'change', 'lead', 'understand', 'watch',
    'follow', 'stop', 'create', 'speak', 'read', 'allow', 'add', 'spend',
    'grow', 'win', 'offer', 'remember', 'love', 'consider', 'appear',
    'buy', 'wait', 'serve', 'die', 'send', 'expect', 'build', 'stay',
    'fall', 'cut', 'reach', 'kill', 'remain', 'suggest', 'raise', 'pass',
    'sell', 'require', 'report', 'decide', 'pull',
    
    # Numbers and single characters
    'zero', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten',
    'hundred', 'thousand', 'million', 'billion',
    
    # More generic terms
    'data', 'information', 'details', 'content', 'page', 'site', 'website',
    'online', 'digital', 'user', 'users', 'customer', 'customers',
    'available', 'free', 'full', 'real', 'able', 'sure', 'possible',
    'different', 'important', 'public', 'private', 'local', 'global',
    'national', 'international', 'world', 'state', 'states', 'country',
    'city', 'area', 'place', 'home', 'work', 'group', 'part', 'case',
    'point', 'number', 'fact', 'issue', 'problem', 'question', 'idea',
    'kind', 'head', 'hand', 'side', 'end', 'line', 'turn', 'form'
}

def simple_tokenize(text):
    """Simple tokenization with improved filtering"""
    text = text.lower()
    # Remove URLs
    text = re.sub(r'https?://\S+', ' ', text)
    # Remove HTML tags
    text = re.sub(r'<[^>]+>', ' ', text)
    # Remove special characters but keep alphanumeric
    text = re.sub(r'[^a-z0-9\s]', ' ', text)
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    
    words = text.split()
    
    # Filter words
    filtered_words = []
    for w in words:
        # Skip if too short or too long
        if len(w) < 4 or len(w) > 20:
            continue
        # Skip if in stop words
        if w in STOP_WORDS:
            continue
        # Skip if all digits
        if w.isdigit():
            continue
        # Skip if mostly digits (like "2025abc")
        digit_count = sum(c.isdigit() for c in w)
        if digit_count > len(w) * 0.5:
            continue
        # Skip common URL/HTML fragments
        if w in ['http', 'https', 'www', 'html', 'htm', 'php', 'asp', 'jsp']:
            continue
        
        filtered_words.append(w)
    
    return filtered_words

def extract_ngrams(text, n=2):
    """Extract n-grams from text"""
    words = simple_tokenize(text)
    if len(words) < n:
        return []
    
    ngrams = []
    for i in range(len(words) - n + 1):
        ngram = ' '.join(words[i:i+n])
        ngrams.append(ngram)
    
    return ngrams

def extract_all_ngrams(text, max_n=4):
    """Extract all n-grams from 1 to max_n"""
    all_ngrams = {}
    
    # Unigrams (n=1)
    all_ngrams[1] = simple_tokenize(text)
    
    # Bigrams, trigrams, 4-grams
    for n in range(2, max_n + 1):
        all_ngrams[n] = extract_ngrams(text, n)
    
    return all_ngrams

# N-gram stop phrases to filter out common but meaningless phrases
NGRAM_STOP_PHRASES = {
    # Common 2-word phrases
    'read more', 'click here', 'learn more', 'find out', 'check out',
    'according report', 'year year', 'last year', 'next year', 'this year',
    'united states', 'new york', 'los angeles', 'san francisco',
    
    # Common 3-word phrases
    'read full article', 'click read more', 'terms conditions apply',
    'according recent report', 'year over year',
    
    # Common 4-word phrases
    'read full story here', 'click here read more',
}

# ============================================================================
# COMPETITOR INTELLIGENCE ENGINE
# ============================================================================

class CompetitorIntelligence:
    """Enhanced competitor detection system"""
    
    def __init__(self):
        # Comprehensive competitor mapping
        self.competitors_database = {
            # OTAs (Online Travel Agencies)
            'airbnb': {
                'competitors': [
                    ('VRBO', 0.95, 'Direct OTA competitor, similar business model'),
                    ('Booking.com', 0.85, 'Major OTA player, broader market'),
                    ('Vacasa', 0.75, 'Property management + OTA hybrid'),
                    ('Expedia', 0.70, 'Parent company of VRBO, travel giant'),
                    ('HomeAway', 0.65, 'Now part of VRBO, vacation rentals')
                ],
                'category': 'OTA'
            },
            'vrbo': {
                'competitors': [
                    ('Airbnb', 0.95, 'Leading OTA competitor'),
                    ('Booking.com', 0.80, 'Major booking platform'),
                    ('Vacasa', 0.70, 'Property management leader'),
                    ('TripAdvisor Rentals', 0.65, 'Vacation rental listings'),
                    ('HomeToGo', 0.60, 'Vacation rental search engine')
                ],
                'category': 'OTA'
            },
            'booking': {
                'competitors': [
                    ('Expedia', 0.90, 'Direct OTA competitor'),
                    ('Airbnb', 0.85, 'Vacation rental leader'),
                    ('Hotels.com', 0.75, 'Hotel booking platform'),
                    ('VRBO', 0.70, 'Vacation rentals focus'),
                    ('Agoda', 0.65, 'Asia-focused booking')
                ],
                'category': 'OTA'
            },
            
            # Property Management Companies
            'vacasa': {
                'competitors': [
                    ('Evolve', 0.90, 'Direct property management competitor'),
                    ('TurnKey', 0.85, 'Vacation rental management'),
                    ('AvantStay', 0.75, 'Tech-enabled property management'),
                    ('Airbnb', 0.70, 'OTA with management services'),
                    ('Sonder', 0.65, 'Hospitality tech company')
                ],
                'category': 'Property Management'
            },
            'meredith': {
                'competitors': [
                    ('Vacasa', 0.85, 'Largest property management'),
                    ('Evolve', 0.80, 'Regional property management'),
                    ('TurnKey', 0.75, 'Vacation rental services'),
                    ('Local property managers', 0.70, 'Regional competition'),
                    ('Airbnb', 0.60, 'OTA platform')
                ],
                'category': 'Property Management'
            },
            'evolve': {
                'competitors': [
                    ('Vacasa', 0.90, 'Market leader'),
                    ('TurnKey', 0.85, 'Similar business model'),
                    ('AvantStay', 0.75, 'Tech-forward approach'),
                    ('Airbnb', 0.65, 'Platform competition'),
                    ('VRBO', 0.60, 'Distribution channel')
                ],
                'category': 'Property Management'
            },
            
            # Travel/Hospitality Giants
            'expedia': {
                'competitors': [
                    ('Booking.com', 0.95, 'Primary OTA competitor'),
                    ('Airbnb', 0.80, 'Vacation rental disruptor'),
                    ('TripAdvisor', 0.75, 'Travel platform'),
                    ('Google Travel', 0.70, 'Search integration'),
                    ('Marriott', 0.60, 'Hotel chain competition')
                ],
                'category': 'Travel Giant'
            }
        }
        
        # Default vacation rental competitors
        self.default_competitors = [
            ('Airbnb', 0.90, 'Leading vacation rental platform'),
            ('VRBO', 0.85, 'Vacation rentals by owner'),
            ('Booking.com', 0.75, 'Global accommodation booking'),
            ('Vacasa', 0.70, 'Property management leader'),
            ('Expedia', 0.65, 'Online travel agency')
        ]
    
    def get_top_competitors(self, company_name):
        """
        Get top 5 competitors for any company
        
        Returns:
            list of tuples: (competitor_name, relevance_score, reason)
        """
        company_lower = company_name.lower()
        
        # Check if company is in our database
        for key in self.competitors_database:
            if key in company_lower:
                company_data = self.competitors_database[key]
                competitors = company_data['competitors']
                category = company_data['category']
                
                return competitors, category
        
        # If not in database, return default competitors
        return self.default_competitors, 'Vacation Rental'

# ============================================================================
# DATA COLLECTOR
# ============================================================================

class OneOakFlowCollector:
    """Real-time data collector with full 6-month coverage (June - November 2025)"""
    
    def __init__(self):
        self.news_api_key = '7c7a6a2787234537bc58cc3fbfc78ca1'
        self.google_api_key = 'AIzaSyAZiaJXIPRmna5JARs6ZFptvvMLyUhfYe0'
        self.google_cx = '94117005dde484681'
        
        # NewsAPI - last 30 days (free tier limitation)
        self.newsapi_end = datetime.now()
        self.newsapi_start = self.newsapi_end - timedelta(days=30)
        
        # Full 6-month coverage: June 2025 to November 2025
        self.months = [
            {"name": "June 2025", "month": "2025-06", "start": "2025-06-01", "end": "2025-06-30"},
            {"name": "July 2025", "month": "2025-07", "start": "2025-07-01", "end": "2025-07-31"},
            {"name": "August 2025", "month": "2025-08", "start": "2025-08-01", "end": "2025-08-31"},
            {"name": "September 2025", "month": "2025-09", "start": "2025-09-01", "end": "2025-09-30"},
            {"name": "October 2025", "month": "2025-10", "start": "2025-10-01", "end": "2025-10-31"},
            {"name": "November 2025", "month": "2025-11", "start": "2025-11-01", "end": "2025-11-30"}
        ]
    
    def collect_company_data(self, company_name, progress_callback=None):
        """Collect data for a company from all 6 months"""
        all_data = []
        total_steps = 1 + len(self.months) * 2  # NewsAPI + Google (2 queries per month)
        current_step = 0
        
        # Step 1: NewsAPI (recent news - last 30 days)
        if progress_callback:
            progress_callback(current_step / total_steps, f"📰 Collecting recent news for {company_name}...")
        
        news_data = self._collect_newsapi(company_name)
        all_data.extend(news_data)
        current_step += 1
        
        # Step 2: Google Custom Search for EACH month (June - November)
        for month_info in self.months:
            if progress_callback:
                progress_callback(current_step / total_steps, f"🔍 {company_name} - {month_info['name']} (search 1)...")
            
            # First query: company + month
            google_data = self._collect_google_month(company_name, month_info)
            all_data.extend(google_data)
            current_step += 1
            time.sleep(0.5)
            
            if progress_callback:
                progress_callback(current_step / total_steps, f"🔍 {company_name} - {month_info['name']} (search 2)...")
            
            # Second query: company + month + news (for more coverage)
            google_data_news = self._collect_google_month_news(company_name, month_info)
            all_data.extend(google_data_news)
            current_step += 1
            time.sleep(0.5)
        
        if progress_callback:
            progress_callback(1.0, f"✅ {company_name} data collection complete!")
        
        if all_data:
            df = pd.DataFrame(all_data)
            df = df.drop_duplicates(subset=['url'], keep='first')
            
            # Ensure data is sorted by month
            if 'month' in df.columns:
                df = df.sort_values('month')
            
            return df
        else:
            return pd.DataFrame()
    
    def _collect_newsapi(self, company_name):
        """Collect from NewsAPI (last 30 days - free tier limitation)"""
        articles = []
        
        try:
            url = 'https://newsapi.org/v2/everything'
            params = {
                'q': company_name,
                'from': self.newsapi_start.strftime('%Y-%m-%d'),
                'to': self.newsapi_end.strftime('%Y-%m-%d'),
                'pageSize': 100,
                'language': 'en',
                'sortBy': 'relevancy',
                'apiKey': self.news_api_key
            }
            
            response = requests.get(url, params=params, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                
                for article in data.get('articles', [])[:50]:
                    if article.get('title') and article.get('content'):
                        pub_date = article['publishedAt']
                        try:
                            date_obj = datetime.fromisoformat(pub_date.replace('Z', '+00:00'))
                            month_str = date_obj.strftime('%Y-%m')
                            month_name = date_obj.strftime('%B %Y')
                        except:
                            month_str = datetime.now().strftime('%Y-%m')
                            month_name = datetime.now().strftime('%B %Y')
                        
                        articles.append({
                            'title': article['title'],
                            'content': article.get('content', ''),
                            'url': article['url'],
                            'source': article['source']['name'],
                            'published_date': pub_date,
                            'month': month_str,
                            'month_name': month_name,
                            'company': company_name,
                            'data_source': 'NewsAPI'
                        })
        except Exception as e:
            st.warning(f"⚠️ NewsAPI: {str(e)}")
        
        return articles
    
    def _collect_google_month(self, company_name, month_info):
        """Collect from Google Custom Search for specific month"""
        items = []
        
        try:
            query = f'{company_name} {month_info["name"]}'
            url = 'https://www.googleapis.com/customsearch/v1'
            params = {
                'key': self.google_api_key,
                'cx': self.google_cx,
                'q': query,
                'num': 10,
                'sort': f'date:r:{month_info["start"].replace("-", "")}:{month_info["end"].replace("-", "")}'
            }
            
            response = requests.get(url, params=params, timeout=15)
            
            if response.status_code == 200:
                results = response.json()
                
                for item in results.get('items', []):
                    items.append({
                        'title': item.get('title', ''),
                        'content': item.get('snippet', ''),
                        'url': item.get('link', ''),
                        'source': item.get('displayLink', ''),
                        'published_date': f"{month_info['month']}-15",
                        'month': month_info['month'],
                        'month_name': month_info['name'],
                        'company': company_name,
                        'data_source': 'Google_Search'
                    })
        except Exception as e:
            pass
        
        return items
    
    def _collect_google_month_news(self, company_name, month_info):
        """Collect additional news from Google for specific month"""
        items = []
        
        try:
            query = f'{company_name} news {month_info["name"]}'
            url = 'https://www.googleapis.com/customsearch/v1'
            params = {
                'key': self.google_api_key,
                'cx': self.google_cx,
                'q': query,
                'num': 10
            }
            
            response = requests.get(url, params=params, timeout=15)
            
            if response.status_code == 200:
                results = response.json()
                
                for item in results.get('items', []):
                    items.append({
                        'title': item.get('title', ''),
                        'content': item.get('snippet', ''),
                        'url': item.get('link', ''),
                        'source': item.get('displayLink', ''),
                        'published_date': f"{month_info['month']}-15",
                        'month': month_info['month'],
                        'month_name': month_info['name'],
                        'company': company_name,
                        'data_source': 'Google_Search'
                    })
        except Exception as e:
            pass
        
        return items
    
    def analyze_sentiment(self, df):
        """Add sentiment analysis"""
        sentiments = []
        polarities = []
        
        for _, row in df.iterrows():
            text = str(row.get('content', '')) + ' ' + str(row.get('title', ''))
            try:
                blob = TextBlob(text)
                polarity = blob.sentiment.polarity
                
                if polarity > 0.1:
                    sentiment = 'Positive'
                elif polarity < -0.1:
                    sentiment = 'Negative'
                else:
                    sentiment = 'Neutral'
                
                sentiments.append(sentiment)
                polarities.append(polarity)
            except:
                sentiments.append('Neutral')
                polarities.append(0.0)
        
        df['sentiment'] = sentiments
        df['polarity_score'] = polarities
        
        return df
    
    def extract_keywords(self, df, top_n=20, ngram_range=(1, 1)):
        """Extract keywords with n-gram support
        
        Args:
            df: DataFrame with articles
            top_n: Number of top keywords to return
            ngram_range: Tuple (min_n, max_n) for n-gram range
                - (1, 1) = unigrams only (default)
                - (1, 2) = unigrams and bigrams
                - (2, 3) = bigrams and trigrams
                - (1, 4) = all from unigrams to 4-grams
        """
        all_text = ' '.join(
            (str(row.get('content', '')) + ' ' + str(row.get('title', '')))
            for _, row in df.iterrows()
        )
        
        min_n, max_n = ngram_range
        all_terms = []
        
        for n in range(min_n, max_n + 1):
            if n == 1:
                terms = simple_tokenize(all_text)
            else:
                terms = extract_ngrams(all_text, n)
                # Filter out stop phrases
                terms = [t for t in terms if t not in NGRAM_STOP_PHRASES]
            all_terms.extend(terms)
        
        keyword_freq = Counter(all_terms).most_common(top_n)
        return keyword_freq
    
    def extract_keywords_by_ngram(self, df, top_n=10):
        """Extract keywords separately for each n-gram type
        
        Returns dict with keys 1, 2, 3, 4 for each n-gram type
        """
        all_text = ' '.join(
            (str(row.get('content', '')) + ' ' + str(row.get('title', '')))
            for _, row in df.iterrows()
        )
        
        results = {}
        
        # Unigrams
        unigrams = simple_tokenize(all_text)
        results[1] = Counter(unigrams).most_common(top_n)
        
        # Bigrams
        bigrams = extract_ngrams(all_text, 2)
        bigrams = [t for t in bigrams if t not in NGRAM_STOP_PHRASES]
        results[2] = Counter(bigrams).most_common(top_n)
        
        # Trigrams
        trigrams = extract_ngrams(all_text, 3)
        trigrams = [t for t in trigrams if t not in NGRAM_STOP_PHRASES]
        results[3] = Counter(trigrams).most_common(top_n)
        
        # 4-grams
        fourgrams = extract_ngrams(all_text, 4)
        fourgrams = [t for t in fourgrams if t not in NGRAM_STOP_PHRASES]
        results[4] = Counter(fourgrams).most_common(top_n)
        
        return results

# ============================================================================
# MAIN DASHBOARD
# ============================================================================

# SVG Wave Logo with new color scheme (#00e7fb, #01b5f0, #057ce1)
WAVE_LOGO_SVG = '''<svg width="60" height="50" viewBox="0 0 60 50" xmlns="http://www.w3.org/2000/svg">
  <path d="M0 12 Q15 4, 30 12 T60 12" stroke="#00e7fb" stroke-width="6" fill="none" stroke-linecap="round"/>
  <path d="M0 25 Q15 17, 30 25 T60 25" stroke="#01b5f0" stroke-width="6" fill="none" stroke-linecap="round"/>
  <path d="M0 38 Q15 30, 30 38 T60 38" stroke="#057ce1" stroke-width="6" fill="none" stroke-linecap="round"/>
</svg>'''

def main():
    # ========== HEADER SECTION ==========
    # Logo and Brand Name
    st.markdown(
        f'<div style="display: flex; align-items: center; justify-content: center; gap: 15px; margin-bottom: 5px; margin-top: 20px;">'
        f'<span style="font-size: 3.5rem; font-weight: 800; color: #1a1a2e; letter-spacing: -1px; font-family: Inter, sans-serif;">ONEOAK</span>'
        f'{WAVE_LOGO_SVG}'
        f'</div>',
        unsafe_allow_html=True
    )
    
    # Website URL
    st.markdown(
        '<p style="text-align: center; font-size: 1.2rem; color: #666; margin-bottom: 30px;">oneoakflow.com</p>',
        unsafe_allow_html=True
    )
    
    # Subtitle
    st.markdown(
        '<p style="text-align: center; color: #057ce1; font-size: 0.95rem; font-weight: 500; letter-spacing: 2px; text-transform: uppercase; margin-bottom: 15px;">COMPETITOR GAP ANALYSIS</p>',
        unsafe_allow_html=True
    )
    
    # Main Headline
    st.markdown(
        '<h1 style="text-align: center; font-size: 2.8rem; font-weight: 700; color: #1a1a2e; line-height: 1.2; margin-bottom: 20px;">Find the Gaps in Your<br>Competitive Intelligence</h1>',
        unsafe_allow_html=True
    )
    
    # Description - centered below headline
    st.markdown(
        '<p style="text-align: center; font-size: 1.1rem; color: #666; max-width: 700px; margin: 0 auto 40px auto; line-height: 1.6;">'
        'See how media coverage positions your competitors versus your brand. Compare strengths and '
        'weaknesses, and uncover the exact topics and trends where rivals get cited — but you don\'t.'
        '</p>',
        unsafe_allow_html=True
    )
    
    # ========== INPUT SECTION ==========
    # Center the input fields
    col_spacer1, col_main, col_spacer2 = st.columns([1, 2, 1])
    
    with col_main:
        # Company 1 Input
        st.markdown('<p style="color: #057ce1; font-size: 0.9rem; font-weight: 600; margin-bottom: 5px;">You</p>', unsafe_allow_html=True)
        company1 = st.text_input(
            "company1",
            placeholder="Enter your company name",
            key="company1",
            label_visibility="collapsed"
        )
        
        # Company 2 Input
        st.markdown('<p style="color: #057ce1; font-size: 0.9rem; font-weight: 600; margin-bottom: 5px; margin-top: 15px;">Add competitor</p>', unsafe_allow_html=True)
        company2 = st.text_input(
            "company2",
            placeholder="Leave empty for auto-detection of top 5",
            key="company2",
            label_visibility="collapsed"
        )
        
        # Button only - full width
        st.markdown("<br>", unsafe_allow_html=True)
        analyze_clicked = st.button("🚀 Run competitor analysis", type="primary", use_container_width=True)
    
    # ========== FEATURE CARDS SECTION ==========
    st.markdown("<br><br>", unsafe_allow_html=True)
    st.markdown(
        '<p style="text-align: center; font-size: 1.5rem; font-weight: 600; color: #1a1a2e; margin-bottom: 40px;">Competitor gap analysis for Vacation Rental Industry</p>',
        unsafe_allow_html=True
    )
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(
            '<div style="text-align: center; padding: 30px 20px; background: white; border-radius: 16px; box-shadow: 0 4px 20px rgba(0,0,0,0.05);">'
            '<div style="font-size: 3rem; margin-bottom: 15px;">🏆</div>'
            '<p style="font-size: 1rem; font-weight: 600; color: #1a1a2e; margin: 0;">Top 5 Competitors</p>'
            '</div>',
            unsafe_allow_html=True
        )
    
    with col2:
        st.markdown(
            '<div style="text-align: center; padding: 30px 20px; background: white; border-radius: 16px; box-shadow: 0 4px 20px rgba(0,0,0,0.05);">'
            '<div style="font-size: 3rem; margin-bottom: 15px;">😊</div>'
            '<p style="font-size: 1rem; font-weight: 600; color: #1a1a2e; margin: 0;">Sentiment Analysis</p>'
            '</div>',
            unsafe_allow_html=True
        )
    
    with col3:
        st.markdown(
            '<div style="text-align: center; padding: 30px 20px; background: white; border-radius: 16px; box-shadow: 0 4px 20px rgba(0,0,0,0.05);">'
            '<div style="font-size: 3rem; margin-bottom: 15px;">🔑</div>'
            '<p style="font-size: 1rem; font-weight: 600; color: #1a1a2e; margin: 0;">Keywords Visualization</p>'
            '</div>',
            unsafe_allow_html=True
        )
    
    with col4:
        st.markdown(
            '<div style="text-align: center; padding: 30px 20px; background: white; border-radius: 16px; box-shadow: 0 4px 20px rgba(0,0,0,0.05);">'
            '<div style="font-size: 3rem; margin-bottom: 15px;">📈</div>'
            '<p style="font-size: 1rem; font-weight: 600; color: #1a1a2e; margin: 0;">Trends</p>'
            '</div>',
            unsafe_allow_html=True
        )
    
    # ========== ANALYSIS SECTION ==========
    if analyze_clicked:
        if not company1:
            st.error("❌ Please enter your company name!")
            return
        
        # Initialize systems
        collector = OneOakFlowCollector()
        competitor_engine = CompetitorIntelligence()
        
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        def update_progress(progress, message):
            progress_bar.progress(progress)
            status_text.text(message)
        
        try:
            # PHASE 1: Analyze Company 1
            st.markdown("---")
            st.markdown(f'<p class="section-header"> Phase 1: Analyzing {company1}</p>', unsafe_allow_html=True)
            
            with st.spinner(f"Collecting data for {company1}..."):
                df1 = collector.collect_company_data(company1, update_progress)
            
            if df1.empty:
                st.error(f"❌ No data found for {company1}. Please check the company name.")
                return
            
            df1 = collector.analyze_sentiment(df1)
            st.success(f"✅ {company1}: Collected {len(df1)} articles from {df1['source'].nunique()} sources")
            
            # PHASE 2: Competitor Detection
            st.markdown("---")
            st.markdown('<p class="section-header"> Phase 2: Competitor Intelligence</p>', unsafe_allow_html=True)
            
            if not company2:
                # Show top 5 competitors
                competitors, category = competitor_engine.get_top_competitors(company1)
                
                st.markdown(f"###  Top 5 Competitors Detected ({category} Market)")
                
                # Display competitors in a grid
                st.markdown("---")
                
                # Create 5 columns for competitor cards
                cols = st.columns(5)
                
                for i, (comp_name, relevance, reason) in enumerate(competitors):
                    with cols[i]:
                        # Create initials (first letter of each word, max 2)
                        words = comp_name.replace('.com', '').replace('.', ' ').split()
                        initials = ''.join([w[0].upper() for w in words[:2]])
                        
                        # Determine colors based on rank
                        if i == 0:
                            bg_color = f"linear-gradient(135deg, #e6f4ff 0%, #d9efff 100%)"
                            border = f"3px solid {COLORS['primary']}"
                            badge_bg = COLORS['primary']
                            badge_text = "⭐ #1 PRIMARY"
                            name_color = COLORS['primary']
                            box_shadow = "0 4px 15px rgba(5, 124, 225, 0.2)"
                            init_gradient = f"linear-gradient(135deg, {COLORS['primary']}, {COLORS['secondary']})"
                        else:
                            bg_color = "white"
                            border = "2px solid #e0f2ff"
                            badge_bg = COLORS['secondary']
                            badge_text = f"#{i+1}"
                            name_color = "#1a1a2e"
                            box_shadow = "0 2px 10px rgba(0,0,0,0.05)"
                            init_gradient = f"linear-gradient(135deg, {COLORS['secondary']}, {COLORS['accent']})"
                        
                        # Render card with initials
                        st.markdown(f'''
                        <div style="background: {bg_color}; border-radius: 16px; padding: 20px; 
                                    text-align: center; border: {border}; min-height: 300px;
                                    box-shadow: {box_shadow};">
                            <div style="background: {badge_bg}; color: white; padding: 5px 12px; 
                                        border-radius: 20px; font-size: 0.75rem; font-weight: bold; 
                                        display: inline-block; margin-bottom: 15px;">{badge_text}</div>
                            <div style="height: 70px; display: flex; align-items: center; justify-content: center;">
                                <div style="width: 65px; height: 65px; background: {init_gradient}; 
                                     border-radius: 12px; display: flex; align-items: center; justify-content: center; 
                                     color: white; font-size: 1.5rem; font-weight: bold;">{initials}</div>
                            </div>
                            <h4 style="margin: 12px 0 8px 0; color: {name_color}; font-size: 1rem; font-weight: 600;">{comp_name}</h4>
                            <div style="background: {badge_bg}; color: white; padding: 8px 16px; 
                                        border-radius: 20px; font-weight: bold; font-size: 1.1rem; 
                                        display: inline-block; margin: 8px 0;">{relevance*100:.0f}%</div>
                            <p style="font-size: 0.75rem; color: #666; margin-top: 10px; line-height: 1.4;">{reason}</p>
                        </div>
                        ''', unsafe_allow_html=True)
                
                # Set primary competitor for analysis
                company2 = competitors[0][0]  # Get the name of #1 competitor
                
                st.markdown("---")
                st.info(f" **Proceeding with comparison:** {company1} vs {company2}")
            
            # PHASE 3: Analyze Company 2
            st.markdown("---")
            st.markdown(f'<p class="section-header"> Phase 3: Analyzing {company2}</p>', unsafe_allow_html=True)
            
            progress_bar.progress(0)
            
            with st.spinner(f"Collecting data for {company2}..."):
                df2 = collector.collect_company_data(company2, update_progress)
            
            if not df2.empty:
                df2 = collector.analyze_sentiment(df2)
                st.success(f"✅ {company2}: Collected {len(df2)} articles from {df2['source'].nunique()} sources")
            else:
                st.warning(f"⚠️ Limited data found for {company2}")
            
            progress_bar.empty()
            status_text.empty()
            
            # PHASE 4: Display Results
            st.markdown("---")
            display_results(df1, df2, company1, company2, collector)
            
        except Exception as e:
            st.error(f"❌ Error during analysis: {str(e)}")
            st.exception(e)

def display_results(df1, df2, company1, company2, collector):
    """Display comprehensive results"""
    
    st.markdown('<p class="section-header"> Analysis Results</p>', unsafe_allow_html=True)
    st.markdown(f"### {company1} vs {company2}")
    
    # Executive Summary
    st.markdown("---")
    st.markdown("###  Executive Summary")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label=f"{company1} Articles",
            value=len(df1),
            delta=f"+{len(df1[df1['data_source']=='NewsAPI'])} recent"
        )
    
    with col2:
        pos_pct1 = (df1['sentiment'] == 'Positive').sum() / len(df1) * 100
        st.metric(
            label=f"{company1} Positive",
            value=f"{pos_pct1:.1f}%",
            delta=f"{df1['polarity_score'].mean():.3f} polarity"
        )
    
    with col3:
        if not df2.empty:
            st.metric(
                label=f"{company2} Articles",
                value=len(df2),
                delta=f"+{len(df2[df2['data_source']=='NewsAPI'])} recent"
            )
    
    with col4:
        if not df2.empty:
            pos_pct2 = (df2['sentiment'] == 'Positive').sum() / len(df2) * 100
            st.metric(
                label=f"{company2} Positive",
                value=f"{pos_pct2:.1f}%",
                delta=f"{df2['polarity_score'].mean():.3f} polarity"
            )
    
    st.markdown("---")
    
    # Tabs with icons matching feature cards
    tab1, tab2, tab3, tab4 = st.tabs([
        "🏆 Overview", 
        "😊 Sentiment Analysis", 
        "🔑 Keywords", 
        "📈 Trends"
    ])
    
    with tab1:
        show_overview(df1, df2, company1, company2)
    
    with tab2:
        show_sentiment(df1, df2, company1, company2)
    
    with tab3:
        show_keywords(df1, df2, company1, company2, collector)
    
    with tab4:
        show_trends(df1, df2, company1, company2)
    
    # Download section
    st.markdown("---")
    st.markdown("## 💾 Download Data")
    
    col1, col2 = st.columns(2)
    
    with col1:
        csv1 = df1.to_csv(index=False)
        st.download_button(
            label=f"📥 Download {company1} Data (CSV)",
            data=csv1,
            file_name=f"{company1.lower().replace(' ', '_')}_data.csv",
            mime="text/csv"
        )
    
    with col2:
        if not df2.empty:
            csv2 = df2.to_csv(index=False)
            st.download_button(
                label=f"📥 Download {company2} Data (CSV)",
                data=csv2,
                file_name=f"{company2.lower().replace(' ', '_')}_data.csv",
                mime="text/csv"
            )

def show_overview(df1, df2, company1, company2):
    """Show overview"""
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown(f"### 📋 {company1}")
        st.write(f"**Total Articles:** {len(df1)}")
        st.write(f"**Unique Sources:** {df1['source'].nunique()}")
        st.write(f"**Coverage Period:** {df1['month'].min()} to {df1['month'].max()}")
        st.write(f"**Avg Polarity:** {df1['polarity_score'].mean():.3f}")
        
        st.markdown("**Top 5 Sources:**")
        for source, count in df1['source'].value_counts().head(5).items():
            st.write(f"- {source}: {count} articles")
    
    with col2:
        if not df2.empty:
            st.markdown(f"### 📋 {company2}")
            st.write(f"**Total Articles:** {len(df2)}")
            st.write(f"**Unique Sources:** {df2['source'].nunique()}")
            st.write(f"**Coverage Period:** {df2['month'].min()} to {df2['month'].max()}")
            st.write(f"**Avg Polarity:** {df2['polarity_score'].mean():.3f}")
            
            st.markdown("**Top 5 Sources:**")
            for source, count in df2['source'].value_counts().head(5).items():
                st.write(f"- {source}: {count} articles")

def show_sentiment(df1, df2, company1, company2):
    """Show sentiment analysis with professional pie charts"""
    col1, col2 = st.columns(2)
    
    # Professional blue color palette matching your example
    colors = ['#7ab8e1', '#1e5a8a', '#a8d4f0']  # Positive (light blue), Negative (dark blue), Neutral (medium blue)
    
    def create_sentiment_pie(df, company_name, ax):
        """Create a professional pie chart with exploded slice"""
        sent = df['sentiment'].value_counts()
        
        # Reorder to: Positive, Negative, Neutral for consistent display
        order = ['Positive', 'Negative', 'Neutral']
        values = [sent.get(s, 0) for s in order]
        total = sum(values)
        percentages = [v/total*100 if total > 0 else 0 for v in values]
        
        # Explode the neutral slice (like your example)
        explode = (0, 0, 0.08)
        
        # Create pie with white edge lines
        wedges, texts, autotexts = ax.pie(
            values, 
            labels=None,
            autopct='',
            colors=colors,
            startangle=90,
            explode=explode,
            wedgeprops={'edgecolor': 'white', 'linewidth': 3}
        )
        
        # Add percentage labels inside the pie
        for i, (wedge, pct) in enumerate(zip(wedges, percentages)):
            if pct > 0:
                angle = (wedge.theta2 + wedge.theta1) / 2
                x = 0.6 * np.cos(np.radians(angle))
                y = 0.6 * np.sin(np.radians(angle))
                ax.text(x, y, f'{pct:.1f}%', ha='center', va='center', 
                       fontsize=14, fontweight='bold', color='white')
        
        # Add labels outside the pie
        label_positions = [
            (1.2, -0.3, 'Positive'),   # Right side
            (0, 1.3, 'Negative'),       # Top
            (-1.2, 0, 'Neutral')        # Left side
        ]
        
        for i, (lx, ly, label) in enumerate(label_positions):
            if percentages[i] > 0:
                ax.text(lx, ly, label, ha='center', va='center', 
                       fontsize=12, fontweight='bold', color='#4a5568')
        
        ax.set_title(f'{company_name} Sentiment Distribution', fontsize=16, fontweight='bold', pad=20)
        ax.set_facecolor('white')
    
    with col1:
        st.markdown(f"### {company1} Sentiment Distribution")
        fig, ax = plt.subplots(figsize=(8, 8))
        fig.patch.set_facecolor('white')
        create_sentiment_pie(df1, company1, ax)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close()
    
    with col2:
        if not df2.empty:
            st.markdown(f"### {company2} Sentiment Distribution")
            fig, ax = plt.subplots(figsize=(8, 8))
            fig.patch.set_facecolor('white')
            create_sentiment_pie(df2, company2, ax)
            plt.tight_layout()
            st.pyplot(fig)
            plt.close()

def show_keywords(df1, df2, company1, company2, collector):
    """Show keyword analysis with packed bubble charts and n-gram support"""
    
    # ========================================================================
    # N-GRAM SELECTOR
    # ========================================================================
    st.markdown("## 🫧 Keyword & N-Gram Analysis")
    
    # N-gram selection tabs
    ngram_tab1, ngram_tab2, ngram_tab3, ngram_tab4, ngram_tab_all = st.tabs([
        "📝 Unigrams (Single Words)", 
        "📝 Bigrams (2-Word Phrases)", 
        "📝 Trigrams (3-Word Phrases)", 
        "📝 4-Grams (4-Word Phrases)",
        "📊 All N-Grams Combined"
    ])
    
    # Get keywords for all n-gram types
    kw1_by_ngram = collector.extract_keywords_by_ngram(df1, 10)
    kw2_by_ngram = collector.extract_keywords_by_ngram(df2, 10) if not df2.empty else {1: [], 2: [], 3: [], 4: []}
    
    # Function to create packed bubble chart (defined once, used in all tabs)
    def create_packed_bubble_chart(keywords_data, company_name, color_palette):
        """Create a packed bubble chart like the UK expenditure visualization"""
        
        if not keywords_data:
            return None
        
        fig, ax = plt.subplots(figsize=(10, 10))
        
        # Extract data
        keywords = [k[0].capitalize() for k in keywords_data]
        frequencies = [k[1] for k in keywords_data]
        max_freq = max(frequencies)
        min_freq = min(frequencies)
        
        # Normalize sizes for bubble radius using square root for better visual scaling
        min_radius = 0.5
        max_radius = 1.8
        
        radii = []
        for freq in frequencies:
            if max_freq == min_freq:
                r = (min_radius + max_radius) / 2
            else:
                ratio = (freq - min_freq) / (max_freq - min_freq)
                r = min_radius + (max_radius - min_radius) * np.sqrt(ratio)
            radii.append(r)
        
        # Sort by size (largest first)
        sorted_indices = sorted(range(len(frequencies)), key=lambda i: frequencies[i], reverse=True)
        sorted_keywords = [keywords[i] for i in sorted_indices]
        sorted_frequencies = [frequencies[i] for i in sorted_indices]
        sorted_radii = [radii[i] for i in sorted_indices]
        sorted_colors = [color_palette[i] for i in sorted_indices]
        
        # Circle packing algorithm - place circles without overlap
        positions = []
        
        def circles_overlap(x1, y1, r1, x2, y2, r2, padding=0.08):
            """Check if two circles overlap with padding"""
            distance = np.sqrt((x2 - x1)**2 + (y2 - y1)**2)
            return distance < (r1 + r2 + padding)
        
        def find_valid_position(radius, existing_positions, existing_radii):
            """Find a position that doesn't overlap with existing circles"""
            if not existing_positions:
                return (0.8, -0.3)  # First bubble position (bottom right like example)
            
            # Try positions in expanding spiral pattern
            for attempt in range(500):
                if attempt < 50:
                    # First try positions close to existing bubbles
                    for i, (ex, ey) in enumerate(existing_positions):
                        for angle in np.linspace(0, 2*np.pi, 12, endpoint=False):
                            dist = existing_radii[i] + radius + 0.15
                            x = ex + dist * np.cos(angle)
                            y = ey + dist * np.sin(angle)
                            
                            # Check if valid
                            valid = True
                            for j, (px, py) in enumerate(existing_positions):
                                if circles_overlap(x, y, radius, px, py, existing_radii[j]):
                                    valid = False
                                    break
                            
                            if valid and abs(x) < 4.0 and abs(y) < 4.0:
                                return (x, y)
                else:
                    # Random placement as fallback
                    angle = np.random.uniform(0, 2*np.pi)
                    dist = np.random.uniform(1, 3.0)
                    x = dist * np.cos(angle)
                    y = dist * np.sin(angle)
                    
                    valid = True
                    for j, (px, py) in enumerate(existing_positions):
                        if circles_overlap(x, y, radius, px, py, existing_radii[j]):
                            valid = False
                            break
                    
                    if valid:
                        return (x, y)
            
            # Fallback position
            return (np.random.uniform(-2, 2), np.random.uniform(-2, 2))
        
        # Place all circles
        placed_positions = []
        placed_radii = []
        
        for i in range(len(sorted_keywords)):
            pos = find_valid_position(sorted_radii[i], placed_positions, placed_radii)
            placed_positions.append(pos)
            placed_radii.append(sorted_radii[i])
        
        # Draw bubbles
        for i in range(len(sorted_keywords)):
            x, y = placed_positions[i]
            radius = sorted_radii[i]
            keyword = sorted_keywords[i]
            freq = sorted_frequencies[i]
            color = sorted_colors[i]
            
            # Draw circle
            circle = plt.Circle((x, y), radius, color=color, alpha=0.9, ec='white', linewidth=2.5)
            ax.add_patch(circle)
            
            # Font sizes based on radius
            font_size_keyword = max(9, min(16, int(radius * 11)))
            font_size_freq = max(8, min(13, int(radius * 8)))
            
            # Keyword name
            ax.text(x, y + radius * 0.12, keyword, ha='center', va='center', 
                   fontsize=font_size_keyword, fontweight='bold', color='white')
            
            # Frequency
            ax.text(x, y - radius * 0.25, f'({freq})', ha='center', va='center', 
                   fontsize=font_size_freq, color='white', alpha=0.95)
        
        # Set axis properties - expanded boundaries to prevent cutoff
        ax.set_xlim(-6, 6)
        ax.set_ylim(-6, 6)
        ax.set_aspect('equal')
        ax.axis('off')
        ax.set_title(f'Top 10 Keywords - {company_name}', fontsize=18, fontweight='bold', pad=20)
        
        # White background
        ax.set_facecolor('white')
        fig.patch.set_facecolor('white')
        
        plt.tight_layout()
        return fig
    
    # Color palettes - dark navy for largest, lighter blues for smaller
    colors_company1 = [
        '#1a365d', '#2563eb', '#3b82f6', '#60a5fa', '#93c5fd',
        '#2563eb', '#3b82f6', '#60a5fa', '#93c5fd', '#bfdbfe'
    ]
    
    colors_company2 = [
        '#1a365d', '#0369a1', '#0284c7', '#0ea5e9', '#38bdf8',
        '#0369a1', '#0284c7', '#0ea5e9', '#38bdf8', '#7dd3fc'
    ]
    
    # Function to display bubble charts for a specific n-gram type
    def display_ngram_bubbles(n, ngram_name):
        """Display bubble charts for a specific n-gram type"""
        kw1 = kw1_by_ngram.get(n, [])
        kw2 = kw2_by_ngram.get(n, [])
        
        if not kw1 and not kw2:
            st.warning(f"No {ngram_name} found in the data.")
            return
        
        st.markdown(f"### Top 10 {ngram_name}")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if kw1:
                fig1 = create_packed_bubble_chart(kw1, company1, colors_company1)
                if fig1:
                    st.pyplot(fig1)
                    plt.close()
                
                st.markdown(f"**{company1} {ngram_name}:**")
                kw_df1 = pd.DataFrame(kw1, columns=[ngram_name.rstrip('s'), 'Frequency'])
                st.dataframe(kw_df1, use_container_width=True, hide_index=True)
            else:
                st.info(f"No {ngram_name} found for {company1}")
        
        with col2:
            if kw2:
                fig2 = create_packed_bubble_chart(kw2, company2, colors_company2)
                if fig2:
                    st.pyplot(fig2)
                    plt.close()
                
                st.markdown(f"**{company2} {ngram_name}:**")
                kw_df2 = pd.DataFrame(kw2, columns=[ngram_name.rstrip('s'), 'Frequency'])
                st.dataframe(kw_df2, use_container_width=True, hide_index=True)
            elif not df2.empty:
                st.info(f"No {ngram_name} found for {company2}")
    
    # Display content in each tab
    with ngram_tab1:
        display_ngram_bubbles(1, "Unigrams (Single Words)")
    
    with ngram_tab2:
        display_ngram_bubbles(2, "Bigrams (2-Word Phrases)")
    
    with ngram_tab3:
        display_ngram_bubbles(3, "Trigrams (3-Word Phrases)")
    
    with ngram_tab4:
        display_ngram_bubbles(4, "4-Grams (4-Word Phrases)")
    
    with ngram_tab_all:
        st.markdown("### 📊 All N-Grams Combined Overview")
        
        # Show summary table for all n-grams
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown(f"**{company1} - All N-Grams**")
            all_kw1 = []
            for n in range(1, 5):
                for kw, freq in kw1_by_ngram.get(n, [])[:5]:
                    all_kw1.append({'N-Gram Type': f'{n}-gram', 'Phrase': kw, 'Frequency': freq})
            if all_kw1:
                st.dataframe(pd.DataFrame(all_kw1), use_container_width=True, hide_index=True)
        
        with col2:
            if not df2.empty:
                st.markdown(f"**{company2} - All N-Grams**")
                all_kw2 = []
                for n in range(1, 5):
                    for kw, freq in kw2_by_ngram.get(n, [])[:5]:
                        all_kw2.append({'N-Gram Type': f'{n}-gram', 'Phrase': kw, 'Frequency': freq})
                if all_kw2:
                    st.dataframe(pd.DataFrame(all_kw2), use_container_width=True, hide_index=True)
    
    # ========================================================================
    # N-GRAM ANALYSIS - COMMON KEYWORDS BETWEEN TWO COMPANIES
    # ========================================================================
    if not df2.empty:
        st.markdown("---")
        st.markdown("## 📊 N-Gram Comparison: Common Patterns Between Companies")
        st.markdown(f"*Analyzing shared patterns between **{company1}** and **{company2}***")
        
        # N-gram selector for comparison
        ngram_option = st.selectbox(
            "Select N-Gram Type for Comparison:",
            options=[1, 2, 3, 4],
            format_func=lambda x: {1: "Unigrams (Single Words)", 2: "Bigrams (2-Word Phrases)", 
                                   3: "Trigrams (3-Word Phrases)", 4: "4-Grams (4-Word Phrases)"}[x],
            index=0
        )
        
        # Get keywords with frequencies for selected n-gram type
        kw1_dict = dict(collector.extract_keywords(df1, 50, ngram_range=(ngram_option, ngram_option)))
        kw2_dict = dict(collector.extract_keywords(df2, 50, ngram_range=(ngram_option, ngram_option)))
        
        kw1_set = set(kw1_dict.keys())
        kw2_set = set(kw2_dict.keys())
        
        # Find common keywords
        common_keywords = kw1_set & kw2_set
        unique1 = kw1_set - kw2_set
        unique2 = kw2_set - kw1_set
        
        # Calculate combined frequency for common keywords and get top 10
        common_with_freq = []
        for kw in common_keywords:
            combined_freq = kw1_dict[kw] + kw2_dict[kw]
            common_with_freq.append({
                'keyword': kw,
                'company1_freq': kw1_dict[kw],
                'company2_freq': kw2_dict[kw],
                'combined_freq': combined_freq
            })
        
        # Sort by combined frequency and get top 10
        common_with_freq = sorted(common_with_freq, key=lambda x: x['combined_freq'], reverse=True)[:10]
        
        ngram_label = {1: "Unigrams", 2: "Bigrams", 3: "Trigrams", 4: "4-Grams"}[ngram_option]
        
        if common_with_freq:
            # ----------------------------------------------------------------
            # SECTION 1: Top 10 Common Keywords Table
            # ----------------------------------------------------------------
            st.markdown(f"### 🔝 Top 10 Common {ngram_label}")
            
            common_df = pd.DataFrame(common_with_freq)
            common_df.columns = [ngram_label.rstrip('s'), f'{company1} Freq', f'{company2} Freq', 'Combined Freq']
            common_df.index = range(1, len(common_df) + 1)
            common_df.index.name = 'Rank'
            
            st.dataframe(common_df, use_container_width=True)
            
            # ----------------------------------------------------------------
            # SECTION 2: Frequency Comparison Bar Chart
            # ----------------------------------------------------------------
            st.markdown(f"### 📊 Common {ngram_label} Frequency Comparison")
            
            fig, ax = plt.subplots(figsize=(14, 8))
            
            keywords = [item['keyword'] for item in common_with_freq]
            x = np.arange(len(keywords))
            width = 0.35
            
            bars1 = ax.bar(x - width/2, [item['company1_freq'] for item in common_with_freq], 
                          width, label=company1, color='#057ce1', edgecolor='white', linewidth=1)
            bars2 = ax.bar(x + width/2, [item['company2_freq'] for item in common_with_freq], 
                          width, label=company2, color='#01b5f0', edgecolor='white', linewidth=1)
            
            ax.set_xlabel('Keywords', fontsize=12, fontweight='bold')
            ax.set_ylabel('Frequency', fontsize=12, fontweight='bold')
            ax.set_title(f'Top 10 Common {ngram_label} - Frequency Comparison', fontsize=14, fontweight='bold', pad=20)
            ax.set_xticks(x)
            ax.set_xticklabels(keywords, rotation=45, ha='right', fontsize=10)
            ax.legend(fontsize=11)
            ax.grid(axis='y', alpha=0.3, linestyle='--')
            
            # Add value labels on bars
            for bar in bars1:
                height = bar.get_height()
                ax.annotate(f'{int(height)}', xy=(bar.get_x() + bar.get_width()/2, height),
                           xytext=(0, 3), textcoords="offset points", ha='center', va='bottom', fontsize=9)
            for bar in bars2:
                height = bar.get_height()
                ax.annotate(f'{int(height)}', xy=(bar.get_x() + bar.get_width()/2, height),
                           xytext=(0, 3), textcoords="offset points", ha='center', va='bottom', fontsize=9)
            
            plt.tight_layout()
            st.pyplot(fig)
            plt.close()
            
            # ----------------------------------------------------------------
            # SECTION 3: Venn Diagram
            # ----------------------------------------------------------------
            st.markdown(f"### 🔗 {ngram_label} Overlap Venn Diagram")
            
            fig, ax = plt.subplots(figsize=(12, 8))
            fig.patch.set_facecolor('white')
            ax.set_facecolor('white')
            
            from matplotlib.patches import Circle
            
            # Circle positions and sizes - simple transparent overlapping
            circle1 = Circle((-0.3, 0), 0.5, alpha=0.5, color='#057ce1', label=company1)
            circle2 = Circle((0.3, 0), 0.5, alpha=0.5, color='#01b5f0', label=company2)
            
            ax.add_patch(circle1)
            ax.add_patch(circle2)
            
            # Add text labels with counts - white text
            ax.text(-0.55, 0, f'{company1}\nOnly\n({len(unique1)})', 
                   ha='center', va='center', fontsize=13, fontweight='bold', color='white')
            ax.text(0.55, 0, f'{company2}\nOnly\n({len(unique2)})', 
                   ha='center', va='center', fontsize=13, fontweight='bold', color='white')
            ax.text(0, 0, f'Common\n({len(common_keywords)})', 
                   ha='center', va='center', fontsize=14, fontweight='bold', color='white')
            
            # Add title and styling
            ax.set_xlim(-1.2, 1.2)
            ax.set_ylim(-0.8, 0.8)
            ax.set_aspect('equal')
            ax.axis('off')
            ax.set_title(f'{ngram_label} Overlap: {company1} vs {company2}', 
                        fontsize=16, fontweight='bold', pad=20, color='#1e5a8a')
            
            # Add legend
            ax.legend([circle1, circle2], [f'{company1} ({len(kw1_set)} {ngram_label.lower()})', 
                                           f'{company2} ({len(kw2_set)} {ngram_label.lower()})'],
                     loc='upper right', fontsize=10)
            
            plt.tight_layout()
            st.pyplot(fig)
            plt.close()
            
            # Display keyword lists
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.markdown(f"**🔵 Unique to {company1} ({len(unique1)})**")
                st.write(", ".join(list(unique1)[:15]))
            
            with col2:
                st.markdown(f"**🟣 Common {ngram_label} ({len(common_keywords)})**")
                st.write(", ".join([item['keyword'] for item in common_with_freq]))
            
            with col3:
                st.markdown(f"**🔵 Unique to {company2} ({len(unique2)})**")
                st.write(", ".join(list(unique2)[:15]))
            
            # ----------------------------------------------------------------
            # SECTION 4: Common Keywords Trend Lines Over Time
            # ----------------------------------------------------------------
            st.markdown("---")
            st.markdown(f"### 📈 Common {ngram_label} Trend Over Time")
            st.markdown(f"*How the frequency of top common {ngram_label.lower()} changed month-by-month*")
            
            # Get monthly keyword frequencies for top 5 common keywords
            top_5_common = [item['keyword'] for item in common_with_freq[:5]]
            months = sorted(df1['month'].unique())
            
            # Function to count keyword frequency per month
            def get_monthly_keyword_freq(df, keyword, months):
                monthly_freq = []
                for month in months:
                    month_df = df[df['month'] == month]
                    text = ' '.join(
                        (str(row.get('content', '')) + ' ' + str(row.get('title', '')))
                        for _, row in month_df.iterrows()
                    )
                    words = simple_tokenize(text)
                    freq = words.count(keyword)
                    monthly_freq.append(freq)
                return monthly_freq
            
            # Create subplot for each keyword showing both companies
            fig, axes = plt.subplots(2, 3, figsize=(16, 10))
            axes = axes.flatten()
            
            # Dynamically generate month names from actual data
            month_name_map = {
                '01': 'Jan', '02': 'Feb', '03': 'Mar', '04': 'Apr',
                '05': 'May', '06': 'Jun', '07': 'Jul', '08': 'Aug',
                '09': 'Sep', '10': 'Oct', '11': 'Nov', '12': 'Dec'
            }
            month_names = []
            for m in months:
                try:
                    month_num = m.split('-')[1]
                    month_names.append(month_name_map.get(month_num, month_num))
                except:
                    month_names.append(m)
            
            for idx, keyword in enumerate(top_5_common):
                ax = axes[idx]
                
                freq1 = get_monthly_keyword_freq(df1, keyword, months)
                freq2 = get_monthly_keyword_freq(df2, keyword, months)
                
                x = np.arange(len(month_names))
                
                # Create smooth curves using interpolation
                if len(x) > 2:
                    
                    x_smooth = np.linspace(x.min(), x.max(), 100)
                    
                    # Smooth curve for company 1
                    try:
                        spl1 = make_interp_spline(x, freq1, k=min(3, len(x)-1))
                        freq1_smooth = spl1(x_smooth)
                        freq1_smooth = np.maximum(freq1_smooth, 0)  # No negative values
                        ax.fill_between(x_smooth, freq1_smooth, alpha=0.3, color='#93c5fd')
                        ax.plot(x_smooth, freq1_smooth, linewidth=2.5, color='#057ce1', label=company1)
                        ax.scatter(x, freq1, s=60, color='#057ce1', zorder=5, edgecolors='white', linewidths=1.5)
                    except:
                        ax.fill_between(x, freq1, alpha=0.3, color='#93c5fd')
                        ax.plot(x, freq1, marker='o', linewidth=2.5, color='#057ce1', label=company1)
                    
                    # Smooth curve for company 2
                    try:
                        spl2 = make_interp_spline(x, freq2, k=min(3, len(x)-1))
                        freq2_smooth = spl2(x_smooth)
                        freq2_smooth = np.maximum(freq2_smooth, 0)
                        ax.plot(x_smooth, freq2_smooth, linewidth=2.5, color='#1e3a5f', label=company2)
                        ax.scatter(x, freq2, s=60, color='#1e3a5f', zorder=5, marker='s', edgecolors='white', linewidths=1.5)
                    except:
                        ax.plot(x, freq2, marker='s', linewidth=2.5, color='#1e3a5f', label=company2)
                else:
                    ax.fill_between(x, freq1, alpha=0.3, color='#93c5fd')
                    ax.plot(x, freq1, marker='o', linewidth=2.5, color='#057ce1', label=company1)
                    ax.plot(x, freq2, marker='s', linewidth=2.5, color='#1e3a5f', label=company2)
                
                ax.set_xticks(x)
                ax.set_xticklabels(month_names, fontsize=9)
                ax.set_title(f'"{keyword}"', fontsize=12, fontweight='bold')
                ax.set_ylabel('Frequency', fontsize=9)
                ax.legend(fontsize=8, loc='upper left')
                ax.set_ylim(bottom=0)
                ax.set_facecolor('white')
                ax.spines['top'].set_visible(False)
                ax.spines['right'].set_visible(False)
            
            # Use the 6th subplot for combined trend
            ax = axes[5]
            
            # Combined frequency trend for all top 5 keywords
            combined_freq1 = [0] * len(months)
            combined_freq2 = [0] * len(months)
            
            for keyword in top_5_common:
                freq1 = get_monthly_keyword_freq(df1, keyword, months)
                freq2 = get_monthly_keyword_freq(df2, keyword, months)
                combined_freq1 = [a + b for a, b in zip(combined_freq1, freq1)]
                combined_freq2 = [a + b for a, b in zip(combined_freq2, freq2)]
            
            x = np.arange(len(month_names))
            
            # Create smooth curves for combined chart
            if len(x) > 2:
                
                x_smooth = np.linspace(x.min(), x.max(), 100)
                
                try:
                    spl1 = make_interp_spline(x, combined_freq1, k=min(3, len(x)-1))
                    freq1_smooth = spl1(x_smooth)
                    freq1_smooth = np.maximum(freq1_smooth, 0)
                    ax.fill_between(x_smooth, freq1_smooth, alpha=0.3, color='#93c5fd')
                    ax.plot(x_smooth, freq1_smooth, linewidth=3, color='#057ce1', label=company1)
                    ax.scatter(x, combined_freq1, s=80, color='#057ce1', zorder=5, edgecolors='white', linewidths=2)
                except:
                    ax.fill_between(x, combined_freq1, alpha=0.3, color='#93c5fd')
                    ax.plot(x, combined_freq1, marker='o', linewidth=3, color='#057ce1', label=company1)
                
                try:
                    spl2 = make_interp_spline(x, combined_freq2, k=min(3, len(x)-1))
                    freq2_smooth = spl2(x_smooth)
                    freq2_smooth = np.maximum(freq2_smooth, 0)
                    ax.plot(x_smooth, freq2_smooth, linewidth=3, color='#1e3a5f', label=company2)
                    ax.scatter(x, combined_freq2, s=80, color='#1e3a5f', zorder=5, marker='s', edgecolors='white', linewidths=2)
                except:
                    ax.plot(x, combined_freq2, marker='s', linewidth=3, color='#1e3a5f', label=company2)
            else:
                ax.fill_between(x, combined_freq1, alpha=0.3, color='#93c5fd')
                ax.plot(x, combined_freq1, marker='o', linewidth=3, color='#057ce1', label=company1)
                ax.plot(x, combined_freq2, marker='s', linewidth=3, color='#1e3a5f', label=company2)
            
            ax.set_xticks(x)
            ax.set_xticklabels(month_names, fontsize=9)
            ax.set_title('Combined Top 5 Keywords', fontsize=12, fontweight='bold')
            ax.set_ylabel('Total Frequency', fontsize=9)
            ax.legend(fontsize=8)
            ax.set_ylim(bottom=0)
            ax.set_facecolor('white')
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            
            plt.suptitle(f'Common Keywords Monthly Trends: {company1} vs {company2}', 
                        fontsize=14, fontweight='bold', y=1.02)
            plt.tight_layout()
            st.pyplot(fig)
            plt.close()
            
            # ----------------------------------------------------------------
            # SECTION 5: Summary Statistics
            # ----------------------------------------------------------------
            st.markdown("---")
            st.markdown("### 📋 N-Gram Analysis Summary")
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                overlap_pct = len(common_keywords) / len(kw1_set | kw2_set) * 100
                st.metric("Keyword Overlap", f"{overlap_pct:.1f}%", 
                         help="Percentage of keywords shared between both companies")
            
            with col2:
                st.metric("Common Keywords", len(common_keywords),
                         help="Total number of keywords appearing in both companies' coverage")
            
            with col3:
                st.metric(f"Unique to {company1}", len(unique1),
                         help=f"Keywords appearing only in {company1}'s coverage")
            
            with col4:
                st.metric(f"Unique to {company2}", len(unique2),
                         help=f"Keywords appearing only in {company2}'s coverage")
        
        else:
            st.warning("⚠️ No common keywords found between the two companies.")

def show_trends(df1, df2, company1, company2):
    """Show trend analysis with smooth area charts"""
    st.markdown("### 📈 Media Coverage Over Time")
    
    fig, ax = plt.subplots(figsize=(14, 7))
    
    m1 = df1.groupby('month').size()
    months = sorted(df1['month'].unique())
    
    # Dynamically generate month labels
    month_name_map = {
        '01': 'Jan', '02': 'Feb', '03': 'Mar', '04': 'Apr',
        '05': 'May', '06': 'Jun', '07': 'Jul', '08': 'Aug',
        '09': 'Sep', '10': 'Oct', '11': 'Nov', '12': 'Dec'
    }
    labels = []
    for m in months:
        try:
            month_num = m.split('-')[1]
            labels.append(month_name_map.get(month_num, month_num))
        except:
            labels.append(m)
    
    x = np.arange(len(labels))
    values1 = [m1.get(m, 0) for m in months]
    
    # Create smooth curves
    if len(x) > 2:
        
        x_smooth = np.linspace(x.min(), x.max(), 100)
        
        try:
            spl1 = make_interp_spline(x, values1, k=min(3, len(x)-1))
            values1_smooth = spl1(x_smooth)
            values1_smooth = np.maximum(values1_smooth, 0)
            ax.fill_between(x_smooth, values1_smooth, alpha=0.3, color='#93c5fd')
            ax.plot(x_smooth, values1_smooth, linewidth=3, color='#057ce1', label=company1)
            ax.scatter(x, values1, s=100, color='#057ce1', zorder=5, edgecolors='white', linewidths=2)
        except:
            ax.fill_between(x, values1, alpha=0.3, color='#93c5fd')
            ax.plot(x, values1, marker='o', linewidth=3, color='#057ce1', label=company1, markersize=10)
        
        if not df2.empty:
            m2 = df2.groupby('month').size()
            values2 = [m2.get(m, 0) for m in months]
            try:
                spl2 = make_interp_spline(x, values2, k=min(3, len(x)-1))
                values2_smooth = spl2(x_smooth)
                values2_smooth = np.maximum(values2_smooth, 0)
                ax.plot(x_smooth, values2_smooth, linewidth=3, color='#1e3a5f', label=company2)
                ax.scatter(x, values2, s=100, color='#1e3a5f', zorder=5, marker='s', edgecolors='white', linewidths=2)
            except:
                ax.plot(x, values2, marker='s', linewidth=3, color='#1e3a5f', label=company2, markersize=10)
    else:
        ax.fill_between(x, values1, alpha=0.3, color='#93c5fd')
        ax.plot(x, values1, marker='o', linewidth=3, color='#057ce1', label=company1, markersize=10)
        if not df2.empty:
            m2 = df2.groupby('month').size()
            values2 = [m2.get(m, 0) for m in months]
            ax.plot(x, values2, marker='s', linewidth=3, color='#1e3a5f', label=company2, markersize=10)
    
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=11)
    ax.set_xlabel('Month (2025)', fontsize=13, fontweight='bold')
    ax.set_ylabel('Article Count', fontsize=13, fontweight='bold')
    ax.set_title('Media Coverage Comparison Over Time', fontsize=15, fontweight='bold', pad=20)
    ax.legend(fontsize=12)
    ax.set_ylim(bottom=0)
    ax.set_facecolor('white')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    plt.tight_layout()
    st.pyplot(fig)
    plt.close()
    
    # Sentiment polarity trend
    st.markdown("---")
    st.markdown("### 📊 Sentiment Polarity Trend")
    
    fig, ax = plt.subplots(figsize=(14, 7))
    
    pol1 = df1.groupby('month')['polarity_score'].mean()
    values1 = [pol1.get(m, 0) for m in months]
    
    if len(x) > 2:
        
        x_smooth = np.linspace(x.min(), x.max(), 100)
        
        try:
            spl1 = make_interp_spline(x, values1, k=min(3, len(x)-1))
            values1_smooth = spl1(x_smooth)
            ax.fill_between(x_smooth, values1_smooth, alpha=0.3, color='#93c5fd', where=(np.array(values1_smooth) >= 0))
            ax.fill_between(x_smooth, values1_smooth, alpha=0.3, color='#fca5a5', where=(np.array(values1_smooth) < 0))
            ax.plot(x_smooth, values1_smooth, linewidth=3, color='#057ce1', label=company1)
            ax.scatter(x, values1, s=100, color='#057ce1', zorder=5, edgecolors='white', linewidths=2)
        except:
            ax.plot(x, values1, marker='o', linewidth=3, color='#057ce1', label=company1, markersize=10)
        
        if not df2.empty:
            pol2 = df2.groupby('month')['polarity_score'].mean()
            values2 = [pol2.get(m, 0) for m in months]
            try:
                spl2 = make_interp_spline(x, values2, k=min(3, len(x)-1))
                values2_smooth = spl2(x_smooth)
                ax.plot(x_smooth, values2_smooth, linewidth=3, color='#1e3a5f', label=company2)
                ax.scatter(x, values2, s=100, color='#1e3a5f', zorder=5, marker='s', edgecolors='white', linewidths=2)
            except:
                ax.plot(x, values2, marker='s', linewidth=3, color='#1e3a5f', label=company2, markersize=10)
    else:
        ax.plot(x, values1, marker='o', linewidth=3, color='#057ce1', label=company1, markersize=10)
        if not df2.empty:
            pol2 = df2.groupby('month')['polarity_score'].mean()
            values2 = [pol2.get(m, 0) for m in months]
            ax.plot(x, values2, marker='s', linewidth=3, color='#1e3a5f', label=company2, markersize=10)
    
    ax.axhline(y=0, color='#6b7280', linestyle='--', alpha=0.5, linewidth=1.5)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=11)
    ax.set_xlabel('Month (2025)', fontsize=13, fontweight='bold')
    ax.set_ylabel('Average Polarity Score', fontsize=13, fontweight='bold')
    ax.set_title('Sentiment Polarity Trend', fontsize=15, fontweight='bold', pad=20)
    ax.legend(fontsize=12)
    ax.set_facecolor('white')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    plt.tight_layout()
    st.pyplot(fig)
    plt.close()

if __name__ == "__main__":
    main()
