"""
Canvas Medical patient generator using Faker library.
"""

import json
import os
import sys
import logging
import csv
from datetime import datetime
from typing import List, Dict, Any, Tuple
from faker import Faker
import random
from dotenv import load_dotenv

try:
    from .auth import get_canvas_bearer_token
except ImportError:
    # Handle case when running as script directly
    import sys
    import os
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from epichain.auth import get_canvas_bearer_token


class CanvasPatientGenerator:
    """Generates fake patient data for Canvas Medical API testing."""
    
    # All 50 US states abbreviations
    US_STATES = [
        'AL', 'AK', 'AZ', 'AR', 'CA', 'CO', 'CT', 'DE', 'FL', 'GA',
        'HI', 'ID', 'IL', 'IN', 'IA', 'KS', 'KY', 'LA', 'ME', 'MD',
        'MA', 'MI', 'MN', 'MS', 'MO', 'MT', 'NE', 'NV', 'NH', 'NJ',
        'NM', 'NY', 'NC', 'ND', 'OH', 'OK', 'OR', 'PA', 'RI', 'SC',
        'SD', 'TN', 'TX', 'UT', 'VT', 'VA', 'WA', 'WV', 'WI', 'WY'
    ]
    
    def __init__(self, locale: str = 'en_US', ensure_state_coverage: bool = False):
        """
        Initialize the patient generator.
        
        Args:
            locale: Faker locale for generating region-specific data
            ensure_state_coverage: If True, ensures all US states get at least one patient
        """
        load_dotenv()
        self.fake = Faker(locale)
        Faker.seed(random.randint(0, 10000))  # Random seed for varied data
        self.canvas_url = os.getenv('CANVAS_URL', 'https://xpc-dev.canvasmedical.com')
        self.ensure_state_coverage = ensure_state_coverage
        self.state_queue = self.US_STATES.copy() if ensure_state_coverage else []
        random.shuffle(self.state_queue)  # Randomize the order
        
    def generate_patient(self) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        """
        Generate a single fake patient record in Canvas Medical FHIR format.
        
        Returns:
            Tuple of (FHIR Patient resource, Original faker data)
        """
        # Generate basic demographics
        first_name = self.fake.first_name()
        last_name = self.fake.last_name()
        birth_date = self.fake.date_of_birth(minimum_age=0, maximum_age=100)
        
        # Map gender to FHIR values and birth sex codes
        gender_mapping = {
            'male': {'gender': 'male', 'birth_sex': 'M'},
            'female': {'gender': 'female', 'birth_sex': 'F'},
            'other': {'gender': 'other', 'birth_sex': 'UNK'}
        }
        gender_data = random.choice(list(gender_mapping.values()))
        
        # Generate contact information
        phone = self.fake.phone_number()
        email = self.fake.email()
        
        # Generate address data
        street_address = self.fake.street_address()
        city = self.fake.city()
        
        # Use state coverage queue if enabled, otherwise random
        if self.ensure_state_coverage and self.state_queue:
            state = self.state_queue.pop(0)
        else:
            state = self.fake.state_abbr()
            
        postal_code = self.fake.postcode()
        
        # Generate address in FHIR format
        address = {
            'use': 'home',
            'type': 'physical',
            'line': [street_address],
            'city': city,
            'state': state,
            'postalCode': postal_code,
            'country': 'US'
        }
        
        # Create FHIR Patient resource
        patient = {
            'resourceType': 'Patient',
            'extension': [
                {
                    'url': 'http://hl7.org/fhir/us/core/StructureDefinition/us-core-birthsex',
                    'valueCode': gender_data['birth_sex']
                }
            ],
            'active': True,
            'name': [
                {
                    'use': 'official',
                    'family': last_name,
                    'given': [first_name, 'Epichain']
                }
            ],
            'gender': gender_data['gender'],
            'birthDate': birth_date.isoformat(),
            'telecom': [
                {
                    'system': 'phone',
                    'value': phone,
                    'use': 'home'
                },
                {
                    'system': 'email',
                    'value': email,
                    'use': 'home'
                }
            ],
            'address': [address]
        }
        
        # Store original faker data for CSV
        original_data = {
            'first_name': f"{first_name}",
            'last_name': f"{last_name} (EpiChain)",
            'birth_date': birth_date.isoformat(),
            'gender': gender_data['gender'],
            'phone': phone,
            'email': email,
            'street_address': street_address,
            'city': city,
            'state': state,
            'postal_code': postal_code,
            'country': 'US'
        }
        
        return patient, original_data
    
    def generate_patients(self, count: int = 5) -> List[Tuple[Dict[str, Any], Dict[str, Any]]]:
        """
        Generate multiple fake patient records.
        
        Args:
            count: Number of patients to generate
            
        Returns:
            List of (patient, original_data) tuples
        """
        return [self.generate_patient() for _ in range(count)]
    
    def generate_patient_with_identifiers(self) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        """
        Generate a patient with additional identifiers (MRN, SSN, etc.).
        
        Returns:
            Tuple of (FHIR Patient resource with identifiers, Original faker data)
        """
        patient, original_data = self.generate_patient()
        
        # Add identifiers
        identifiers = [
            {
                'use': 'usual',
                'type': {
                    'coding': [
                        {
                            'system': 'http://terminology.hl7.org/CodeSystem/v2-0203',
                            'code': 'MR',
                            'display': 'Medical Record Number'
                        }
                    ]
                },
                'system': 'http://hospital.example.org',
                'value': self.fake.bothify(text='MRN-#######')
            },
            {
                'use': 'secondary',
                'type': {
                    'coding': [
                        {
                            'system': 'http://terminology.hl7.org/CodeSystem/v2-0203',
                            'code': 'SS',
                            'display': 'Social Security Number'
                        }
                    ]
                },
                'system': 'http://hl7.org/fhir/sid/us-ssn',
                'value': self.fake.ssn()
            }
        ]
        
        patient['identifier'] = identifiers
        
        return patient, original_data
    
    def post_patient_to_canvas(self, patient: Dict[str, Any], bearer_token: str = None, original_data: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Post a patient to Canvas Medical API.
        
        Args:
            patient: FHIR Patient resource
            bearer_token: Authorization bearer token (optional, will auto-fetch if not provided)
            original_data: Original faker-generated data to preserve for CSV
            
        Returns:
            API response with success/error details
        """
        import requests
        
        # Get bearer token automatically if not provided
        if not bearer_token:
            try:
                bearer_token = get_canvas_bearer_token()
                logging.info("Automatically retrieved bearer token")
            except Exception as e:
                logging.error(f"Failed to get bearer token: {e}")
                return {
                    'patient_name': f"{patient['name'][0]['given'][0]} {patient['name'][0]['given'][1]} {patient['name'][0]['family']}",
                    'url': f'{self.canvas_url}/Patient',
                    'success': False,
                    'error': f'Failed to get bearer token: {e}',
                    'timestamp': datetime.now().isoformat()
                }
        
        url = f'{self.canvas_url}/Patient'
        headers = {
            'Authorization': f'Bearer {bearer_token}',
            'Content-Type': 'application/json'
        }
        
        patient_name = f"{patient['name'][0]['given'][0]} {patient['name'][0]['given'][1]} {patient['name'][0]['family']}"
        
        try:
            logging.info(f"Posting patient: {patient_name} to {url}")
            response = requests.post(url, headers=headers, json=patient, timeout=30)
            
            # Log response details to file only
            logging.debug(f"Response for {patient_name}: Status {response.status_code}, Headers: {dict(response.headers)}")
            logging.debug(f"Response text: {response.text}")
            
            result = {
                'patient_name': patient_name,
                'url': url,
                'status_code': response.status_code,
                'success': response.ok,
                'timestamp': datetime.now().isoformat(),
                'original_data': original_data or {}
            }
            
            if response.ok:
                # Extract patient ID from location header
                location_header = response.headers.get('location', '')
                if location_header:
                    # Extract ID from URL like: https://fumage-xpc-dev.canvasmedical.com/Patient/e3ea336cb51a4e378a9bf27d1c7d8203
                    patient_id = location_header.split('/Patient/')[-1] if '/Patient/' in location_header else 'unknown'
                else:
                    patient_id = 'unknown'
                
                try:
                    result['response_data'] = response.json() if response.text else {'id': patient_id}
                    # Ensure the ID is in the response data
                    if isinstance(result['response_data'], dict):
                        result['response_data']['id'] = patient_id
                    logging.info(f"✅ SUCCESS: {patient_name} created with ID: {patient_id}")
                    logging.debug(f"Location header: {location_header}")
                except json.JSONDecodeError:
                    result['response_data'] = {'id': patient_id}
                    logging.info(f"✅ SUCCESS: {patient_name} created with ID: {patient_id}")
                    logging.debug(f"Response text: {response.text}")
            else:
                result['error'] = response.text
                logging.error(f"❌ FAILED: {patient_name} - Status {response.status_code}: {response.text}")
                
            return result
            
        except requests.exceptions.RequestException as e:
            error_result = {
                'patient_name': patient_name,
                'url': url,
                'success': False,
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
            logging.error(f"❌ REQUEST FAILED: {patient_name} - {str(e)}")
            return error_result
    
    def save_patient_tracking_csv(self, responses: List[Dict[str, Any]], csv_file: str = 'patient_tracking.csv'):
        """
        Save patient tracking information to CSV file (append mode).
        
        Args:
            responses: List of API response dictionaries
            csv_file: Output CSV file path
        """
        fieldnames = [
            'patient_id', 'first_name', 'middle_name', 'last_name', 'full_name',
            'gender', 'birth_date', 'city', 'state', 'postal_code', 'country',
            'phone', 'email', 'success', 'created_timestamp', 'canvas_url'
        ]
        
        # Check if file exists to determine if we need to write headers
        file_exists = os.path.exists(csv_file) and os.path.getsize(csv_file) > 0
        
        with open(csv_file, 'a', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            
            # Write header only if file is new/empty
            if not file_exists:
                writer.writeheader()
            
            for response in responses:
                if response['success'] and 'response_data' in response:
                    # Extract patient ID from Canvas response
                    canvas_data = response.get('response_data', {})
                    
                    # Handle case where response_data might be a string instead of dict
                    if isinstance(canvas_data, str):
                        try:
                            canvas_data = json.loads(canvas_data)
                        except json.JSONDecodeError:
                            canvas_data = {}
                    elif not isinstance(canvas_data, dict):
                        canvas_data = {}
                    
                    patient_id = canvas_data.get('id', 'unknown')
                    
                    # Use original faker data if available
                    original = response.get('original_data', {})
                    
                    # Extract name from patient_name or original data
                    name_parts = response['patient_name'].split(' ')
                    if len(name_parts) >= 3:
                        first_name = name_parts[0]
                        middle_name = name_parts[1]  # Should be "Epichain"
                        last_name = ' '.join(name_parts[2:])
                    else:
                        first_name = original.get('first_name', name_parts[0] if len(name_parts) > 0 else '')
                        middle_name = 'Epichain'
                        last_name = original.get('last_name', name_parts[1] if len(name_parts) > 1 else '')
                    
                    # Use original faker data for all demographics
                    gender = original.get('gender', '')
                    birth_date = original.get('birth_date', '')
                    city = original.get('city', '')
                    state = original.get('state', '')
                    postal_code = original.get('postal_code', '')
                    country = original.get('country', 'US')
                    phone = original.get('phone', '')
                    email = original.get('email', '')
                    
                    row = {
                        'patient_id': patient_id,
                        'first_name': first_name,
                        'middle_name': middle_name,
                        'last_name': last_name,
                        'full_name': response['patient_name'],
                        'gender': gender,
                        'birth_date': birth_date,
                        'city': city,
                        'state': state,
                        'postal_code': postal_code,
                        'country': country,
                        'phone': phone,
                        'email': email,
                        'success': True,
                        'created_timestamp': response.get('timestamp', ''),
                        'canvas_url': response.get('url', '')
                    }
                    
                    writer.writerow(row)
                else:
                    # Log failed patients too
                    name_parts = response['patient_name'].split(' ')
                    row = {
                        'patient_id': 'FAILED',
                        'first_name': name_parts[0] if len(name_parts) > 0 else '',
                        'middle_name': 'Epichain',
                        'last_name': ' '.join(name_parts[2:]) if len(name_parts) > 2 else '',
                        'full_name': response['patient_name'],
                        'gender': '',
                        'birth_date': '',
                        'city': '',
                        'state': '',
                        'postal_code': '',
                        'country': '',
                        'phone': '',
                        'email': '',
                        'success': False,
                        'created_timestamp': response.get('timestamp', ''),
                        'canvas_url': response.get('url', '')
                    }
                    writer.writerow(row)
        
        logging.info(f"Patient tracking data saved to {csv_file}")


def generate_canvas_patients(count: int = 5, include_identifiers: bool = False, locale: str = 'en_US', ensure_state_coverage: bool = False) -> List[Tuple[Dict[str, Any], Dict[str, Any]]]:
    """
    Convenience function to generate Canvas Medical patients in FHIR format.
    
    Args:
        count: Number of patients to generate
        include_identifiers: Whether to include additional identifiers (MRN, SSN)
        locale: Faker locale for region-specific data
        ensure_state_coverage: If True, ensures all US states get at least one patient
        
    Returns:
        List of (FHIR Patient resource, original faker data) tuples
    """
    generator = CanvasPatientGenerator(locale, ensure_state_coverage)
    
    if include_identifiers:
        return [generator.generate_patient_with_identifiers() for _ in range(count)]
    else:
        return generator.generate_patients(count)


def main():
    """CLI entry point for generating Canvas Medical patients."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Generate fake Canvas Medical patients in FHIR format')
    parser.add_argument('-n', '--count', type=int, default=5, help='Number of patients to generate (default: 5)')
    parser.add_argument('--with-identifiers', action='store_true', help='Include additional identifiers (MRN, SSN)')
    parser.add_argument('--locale', default='en_US', help='Faker locale (default: en_US)')
    parser.add_argument('--output', '-o', help='Output file (default: stdout)')
    parser.add_argument('--pretty', action='store_true', help='Pretty print JSON output')
    parser.add_argument('--post-to-canvas', action='store_true', help='Post patients to Canvas API')
    parser.add_argument('--bearer-token', help='Bearer token for Canvas API (optional, will auto-fetch from env vars if not provided)')
    parser.add_argument('--canvas-url', help='Canvas API URL (or set CANVAS_URL env var)')
    parser.add_argument('--log-file', help='Log API responses to file (default: canvas_responses.log)')
    parser.add_argument('--csv-tracking', help='Save patient tracking data to CSV file (default: patient_tracking.csv)')
    parser.add_argument('--verbose', '-v', action='store_true', help='Verbose logging to console')
    parser.add_argument('--ensure-state-coverage', action='store_true', help='Ensure at least one patient per US state (requires count >= 50)')
    
    args = parser.parse_args()
    
    # Setup logging
    log_level = logging.INFO if args.verbose else logging.WARNING
    log_format = '%(asctime)s - %(levelname)s - %(message)s'
    
    if args.post_to_canvas:
        log_file = args.log_file or 'canvas_responses.log'
        logging.basicConfig(
            level=log_level,
            format=log_format,
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler() if args.verbose else logging.NullHandler()
            ]
        )
        logging.info(f"Starting Canvas API patient posting - logging to {log_file}")
    
    # Validate state coverage requirements
    if args.ensure_state_coverage and args.count < 50:
        print(f"Warning: State coverage requested but count ({args.count}) is less than 50 states. Setting count to 50.")
        args.count = 50
    
    try:
        patients = generate_canvas_patients(
            count=args.count,
            include_identifiers=args.with_identifiers,
            locale=args.locale,
            ensure_state_coverage=args.ensure_state_coverage
        )
        
        # Post to Canvas API if requested
        if args.post_to_canvas:
            generator = CanvasPatientGenerator(args.locale, args.ensure_state_coverage)
            
            # Override Canvas URL if provided via CLI
            if args.canvas_url:
                generator.canvas_url = args.canvas_url
            
            responses = []
            
            for i, (patient, original_data) in enumerate(patients, 1):
                response = generator.post_patient_to_canvas(patient, args.bearer_token, original_data)
                responses.append(response)
                
                # Console output
                if response['success']:
                    # Extract patient ID from response
                    response_data = response.get('response_data', {})
                    if isinstance(response_data, dict):
                        patient_id = response_data.get('id', 'unknown')
                    elif isinstance(response_data, str):
                        try:
                            parsed_data = json.loads(response_data)
                            patient_id = parsed_data.get('id', 'unknown')
                        except json.JSONDecodeError:
                            patient_id = 'unknown'
                    else:
                        patient_id = 'unknown'
                    
                    print(f"✅ {i}/{len(patients)}: {response['patient_name']} (ID: {patient_id})")
                else:
                    print(f"❌ {i}/{len(patients)}: {response['patient_name']} - FAILED")
            
            successful = len([r for r in responses if r['success']])
            print(f"\n📊 Results: {successful}/{len(patients)} patients posted successfully")
            
            if args.log_file or not args.log_file:
                log_file = args.log_file or 'canvas_responses.log'
                print(f"📝 Detailed logs saved to: {log_file}")
            
            # Save CSV tracking data
            csv_file = args.csv_tracking or 'patient_tracking.csv'
            generator.save_patient_tracking_csv(responses, csv_file)
            print(f"📊 Patient tracking CSV saved to: {csv_file}")
            
            if args.output:
                with open(args.output, 'w', encoding='utf-8') as f:
                    json.dump(responses, f, indent=2 if args.pretty else None, default=str)
                print(f"📋 Full API responses saved to: {args.output}")
        else:
            # Extract just the FHIR patient data for JSON output
            patient_data = [patient for patient, _ in patients]
            
            # Format output
            indent = 2 if args.pretty else None
            output = json.dumps(patient_data, indent=indent, default=str)
            
            # Write to file or stdout
            if args.output:
                with open(args.output, 'w', encoding='utf-8') as f:
                    f.write(output)
                print(f"Generated {len(patients)} patients and saved to {args.output}")
            else:
                print(output)
            
    except (ImportError, ValueError, IOError) as e:
        print(f"Error: {e}", file=sys.stderr)
        exit(1)


if __name__ == "__main__":
    main()
