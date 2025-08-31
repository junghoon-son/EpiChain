"""
Zombie Outbreak Populator for Canvas Medical API.
Populates patient records with zombie-related test observations (Virus RNA, Bite Infections, Antibodies, Cure Tests).
"""

import json
import os
import sys
import logging
import requests
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from dotenv import load_dotenv

try:
    from .auth import get_canvas_bearer_token
except ImportError:
    # Handle case when running as script directly
    import sys
    import os
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from epichain.auth import get_canvas_bearer_token


class ZombieOutbreakPopulator:
    """Populates patient records with zombie-related test observations."""
    
    def __init__(self):
        """Initialize the zombie outbreak populator."""
        load_dotenv()
        self.canvas_url = os.getenv('CANVAS_URL', 'https://fumage-xpc-dev.canvasmedical.com')
        
        # Zombie LOINC codes matching the protocol
        self.ZOMBIE_LOINC_CODES = {
            "99999-1": "Zombie Virus RNA [Presence] in Blood",
            "99999-2": "Zombie Antibodies [Titer] in Serum", 
            "99999-3": "Zombie Bite Infection Marker [Presence] in Wound",
            "99999-4": "Zombie Cure Effectiveness [Ratio] in Blood"
        }

    def create_zombie_virus_observation(self, patient_id: str, result: str = "detected", 
                                      test_date: Optional[datetime] = None,
                                      issued_date: Optional[datetime] = None) -> Dict[str, Any]:
        """
        Create a zombie virus RNA observation for a patient.
        
        Args:
            patient_id: Canvas patient ID
            result: Test result ("detected", "not_detected", "positive", "negative")
            test_date: When the test was performed (defaults to now)
            issued_date: When the result was issued (defaults to test_date + 6 hours)
            
        Returns:
            FHIR Observation resource
        """
        if test_date is None:
            test_date = datetime.now()
        if issued_date is None:
            issued_date = test_date + timedelta(hours=6)
        
        # Create observation following FHIR spec
        observation = {
            "resourceType": "Observation",
            "status": "final",
            "category": [
                {
                    "coding": [
                        {
                            "system": "http://terminology.hl7.org/CodeSystem/observation-category",
                            "code": "laboratory"
                        }
                    ]
                }
            ],
            "code": {
                "coding": [
                    {
                        "system": "http://loinc.org",
                        "code": "99999-1",
                        "display": "Zombie Virus RNA [Presence] in Blood"
                    }
                ]
            },
            "subject": {
                "reference": f"Patient/{patient_id}"
            },
            "effectiveDateTime": test_date.strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + '+00:00'
        }
        
        # Set result value
        result_lower = result.lower()
        if result_lower in ["detected", "positive", "present"]:
            observation["valueString"] = "Detected"
        else:
            observation["valueString"] = "Not Detected"
        
        return observation

    def create_zombie_bite_observation(self, patient_id: str, result: str = "infected",
                                     test_date: Optional[datetime] = None,
                                     issued_date: Optional[datetime] = None) -> Dict[str, Any]:
        """
        Create a zombie bite infection observation for a patient.
        
        Args:
            patient_id: Canvas patient ID
            result: Test result ("infected", "not_infected", "positive", "negative")
            test_date: When the test was performed (defaults to now)
            issued_date: When the result was issued (defaults to test_date + 2 hours)
            
        Returns:
            FHIR Observation resource
        """
        if test_date is None:
            test_date = datetime.now()
        if issued_date is None:
            issued_date = test_date + timedelta(hours=2)
        
        observation = {
            "resourceType": "Observation",
            "status": "final",
            "category": [
                {
                    "coding": [
                        {
                            "system": "http://terminology.hl7.org/CodeSystem/observation-category",
                            "code": "laboratory"
                        }
                    ]
                }
            ],
            "code": {
                "coding": [
                    {
                        "system": "http://loinc.org",
                        "code": "99999-3",
                        "display": "Zombie Bite Infection Marker [Presence] in Wound"
                    }
                ]
            },
            "subject": {
                "reference": f"Patient/{patient_id}"
            },
            "effectiveDateTime": test_date.strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + '+00:00'
        }
        
        # Set result value
        result_lower = result.lower()
        if result_lower in ["infected", "positive", "present"]:
            observation["valueString"] = "Infected"
        else:
            observation["valueString"] = "Not Infected"
        
        return observation

    def create_zombie_antibody_observation(self, patient_id: str, titer_level: int = 150,
                                         test_date: Optional[datetime] = None,
                                         issued_date: Optional[datetime] = None) -> Dict[str, Any]:
        """
        Create a zombie antibody titer observation for a patient.
        
        Args:
            patient_id: Canvas patient ID
            titer_level: Antibody titer level (higher = more antibodies)
            test_date: When the test was performed (defaults to now)
            issued_date: When the result was issued (defaults to test_date + 4 hours)
            
        Returns:
            FHIR Observation resource
        """
        if test_date is None:
            test_date = datetime.now()
        if issued_date is None:
            issued_date = test_date + timedelta(hours=4)
        
        observation = {
            "resourceType": "Observation",
            "status": "final",
            "category": [
                {
                    "coding": [
                        {
                            "system": "http://terminology.hl7.org/CodeSystem/observation-category",
                            "code": "laboratory"
                        }
                    ]
                }
            ],
            "code": {
                "coding": [
                    {
                        "system": "http://loinc.org",
                        "code": "99999-2",
                        "display": "Zombie Antibodies [Titer] in Serum"
                    }
                ]
            },
            "subject": {
                "reference": f"Patient/{patient_id}"
            },
            "effectiveDateTime": test_date.strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + '+00:00',
            "valueString": str(titer_level)
        }
        
        return observation

    def create_zombie_cure_observation(self, patient_id: str, effectiveness: str = "effective",
                                     test_date: Optional[datetime] = None,
                                     issued_date: Optional[datetime] = None) -> Dict[str, Any]:
        """
        Create a zombie cure effectiveness observation for a patient.
        
        Args:
            patient_id: Canvas patient ID
            effectiveness: Cure effectiveness ("effective", "ineffective", "partial")
            test_date: When the test was performed (defaults to now)
            issued_date: When the result was issued (defaults to test_date + 8 hours)
            
        Returns:
            FHIR Observation resource
        """
        if test_date is None:
            test_date = datetime.now()
        if issued_date is None:
            issued_date = test_date + timedelta(hours=8)
        
        observation = {
            "resourceType": "Observation",
            "status": "final",
            "category": [
                {
                    "coding": [
                        {
                            "system": "http://terminology.hl7.org/CodeSystem/observation-category",
                            "code": "laboratory"
                        }
                    ]
                }
            ],
            "code": {
                "coding": [
                    {
                        "system": "http://loinc.org",
                        "code": "99999-4",
                        "display": "Zombie Cure Effectiveness [Ratio] in Blood"
                    }
                ]
            },
            "subject": {
                "reference": f"Patient/{patient_id}"
            },
            "effectiveDateTime": test_date.strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + '+00:00'
        }
        
        # Set result value
        effectiveness_lower = effectiveness.lower()
        if effectiveness_lower in ["effective", "successful", "cured"]:
            observation["valueString"] = "Effective"
        elif effectiveness_lower in ["partial", "moderate"]:
            observation["valueString"] = "Partial"
        else:
            observation["valueString"] = "Ineffective"
        
        return observation

    def create_lab_report_payload(self, observation: Dict[str, Any], patient_id: str) -> Dict[str, Any]:
        """
        Create a Canvas lab report payload in Parameters format.
        
        Args:
            observation: FHIR Observation resource
            patient_id: Canvas patient ID
            
        Returns:
            Canvas Parameters payload for lab report creation
        """
        import base64
        
        # Canvas requires exactly 1 presentedForm item - create minimal PDF
        test_name = observation.get('code', {}).get('coding', [{}])[0].get('display', 'Zombie Test')
        pdf_content = base64.b64encode(f"🧟 Zombie Lab Report - {test_name}".encode()).decode()
        
        payload = {
            "resourceType": "Parameters",
            "parameter": [
                {
                    "name": "labReport",
                    "resource": {
                        "resourceType": "DiagnosticReport",
                        "status": "final",
                        "category": [
                            {
                                "coding": [
                                    {
                                        "system": "http://terminology.hl7.org/CodeSystem/v2-0074",
                                        "code": "LAB",
                                        "display": "Laboratory"
                                    }
                                ]
                            }
                        ],
                        "subject": {
                            "reference": f"Patient/{patient_id}",
                            "type": "Patient"
                        },
                        "presentedForm": [
                            {
                                "data": pdf_content,
                                "contentType": "application/pdf"
                            }
                        ],
                        "effectiveDateTime": observation.get('effectiveDateTime'),
                        "code": {
                            "coding": []
                        }
                    }
                },
                {
                    "name": "labTestCollection",
                    "part": [
                        {
                            "name": "labTest",
                            "resource": {
                                "resourceType": "Observation",
                                "code": observation.get('code', {}),
                                "effectiveDateTime": observation.get('effectiveDateTime'),
                                "status": "final"
                            }
                        },
                        {
                            "name": "labValue",
                            "resource": {
                                "resourceType": "Observation",
                                "status": "final",
                                "code": observation.get('code', {}),
                                "effectiveDateTime": observation.get('effectiveDateTime'),
                                "valueString": observation.get('valueString')
                            }
                        }
                    ]
                }
            ]
        }
        
        return payload

    def post_observation_to_canvas(self, observation: Dict[str, Any], bearer_token: str = None) -> Dict[str, Any]:
        """
        Post a zombie observation to Canvas Medical API.
        
        Args:
            observation: FHIR Observation resource
            bearer_token: Authorization bearer token (optional, will auto-fetch if not provided)
            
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
                    'patient_id': observation.get('subject', {}).get('reference', '').split('/')[-1],
                    'test_type': observation.get('code', {}).get('coding', [{}])[0].get('display', 'Unknown'),
                    'url': f'{self.canvas_url}/DiagnosticReport/$create-lab-report',
                    'success': False,
                    'error': f'Failed to get bearer token: {e}',
                    'timestamp': datetime.now().isoformat()
                }
        
        url = f'{self.canvas_url}/DiagnosticReport/$create-lab-report'
        headers = {
            'Authorization': f'Bearer {bearer_token}',
            'content-type': 'application/json'
        }
        
        patient_id = observation.get('subject', {}).get('reference', '').split('/')[-1]
        test_type = observation.get('code', {}).get('coding', [{}])[0].get('display', 'Unknown')
        
        # Create Canvas lab report payload
        lab_report_payload = self.create_lab_report_payload(observation, patient_id)
        
        try:
            logging.info(f"🧟 Posting {test_type} lab report for patient {patient_id} to {url}")
            
            # Log the full request payload for debugging
            logging.debug(f"Request payload: {json.dumps(lab_report_payload, indent=2)}")
            
            response = requests.post(url, headers=headers, json=lab_report_payload, timeout=30)
            
            # Log response details
            logging.debug(f"Response for {test_type}: Status {response.status_code}, Headers: {dict(response.headers)}")
            logging.debug(f"Response text: {response.text}")
            
            result = {
                'patient_id': patient_id,
                'test_type': test_type,
                'url': url,
                'status_code': response.status_code,
                'success': response.ok,
                'timestamp': datetime.now().isoformat()
            }
            
            if response.ok:
                # Extract observation ID from location header
                location_header = response.headers.get('location', '')
                if location_header:
                    observation_id = location_header.split('/Observation/')[-1] if '/Observation/' in location_header else 'unknown'
                else:
                    observation_id = 'unknown'
                
                try:
                    result['response_data'] = response.json() if response.text else {'id': observation_id}
                    # Ensure the ID is in the response data
                    if isinstance(result['response_data'], dict):
                        result['response_data']['id'] = observation_id
                    logging.info(f"🧟 ✅ SUCCESS: {test_type} for patient {patient_id} created with ID: {observation_id}")
                except json.JSONDecodeError:
                    result['response_data'] = {'id': observation_id}
                    logging.info(f"🧟 ✅ SUCCESS: {test_type} for patient {patient_id} created with ID: {observation_id}")
            else:
                result['error'] = response.text
                logging.error(f"🧟 ❌ FAILED: {test_type} for patient {patient_id} - Status {response.status_code}: {response.text}")
                
            return result
        
        except requests.exceptions.RequestException as e:
            error_msg = f"Request failed: {str(e)}"
            logging.error(error_msg)
            return {
                'success': False,
                'error': error_msg,
                'timestamp': datetime.now().isoformat()
            }

    def get_zombie_test_results(self, patient_id: str, bearer_token: str = None) -> Dict[str, Any]:
        """
        Retrieve zombie test results for a patient (observations and diagnostic reports).
        
        Args:
            patient_id: Canvas patient ID
            bearer_token: Optional bearer token (will fetch if not provided)
            
        Returns:
            Dictionary with zombie test results
        """
        logging.info(f"🧟 Retrieving zombie test results for patient {patient_id}")
        
        if bearer_token is None:
            try:
                bearer_token = get_canvas_bearer_token()
            except Exception as e:
                logging.error(f"Failed to get bearer token: {e}")
                return {
                    'success': False,
                    'error': f'Failed to get bearer token: {e}',
                    'timestamp': datetime.now().isoformat()
                }
        
        # Get diagnostic reports (our zombie tests are created as lab reports)
        url = f'{self.canvas_url}/DiagnosticReport'
        headers = {
            'Authorization': f'Bearer {bearer_token}',
            'content-type': 'application/json'
        }
        
        params = {
            'subject': f'Patient/{patient_id}',
            '_count': 100
        }
        
        try:
            response = requests.get(url, headers=headers, params=params, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                reports = data.get('entry', [])
                
                zombie_reports = []
                
                # Filter for zombie-related reports
                for entry in reports:
                    resource = entry.get('resource', {})
                    # Check if this is a zombie test based on the lab values
                    zombie_reports.append(resource)
                
                result = {
                    'success': True,
                    'patient_id': patient_id,
                    'zombie_diagnostic_reports': zombie_reports,
                    'total_zombie_reports': len(zombie_reports),
                    'timestamp': datetime.now().isoformat()
                }
                
                logging.info(f"🧟 Found {len(zombie_reports)} zombie reports for patient {patient_id}")
                return result
            else:
                error_msg = f"Failed to retrieve diagnostic reports: HTTP {response.status_code}"
                logging.error(f"{error_msg}: {response.text}")
                return {
                    'success': False,
                    'error': error_msg,
                    'response_text': response.text,
                    'timestamp': datetime.now().isoformat()
                }
                
        except Exception as e:
            error_msg = f"Exception retrieving zombie test results: {str(e)}"
            logging.error(error_msg)
            return {
                'success': False,
                'error': error_msg,
                'timestamp': datetime.now().isoformat()
            }

    def populate_patient_zombie_tests(self, patient_id: str, outbreak_scenario: str = "initial_infection",
                                    bearer_token: str = None) -> List[Dict[str, Any]]:
        """
        Populate a patient with zombie test observations based on an outbreak scenario.
        
        Args:
            patient_id: Canvas patient ID
            outbreak_scenario: Scenario to populate ("initial_infection", "bite_spread", "cure_testing", "immunity_check")
            bearer_token: Authorization bearer token (optional)
            
        Returns:
            List of API responses
        """
        responses = []
        
        if outbreak_scenario == "initial_infection":
            # Initial zombie virus detection with high antibody response
            virus_date = datetime.now() - timedelta(days=2)
            antibody_date = virus_date + timedelta(hours=12)
            
            # Create zombie virus RNA test (detected)
            virus_obs = self.create_zombie_virus_observation(
                patient_id, "detected", virus_date, virus_date + timedelta(hours=6)
            )
            virus_response = self.post_observation_to_canvas(virus_obs, bearer_token)
            responses.append(virus_response)
            
            # Create zombie antibody test (high titer)
            antibody_obs = self.create_zombie_antibody_observation(
                patient_id, 200, antibody_date, antibody_date + timedelta(hours=4)
            )
            antibody_response = self.post_observation_to_canvas(antibody_obs, bearer_token)
            responses.append(antibody_response)
            
        elif outbreak_scenario == "bite_spread":
            # Bite infection followed by virus detection
            bite_date = datetime.now() - timedelta(days=1)
            virus_date = bite_date + timedelta(hours=8)
            
            # Create zombie bite infection test (infected)
            bite_obs = self.create_zombie_bite_observation(
                patient_id, "infected", bite_date, bite_date + timedelta(hours=2)
            )
            bite_response = self.post_observation_to_canvas(bite_obs, bearer_token)
            responses.append(bite_response)
            
            # Create zombie virus RNA test (detected) - spread from bite
            virus_obs = self.create_zombie_virus_observation(
                patient_id, "detected", virus_date, virus_date + timedelta(hours=6)
            )
            virus_response = self.post_observation_to_canvas(virus_obs, bearer_token)
            responses.append(virus_response)
            
        elif outbreak_scenario == "cure_testing":
            # Testing cure effectiveness with before/after virus levels
            pre_cure_date = datetime.now() - timedelta(days=3)
            cure_date = pre_cure_date + timedelta(days=1)
            post_cure_date = cure_date + timedelta(days=1)
            
            # Pre-cure: virus detected
            pre_virus_obs = self.create_zombie_virus_observation(
                patient_id, "detected", pre_cure_date, pre_cure_date + timedelta(hours=6)
            )
            pre_virus_response = self.post_observation_to_canvas(pre_virus_obs, bearer_token)
            responses.append(pre_virus_response)
            
            # Cure effectiveness test
            cure_obs = self.create_zombie_cure_observation(
                patient_id, "effective", cure_date, cure_date + timedelta(hours=8)
            )
            cure_response = self.post_observation_to_canvas(cure_obs, bearer_token)
            responses.append(cure_response)
            
            # Post-cure: virus not detected
            post_virus_obs = self.create_zombie_virus_observation(
                patient_id, "not_detected", post_cure_date, post_cure_date + timedelta(hours=6)
            )
            post_virus_response = self.post_observation_to_canvas(post_virus_obs, bearer_token)
            responses.append(post_virus_response)
            
        elif outbreak_scenario == "immunity_check":
            # High antibody levels with no active infection
            antibody_date = datetime.now() - timedelta(hours=12)
            virus_date = antibody_date + timedelta(hours=6)
            
            # Create zombie antibody test (very high titer - immunity)
            antibody_obs = self.create_zombie_antibody_observation(
                patient_id, 500, antibody_date, antibody_date + timedelta(hours=4)
            )
            antibody_response = self.post_observation_to_canvas(antibody_obs, bearer_token)
            responses.append(antibody_response)
            
            # Create zombie virus RNA test (not detected - immune)
            virus_obs = self.create_zombie_virus_observation(
                patient_id, "not_detected", virus_date, virus_date + timedelta(hours=6)
            )
            virus_response = self.post_observation_to_canvas(virus_obs, bearer_token)
            responses.append(virus_response)
        
        return responses


def main():
    """CLI entry point for zombie outbreak population."""
    import argparse
    
    parser = argparse.ArgumentParser(description='🧟 Populate Canvas Medical patients with zombie outbreak test observations')
    parser.add_argument('patient_id', help='Canvas patient ID to populate')
    parser.add_argument('--scenario', choices=['initial_infection', 'bite_spread', 'cure_testing', 'immunity_check'],
                       default='initial_infection', help='Outbreak scenario to populate (default: initial_infection)')
    parser.add_argument('--retrieve', action='store_true', help='Retrieve zombie test results instead of creating them')
    parser.add_argument('--bearer-token', help='Bearer token for Canvas API (optional, will auto-fetch from env vars if not provided)')
    parser.add_argument('--log-file', help='Log API responses to file (default: zombie_tests.log)')
    parser.add_argument('--verbose', '-v', action='store_true', help='Verbose logging to console')
    
    args = parser.parse_args()
    
    # Setup logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    log_format = '%(asctime)s - %(levelname)s - %(message)s'
    
    log_file = args.log_file or 'zombie_tests.log'
    logging.basicConfig(
        level=log_level,
        format=log_format,
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler() if args.verbose else logging.NullHandler()
        ]
    )
    logging.info(f"🧟 Starting zombie outbreak population for patient {args.patient_id} - logging to {log_file}")
    
    try:
        populator = ZombieOutbreakPopulator()
        
        if args.retrieve:
            print(f"🧟 🔍 Retrieving zombie test results for patient {args.patient_id}...")
            results = populator.get_zombie_test_results(
                patient_id=args.patient_id,
                bearer_token=args.bearer_token
            )
            
            if results.get('success'):
                print(f"🧟 📊 Zombie Test Results Summary:")
                print(f"   📋 Total Reports: {results.get('total_zombie_reports', 0)}")
                
                if args.verbose and results.get('zombie_diagnostic_reports'):
                    print(f"\n🧟 📋 Zombie Diagnostic Reports:")
                    for i, report in enumerate(results.get('zombie_diagnostic_reports', []), 1):
                        status = report.get('status', 'Unknown')
                        effective_date = report.get('effectiveDateTime', 'Unknown Date')
                        print(f"   {i}. Report Status: {status} ({effective_date})")
            else:
                print(f"🧟 ❌ Failed to retrieve results: {results.get('error', 'Unknown error')}")
        else:
            responses = populator.populate_patient_zombie_tests(
                args.patient_id, 
                args.scenario, 
                args.bearer_token
            )
            
            # Console output
            successful = 0
            for response in responses:
                if response['success']:
                    obs_id = response.get('response_data', {}).get('id', 'unknown') if isinstance(response.get('response_data'), dict) else 'unknown'
                    print(f"🧟 ✅ {response['test_type']} for patient {response['patient_id']} (ID: {obs_id})")
                    successful += 1
                else:
                    print(f"🧟 ❌ {response['test_type']} for patient {response['patient_id']} - FAILED")
            
            print(f"\n🧟 📊 Results: {successful}/{len(responses)} zombie observations created successfully")
        
        print(f"📝 Detailed logs saved to: {log_file}")
        
    except Exception as e:
        print(f"🧟 Error: {e}", file=sys.stderr)
        exit(1)


if __name__ == "__main__":
    main()
