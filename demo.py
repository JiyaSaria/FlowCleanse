#!/usr/bin/env python
"""
Simple demo to test the Data Cleaning Pipeline without full Kafka/Spark setup.
This is useful for development and testing individual components.
"""

import json
import re
from bs4 import BeautifulSoup
import sys
import os

# Add app directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

class SimplePipelineDemo:
    """Simplified version of the pipeline for testing and demo purposes"""
    
    def __init__(self):
        self.output_dir = "./demo_output"
        os.makedirs(self.output_dir, exist_ok=True)
    
    @staticmethod
    def clean_html(html_content):
        """Clean HTML content"""
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            text = soup.get_text()
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = ' '.join(chunk for chunk in chunks if chunk)
            
            return text
        except Exception as e:
            print(f"Error cleaning HTML: {e}")
            return html_content
    
    @staticmethod
    def extract_metadata(html_content):
        """Extract metadata from HTML"""
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            metadata = {
                'title': soup.title.string if soup.title else 'N/A',
                'paragraphs': [p.get_text() for p in soup.find_all('p')[:5]],  # First 5 paragraphs
                'headers': [h.get_text() for h in soup.find_all(['h1', 'h2', 'h3'])],
            }
            
            return metadata
        except Exception as e:
            print(f"Error extracting metadata: {e}")
            return {}
    
    @staticmethod
    def detect_pii(text):
        """Simple PII detection patterns"""
        pii_patterns = {
            'SSN': r'\d{3}-\d{2}-\d{4}',
            'Email': r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}',
            'Phone': r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b',
            'Credit Card': r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b',
        }
        
        detected = {}
        for pii_type, pattern in pii_patterns.items():
            matches = re.findall(pattern, text)
            if matches:
                detected[pii_type] = matches
        
        return detected
    
    @staticmethod
    def redact_pii(text):
        """Redact PII from text"""
        text = re.sub(r'\d{3}-\d{2}-\d{4}', '[SSN_REDACTED]', text)
        text = re.sub(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', '[EMAIL_REDACTED]', text)
        text = re.sub(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', '[PHONE_REDACTED]', text)
        text = re.sub(r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b', '[CC_REDACTED]', text)
        return text
    
    def process_record(self, record):
        """Process a single record through the pipeline"""
        try:
            # Parse input
            if isinstance(record, str):
                record = json.loads(record)
            
            url = record.get('url', 'unknown')
            html_content = record.get('html_content', '')
            
            # Process
            clean_text = self.clean_html(html_content)
            metadata = self.extract_metadata(html_content)
            pii_detected = self.detect_pii(clean_text)
            redacted_text = self.redact_pii(clean_text)
            
            # Output
            result = {
                'url': url,
                'original_length': len(html_content),
                'cleaned_length': len(clean_text),
                'metadata': metadata,
                'pii_detected': pii_detected,
                'redacted_text': redacted_text[:200] + '...' if len(redacted_text) > 200 else redacted_text
            }
            
            return result
        
        except Exception as e:
            return {'error': str(e), 'record': record}
    
    def run_demo(self):
        """Run demo with sample data"""
        # Generate 50 records with diverse medical data
        sample_data = []
        
        # Diverse diagnoses and conditions
        diagnoses = [
            "Type 2 Diabetes Mellitus",
            "Hypertension (High Blood Pressure)",
            "Chronic Obstructive Pulmonary Disease (COPD)",
            "Coronary Artery Disease",
            "Atrial Fibrillation",
            "Asthma",
            "Chronic Kidney Disease",
            "Depression and Anxiety Disorder",
            "Rheumatoid Arthritis",
            "Osteoarthritis",
            "Hyperlipidemia (High Cholesterol)",
            "Thyroid Disorder",
            "Pneumonia (Acute)",
            "Acute Myocardial Infarction",
            "Heart Failure"
        ]
        
        treatments = [
            "Metformin 500mg twice daily, blood pressure monitoring",
            "Lisinopril 10mg daily, sodium-restricted diet",
            "Albuterol inhaler as needed, pulmonary function tests",
            "Atorvastatin 40mg daily, cardiac rehabilitation",
            "Warfarin anticoagulation therapy, INR monitoring",
            "Fluticasone inhaler daily, allergy testing",
            "ACE inhibitors, nephrology consultation",
            "Sertraline 50mg daily, cognitive behavioral therapy",
            "Methotrexate therapy, physical therapy",
            "Ibuprofen PRN, joint protection techniques",
            "Statin therapy, dietary consultation",
            "Levothyroxine 75mcg daily, TSH monitoring",
            "Amoxicillin antibiotic course, chest X-ray",
            "Emergency catheterization, ICU monitoring",
            "Diuretics and ACE inhibitors, echocardiogram"
        ]
        
        departments = ["Cardiology", "Endocrinology", "Pulmonology", "Neurology", "Rheumatology", "Nephrology", "Gastroenterology", "Oncology"]
        providers = ["Dr. Smith", "Dr. Johnson", "Dr. Williams", "Dr. Brown", "Dr. Jones", "Dr. Garcia", "Dr. Miller", "Dr. Davis"]
        
        for i in range(50):
            patient_id = i + 1
            email = f"patient{i}@hospital.com"
            phone = f"({555 + (i % 100)}) {123 + (i % 876)}-{4567 + i}"
            ssn = f"{100 + (i % 899)}-{10 + (i % 89)}-{1000 + (i % 8999)}"
            cc_number = f"4532-1234-5678-{i % 10000:04d}"
            
            diagnosis = diagnoses[i % len(diagnoses)]
            treatment = treatments[i % len(treatments)]
            department = departments[i % len(departments)]
            provider = providers[i % len(providers)]
            
            age = 25 + (i % 60)
            blood_pressure = f"{120 + (i % 30)}/{70 + (i % 20)}"
            glucose = 95 + (i % 100)
            
            sample_data.append({
                'url': f'https://quickmed.com/patient/{patient_id}',
                'html_content': f'''
                <html>
                    <title>Patient Medical Record #{patient_id}</title>
                    <body>
                        <h1>Medical Report - {department}</h1>
                        <p>Patient ID: QM-{patient_id:05d}</p>
                        <p>Patient Name: Rahul Patient {patient_id}</p>
                        <p>Age: {age} years old</p>
                        <p>SSN: {ssn}</p>
                        <p>Email: {email}</p>
                        <p>Phone: {phone}</p>
                        <p>Primary Care Provider: {provider}</p>
                        <p>Credit Card (Insurance): {cc_number}</p>
                        <p>Insurance ID: INS-{100000 + i}</p>
                        <p>Blood Pressure: {blood_pressure} mmHg</p>
                        <p>Fasting Glucose: {glucose} mg/dL</p>
                        <p><strong>Diagnosis:</strong> {diagnosis}</p>
                        <p><strong>Treatment Plan:</strong> {treatment}</p>
                        <p>Last Visit: 2026-04-{(i % 28) + 1:02d}</p>
                        <p>Next Appointment: 2026-05-{((i + 1) % 28) + 1:02d}</p>
                        <p>Medication Allergies: None documented</p>
                        <p>Emergency Contact: (555) 999-{9000 + i}</p>
                    </body>
                </html>
                '''
            })
        
        print("=" * 60)
        print("Data Cleaning Pipeline - Demo Mode (50 Records)")
        print("=" * 60)
        print()
        
        results = []
        for i, record in enumerate(sample_data, 1):
            print(f"Processing record {i}...")
            result = self.process_record(record)
            results.append(result)
            
            print(f"  URL: {result.get('url')}")
            print(f"  Original size: {result.get('original_length')} bytes")
            print(f"  Cleaned size: {result.get('cleaned_length')} bytes")
            
            pii = result.get('pii_detected', {})
            if pii:
                print(f"  PII Detected: {list(pii.keys())}")
                for pii_type, matches in pii.items():
                    print(f"    - {pii_type}: {len(matches)} instance(s)")
            
            print(f"  Sample cleaned text: {result.get('redacted_text', 'N/A')[:100]}...")
            print()
        
        # Save results
        output_file = os.path.join(self.output_dir, 'demo_results.json')
        with open(output_file, 'w') as f:
            json.dump(results, f, indent=2)
        
        print("=" * 60)
        print(f"Results saved to: {output_file}")
        print("=" * 60)

if __name__ == "__main__":
    # Check if BeautifulSoup is available
    try:
        import bs4
    except ImportError:
        print("BeautifulSoup4 is required for this demo.")
        print("Install it with: pip install beautifulsoup4")
        sys.exit(1)
    
    demo = SimplePipelineDemo()
    demo.run_demo()
