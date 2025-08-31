"""
COVID Test Populator for Canvas Medical API.
Populates patient records with COVID test observations (PCR and Rapid Antigen).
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


class CovidTestPopulator:
    """Populates patient records with COVID test observations."""
    
    def __init__(self):
        """Initialize the COVID test populator."""
        load_dotenv()
        self.canvas_url = os.getenv('CANVAS_URL', 'https://fumage-xpc-dev.canvasmedical.com')
        
        # Templates no longer needed - using simple format
    

    
    def create_pcr_observation(self, patient_id: str, result: str = "positive", 
                              test_date: Optional[datetime] = None,
                              issued_date: Optional[datetime] = None) -> Dict[str, Any]:
        """
        Create a PCR test observation for a patient.
        
        Args:
            patient_id: Canvas patient ID
            result: Test result ("positive" or "negative")
            test_date: When the test was performed (defaults to now)
            issued_date: When the result was issued (defaults to test_date + 4 hours)
            
        Returns:
            FHIR Observation resource
        """
        if test_date is None:
            test_date = datetime.now()
        if issued_date is None:
            issued_date = test_date + timedelta(hours=4)
        
        # Create observation following FHIR spec (category is required)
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
                        "code": "94531-1",
                        "display": "SARS-CoV-2 (COVID-19) RNA panel"
                    }
                ]
            },
            "subject": {
                "reference": f"Patient/{patient_id}"
            },
            "effectiveDateTime": test_date.strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + '+00:00'
        }
        
        # Set result value
        if result.lower() == "positive":
            observation["valueString"] = "Detected"
        else:
            observation["valueString"] = "Not Detected"
        
        return observation
    
    def create_rapid_antigen_observation(self, patient_id: str, result: str = "positive",
                                       test_date: Optional[datetime] = None,
                                       issued_date: Optional[datetime] = None) -> Dict[str, Any]:
        """
        Create a Rapid Antigen test observation for a patient.
        
        Args:
            patient_id: Canvas patient ID
            result: Test result ("positive" or "negative")
            test_date: When the test was performed (defaults to now)
            issued_date: When the result was issued (defaults to test_date + 15 minutes)
            
        Returns:
            FHIR Observation resource
        """
        if test_date is None:
            test_date = datetime.now()
        if issued_date is None:
            issued_date = test_date + timedelta(minutes=15)
        
        # Create observation following FHIR spec (category is required)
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
                        "code": "94558-4",
                        "display": "SARS-CoV-2 (COVID-19) Ag [Presence] in Respiratory specimen by Rapid immunoassay"
                    }
                ]
            },
            "subject": {
                "reference": f"Patient/{patient_id}"
            },
            "effectiveDateTime": test_date.strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + '+00:00'
        }
        
        # Set result value
        if result.lower() == "positive":
            observation["valueString"] = "Detected"
        else:
            observation["valueString"] = "Not Detected"
        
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
        test_name = observation.get('code', {}).get('coding', [{}])[0].get('display', 'COVID Test')
        pdf_content = base64.b64encode(f"COVID Test Report - {test_name}".encode()).decode()
        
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
        Post an observation to Canvas Medical API.
        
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
                    'test_type': observation.get('code', {}).get('text', 'Unknown'),
                    'url': f'{self.canvas_url}/Observation',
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
        test_type = observation.get('code', {}).get('text', 'Unknown')
        
        # Create Canvas lab report payload
        lab_report_payload = self.create_lab_report_payload(observation, patient_id)
        
        try:
            logging.info(f"Posting {test_type} lab report for patient {patient_id} to {url}")
            
            # Log the full request payload for debugging
            logging.info(f"Request payload: {json.dumps(lab_report_payload, indent=2)}")
            logging.info(f"Request headers: {headers}")
            
            response = requests.post(url, headers=headers, json=lab_report_payload, timeout=30)
            
            # Log response details to file only
            logging.debug(f"Response for {test_type}: Status {response.status_code}, Headers: {dict(response.headers)}")
            logging.debug(f"Response text: {response.text}")
            
            # Also log full response for debugging
            logging.info(f"Full response: Status {response.status_code}, Body: {response.text}")
            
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
                    logging.info(f"✅ SUCCESS: {test_type} for patient {patient_id} created with ID: {observation_id}")
                except json.JSONDecodeError:
                    result['response_data'] = {'id': observation_id}
                    logging.info(f"✅ SUCCESS: {test_type} for patient {patient_id} created with ID: {observation_id}")
            else:
                result['error'] = response.text
                logging.error(f"❌ FAILED: {test_type} for patient {patient_id} - Status {response.status_code}: {response.text}")
                
            return result
        
        except requests.exceptions.RequestException as e:
            error_msg = f"Request failed: {str(e)}"
            logging.error(error_msg)
            return {
                'success': False,
                'error': error_msg,
                'timestamp': datetime.now().isoformat()
            }
    
    def get_patient_observations(self, patient_id: str, bearer_token: str = None) -> Dict[str, Any]:
        """
        Retrieve all observations for a patient from Canvas Medical API.
        
        Args:
            patient_id: Canvas patient ID
            bearer_token: Optional bearer token (will fetch if not provided)
            
        Returns:
            Dictionary with success status and observations data
        """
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
        
        url = f'{self.canvas_url}/Observation'
        headers = {
            'Authorization': f'Bearer {bearer_token}',
            'content-type': 'application/json'
        }
        
        # Search for observations for this patient
        params = {
            'subject': f'Patient/{patient_id}',
            '_count': 100  # Limit results
        }
        
        try:
            logging.info(f"Retrieving observations for patient {patient_id}")
            response = requests.get(url, headers=headers, params=params, timeout=30)
            
            logging.debug(f"Response Status: {response.status_code}")
            logging.debug(f"Response Headers: {dict(response.headers)}")
            logging.debug(f"Response Text: {response.text}")
            
            if response.status_code == 200:
                data = response.json()
                observations = data.get('entry', [])
                
                result = {
                    'success': True,
                    'patient_id': patient_id,
                    'total_observations': len(observations),
                    'observations': observations,
                    'timestamp': datetime.now().isoformat()
                }
                
                logging.info(f"Successfully retrieved {len(observations)} observations for patient {patient_id}")
                return result
            else:
                error_msg = f"Failed to retrieve observations: HTTP {response.status_code}"
                logging.error(f"{error_msg}: {response.text}")
                return {
                    'success': False,
                    'error': error_msg,
                    'response_text': response.text,
                    'timestamp': datetime.now().isoformat()
                }
                
        except Exception as e:
            error_msg = f"Exception retrieving observations: {str(e)}"
            logging.error(error_msg)
            return {
                'success': False,
                'error': error_msg,
                'timestamp': datetime.now().isoformat()
            }
    
    def get_patient_diagnostic_reports(self, patient_id: str, bearer_token: str = None) -> Dict[str, Any]:
        """
        Retrieve all diagnostic reports for a patient from Canvas Medical API.
        
        Args:
            patient_id: Canvas patient ID
            bearer_token: Optional bearer token (will fetch if not provided)
            
        Returns:
            Dictionary with success status and diagnostic reports data
        """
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
        
        url = f'{self.canvas_url}/DiagnosticReport'
        headers = {
            'Authorization': f'Bearer {bearer_token}',
            'content-type': 'application/json'
        }
        
        # Search for diagnostic reports for this patient
        params = {
            'subject': f'Patient/{patient_id}',
            '_count': 100  # Limit results
        }
        
        try:
            logging.info(f"Retrieving diagnostic reports for patient {patient_id}")
            response = requests.get(url, headers=headers, params=params, timeout=30)
            
            logging.debug(f"Response Status: {response.status_code}")
            logging.debug(f"Response Headers: {dict(response.headers)}")
            logging.debug(f"Response Text: {response.text}")
            
            if response.status_code == 200:
                data = response.json()
                reports = data.get('entry', [])
                
                result = {
                    'success': True,
                    'patient_id': patient_id,
                    'total_reports': len(reports),
                    'diagnostic_reports': reports,
                    'timestamp': datetime.now().isoformat()
                }
                
                logging.info(f"Successfully retrieved {len(reports)} diagnostic reports for patient {patient_id}")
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
            error_msg = f"Exception retrieving diagnostic reports: {str(e)}"
            logging.error(error_msg)
            return {
                'success': False,
                'error': error_msg,
                'timestamp': datetime.now().isoformat()
            }
    
    def get_covid_test_results(self, patient_id: str, bearer_token: str = None) -> Dict[str, Any]:
        """
        Retrieve COVID test results for a patient (both observations and diagnostic reports).
        
        Args:
            patient_id: Canvas patient ID
            bearer_token: Optional bearer token (will fetch if not provided)
            
        Returns:
            Dictionary with COVID test results
        """
        logging.info(f"Retrieving COVID test results for patient {patient_id}")
        
        # Get both observations and diagnostic reports
        observations_result = self.get_patient_observations(patient_id, bearer_token)
        reports_result = self.get_patient_diagnostic_reports(patient_id, bearer_token)
        
        covid_observations = []
        covid_reports = []
        
        # Filter for COVID-related observations
        if observations_result.get('success'):
            for entry in observations_result.get('observations', []):
                resource = entry.get('resource', {})
                code = resource.get('code', {})
                coding = code.get('coding', [])
                
                # Look for COVID LOINC codes
                for code_entry in coding:
                    if code_entry.get('system') == 'http://loinc.org':
                        loinc_code = code_entry.get('code')
                        if loinc_code in ['94531-1', '94558-4']:  # Our COVID test codes
                            covid_observations.append(resource)
                            break
        
        # Filter for COVID-related diagnostic reports
        if reports_result.get('success'):
            for entry in reports_result.get('diagnostic_reports', []):
                resource = entry.get('resource', {})
                # All reports we created should be COVID-related
                covid_reports.append(resource)
        
        result = {
            'success': True,
            'patient_id': patient_id,
            'covid_observations': covid_observations,
            'covid_diagnostic_reports': covid_reports,
            'total_covid_observations': len(covid_observations),
            'total_covid_reports': len(covid_reports),
            'timestamp': datetime.now().isoformat()
        }
        
        logging.info(f"Found {len(covid_observations)} COVID observations and {len(covid_reports)} COVID reports for patient {patient_id}")
        return result
    
    def populate_patient_covid_tests(self, patient_id: str, test_scenario: str = "positive_sequence",
                                   bearer_token: str = None) -> List[Dict[str, Any]]:
        """
        Populate a patient with COVID test observations based on a scenario.
        
        Args:
            patient_id: Canvas patient ID
            test_scenario: Scenario to populate ("positive_sequence", "negative_sequence", "mixed_results")
            bearer_token: Authorization bearer token (optional)
            
        Returns:
            List of API responses
        """
        responses = []
        
        if test_scenario == "positive_sequence":
            # Rapid antigen positive, then PCR confirmatory positive
            rapid_date = datetime.now() - timedelta(days=1)
            pcr_date = rapid_date + timedelta(hours=6)
            
            # Create rapid antigen test (positive)
            rapid_obs = self.create_rapid_antigen_observation(
                patient_id, "positive", rapid_date, rapid_date + timedelta(minutes=15)
            )
            rapid_response = self.post_observation_to_canvas(rapid_obs, bearer_token)
            responses.append(rapid_response)
            
            # Create PCR confirmatory test (positive)
            pcr_obs = self.create_pcr_observation(
                patient_id, "positive", pcr_date, pcr_date + timedelta(hours=4)
            )
            # Add reference to rapid test if successful
            if rapid_response['success'] and 'response_data' in rapid_response:
                rapid_id = rapid_response['response_data'].get('id', 'unknown')
                pcr_obs["derivedFrom"] = [
                    {
                        "reference": f"Observation/{rapid_id}",
                        "display": "COVID-19 Rapid Antigen Test"
                    }
                ]
            
            pcr_response = self.post_observation_to_canvas(pcr_obs, bearer_token)
            responses.append(pcr_response)
            
        elif test_scenario == "negative_sequence":
            # Rapid antigen negative, then PCR negative
            rapid_date = datetime.now() - timedelta(days=1)
            pcr_date = rapid_date + timedelta(hours=8)
            
            # Create rapid antigen test (negative)
            rapid_obs = self.create_rapid_antigen_observation(
                patient_id, "negative", rapid_date, rapid_date + timedelta(minutes=15)
            )
            rapid_response = self.post_observation_to_canvas(rapid_obs, bearer_token)
            responses.append(rapid_response)
            
            # Create PCR test (negative)
            pcr_obs = self.create_pcr_observation(
                patient_id, "negative", pcr_date, pcr_date + timedelta(hours=4)
            )
            pcr_response = self.post_observation_to_canvas(pcr_obs, bearer_token)
            responses.append(pcr_response)
            
        elif test_scenario == "mixed_results":
            # Rapid antigen negative, but PCR positive (early infection)
            rapid_date = datetime.now() - timedelta(days=2)
            pcr_date = rapid_date + timedelta(days=1)
            
            # Create rapid antigen test (negative)
            rapid_obs = self.create_rapid_antigen_observation(
                patient_id, "negative", rapid_date, rapid_date + timedelta(minutes=15)
            )
            rapid_response = self.post_observation_to_canvas(rapid_obs, bearer_token)
            responses.append(rapid_response)
            
            # Create PCR test (positive) - more sensitive
            pcr_obs = self.create_pcr_observation(
                patient_id, "positive", pcr_date, pcr_date + timedelta(hours=4)
            )
            pcr_obs["note"] = [
                {
                    "text": "PCR positive despite negative rapid antigen. Likely early infection with low viral load."
                }
            ]
            pcr_response = self.post_observation_to_canvas(pcr_obs, bearer_token)
            responses.append(pcr_response)
        
        return responses


def main():
    """CLI entry point for COVID test population."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Populate Canvas Medical patients with COVID test observations')
    parser.add_argument('patient_id', help='Canvas patient ID to populate')
    parser.add_argument('--scenario', choices=['positive_sequence', 'negative_sequence', 'mixed_results'],
                       default='positive_sequence', help='Test scenario to populate (default: positive_sequence)')
    parser.add_argument('--retrieve', action='store_true', help='Retrieve COVID test results instead of creating them')
    parser.add_argument('--bearer-token', help='Bearer token for Canvas API (optional, will auto-fetch from env vars if not provided)')
    parser.add_argument('--log-file', help='Log API responses to file (default: covid_tests.log)')
    parser.add_argument('--verbose', '-v', action='store_true', help='Verbose logging to console')
    
    args = parser.parse_args()
    
    # Setup logging
    log_level = logging.DEBUG if args.verbose else logging.INFO  # More verbose logging
    log_format = '%(asctime)s - %(levelname)s - %(message)s'
    
    log_file = args.log_file or 'covid_tests.log'
    logging.basicConfig(
        level=log_level,
        format=log_format,
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler() if args.verbose else logging.NullHandler()
        ]
    )
    logging.info(f"Starting COVID test population for patient {args.patient_id} - logging to {log_file}")
    
    try:
        populator = CovidTestPopulator()
        
        if args.retrieve:
            print(f"🔍 Retrieving COVID test results for patient {args.patient_id}...")
            results = populator.get_covid_test_results(
                patient_id=args.patient_id,
                bearer_token=args.bearer_token
            )
            
            if results.get('success'):
                print(f"📊 COVID Test Results Summary:")
                print(f"   🧪 Total Observations: {results.get('total_covid_observations', 0)}")
                print(f"   📋 Total Reports: {results.get('total_covid_reports', 0)}")
                
                if args.verbose and results.get('covid_observations'):
                    print(f"\n🧪 COVID Observations:")
                    for i, obs in enumerate(results.get('covid_observations', []), 1):
                        code = obs.get('code', {}).get('coding', [{}])[0]
                        test_name = code.get('display', 'Unknown Test')
                        result_value = obs.get('valueString', 'Unknown')
                        effective_date = obs.get('effectiveDateTime', 'Unknown Date')
                        print(f"   {i}. {test_name}: {result_value} ({effective_date})")
                
                if args.verbose and results.get('covid_diagnostic_reports'):
                    print(f"\n📋 Diagnostic Reports:")
                    for i, report in enumerate(results.get('covid_diagnostic_reports', []), 1):
                        status = report.get('status', 'Unknown')
                        effective_date = report.get('effectiveDateTime', 'Unknown Date')
                        print(f"   {i}. Report Status: {status} ({effective_date})")
            else:
                print(f"❌ Failed to retrieve results: {results.get('error', 'Unknown error')}")
        else:
            responses = populator.populate_patient_covid_tests(
                args.patient_id, 
                args.scenario, 
                args.bearer_token
            )
            
            # Console output
            successful = 0
            for response in responses:
                if response['success']:
                    obs_id = response.get('response_data', {}).get('id', 'unknown') if isinstance(response.get('response_data'), dict) else 'unknown'
                    print(f"✅ {response['test_type']} for patient {response['patient_id']} (ID: {obs_id})")
                    successful += 1
                else:
                    print(f"❌ {response['test_type']} for patient {response['patient_id']} - FAILED")
            
            print(f"\n📊 Results: {successful}/{len(responses)} observations created successfully")
        
        print(f"📝 Detailed logs saved to: {log_file}")
        
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        exit(1)


if __name__ == "__main__":
    main()
