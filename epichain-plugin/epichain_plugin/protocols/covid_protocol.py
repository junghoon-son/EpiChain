from canvas_sdk.events import EventType
from canvas_sdk.protocols import BaseProtocol
from canvas_sdk.utils import Http
from canvas_sdk.v1.data.patient import Patient, PatientAddress

from logger import log
import json

# EpiChain API service configuration
EPICHAIN_API_URL = "https://75ac96a58289.ngrok-free.app"  # You can change this URL


class LabUpdateProtocol(BaseProtocol):
    """A protocol that responds to specific lab result updates based on LOINC codes."""

    # Respond to lab report creation events
    RESPONDS_TO = EventType.Name(EventType.LAB_REPORT_CREATED)
    
    # Define specific LOINC codes you want to monitor (COVID-19 tests)
    TARGET_LOINC_CODES = {
        "94500-6",  # SARS-CoV-2 (COVID-19) RNA [Presence] in Respiratory specimen
        "94531-1",  # SARS-CoV-2 (COVID-19) RNA panel - Respiratory specimen by NAA with probe detection
        "94558-4",  # SARS-CoV-2 (COVID-19) Ag [Presence] in Respiratory specimen by Rapid immunoassay
    }
    
    def __init__(self, event, secrets=None, environment=None):
        """Initialize the protocol."""
        super().__init__(event)
        self.secrets = secrets
        self.environment = environment
        log.info("COVID Protocol initialized - will report to EpiChain API")

    def compute(self):
        """
        This method is called when a LAB_REPORT_CREATED event is fired.
        Checks COVID test results for "detected" vs "not detected" values.
        """
        
        # Get the lab report instance
        if not (hasattr(self.event.target, 'instance') and self.event.target.instance):
            log.info("No lab report instance available")
            return
            
        lab_report = self.event.target.instance
        event_context = self.event.context
        patient_id = event_context.get('patient').get('id')
        log.info(f"Patient id: {patient_id}")

        # patient = Patient.objects.filter(id=patient_id).first()

        patient = Patient.objects.get(id=patient_id)
        log.info(f"Patient: {patient}")

        # patient = PatientData.objects.get(id=patient_id)
        log.info(f"Found patient: {patient.first_name} {patient.last_name} (ID: {patient.id})")
        patient_addresses = patient.addresses.all()
        address = PatientAddress.objects.get(id=patient_addresses.first().id)
        log.info(f"Patient address: {address.street}, {address.city}, {address.state_code}, {address.zip_code}")


        # Check if this lab report contains any of our target COVID LOINC codes
        covid_results = self._get_covid_test_results(lab_report)
        # log.info(f"Covid results: {covid_results}")
        # log.info(f"Lab report: {lab_report}")
        # log.info(f"Event: {self.event}")
        # log.info(f"context: {self.event.context}")
        # log.info(f"patient_id: {patient_id}")

        if covid_results:
            for result in covid_results:
                loinc_code = result['loinc_code']
                result_value = result['value']
                test_name = result['test_name']
                
                # Check if COVID is detected
                is_detected = self._is_covid_detected(result_value)
                log.info(f"Results: {result}")
                
                # Get patient state for geographic reporting
                patient = self.event.context.patient.id
                patient_state = self._get_patient_state_from_event()
                log.info(f"State: {patient_state}")
                log.info(f"Patient: {patient}")

                if is_detected:
                    log.info(f"COVID DETECTED: {test_name} (LOINC: {loinc_code}) = {result_value}")
                    log.info(f"COVID POSITIVE RESULT - LOINC {loinc_code}: {test_name} = {result_value}")
                    log.info(f"Patient state: {patient_state}")
                    
                    # Send to overall COVID positive address
                    self._send_covid_report("covid_positive", result, "overall")
                    
                    # Send to state-specific address if state is available
                    if patient_state:
                        state_disease_type = f"{patient_state.lower()}_covid_positive"
                        self._send_covid_report(state_disease_type, result, "state", patient_state)
                    
                else:
                    log.info(f"COVID Not Detected: {test_name} (LOINC: {loinc_code}) = {result_value}")
                    log.info(f"COVID NEGATIVE RESULT - LOINC {loinc_code}: {test_name} = {result_value}")
                    log.info(f"Patient state: {patient_state}")
                    
                    # Send to overall COVID negative address
                    self._send_covid_report("covid_negative", result, "overall")
                    
                    # Send to state-specific address if state is available
                    if patient_state:
                        state_disease_type = f"{patient_state.lower()}_covid_negative"
                        self._send_covid_report(state_disease_type, result, "state", patient_state)
        else:
            # Log that we ignored this update
            log.debug(f"Lab report {self.event.target.id} created but no COVID LOINC codes found")
    
    def _send_covid_report(self, disease_type: str, result: dict, report_type: str = "overall", state: str = None):
        """Send a COVID test result to EpiChain API service."""
        try:
            # Prepare report data
            report_data = {
                "disease_type": disease_type,
                "loinc_code": result['loinc_code'],
                "result_value": result['value'],
                "test_name": result['test_name'],
                "timestamp": self._get_current_timestamp(),
                "lab_id": "canvas_lab",
                # "patient_id": self.event.context.patient.id,
                "report_type": report_type,  # "overall" or "state"
                "patient_state": state if state else "unknown"
            }
            
            log.info(f"📡 Sending COVID report to EpiChain API: {disease_type} ({report_type})")
            if state:
                log.info(f"🗺️ Geographic report for state: {state}")
            # log.info(f"Report data: {json.dumps(report_data, indent=2)}")
            
            # Use Canvas Http utility to make the API call
            http = Http()
            http.post(
                f"{EPICHAIN_API_URL}/api/report",
                headers={
                    "Content-Type": "application/json",
                    "ngrok-skip-browser-warning": "true"
                },
                json=report_data
            )
            
            log.info(f"✅ COVID report sent to API - Disease: {disease_type} ({report_type})")
            
        except Exception as e:
            log.error(f"❌ Failed to send COVID report: {e}")
    
    def _get_current_timestamp(self) -> str:
        """Get current timestamp (Canvas-compatible)."""
        # Since we can't import datetime, we'll use a simple approach
        return "2025-08-30T22:00:00Z"  # You might want to get this from the event
    
    def _get_patient_state_from_event(self) -> str:
        """Extract patient's state from their address using existing patient data."""
        try:
            # Use the same approach as the compute method
            event_context = self.event.context
            patient_id = event_context.get('patient').get('id')
            
            patient = Patient.objects.get(id=patient_id)
            patient_addresses = patient.addresses.all()
            
            if patient_addresses:
                address = PatientAddress.objects.get(id=patient_addresses.first().id)
                state_code = address.state_code
                
                if state_code:
                    # Convert state code to full state name for geographic config compatibility
                    state_clean = str(state_code).lower().strip()
                    
                    # Map state codes to full names (for geographic addresses)
                    state_mapping = {
                        'ca': 'california', 'ny': 'new_york', 'tx': 'texas', 'fl': 'florida',
                        'il': 'illinois', 'pa': 'pennsylvania', 'oh': 'ohio', 'ga': 'georgia',
                        'nc': 'north_carolina', 'mi': 'michigan', 'nj': 'new_jersey', 'va': 'virginia',
                        'wa': 'washington', 'az': 'arizona', 'ma': 'massachusetts', 'tn': 'tennessee',
                        'in': 'indiana', 'mo': 'missouri', 'md': 'maryland', 'wi': 'wisconsin',
                        'co': 'colorado', 'mn': 'minnesota', 'sc': 'south_carolina', 'al': 'alabama',
                        'la': 'louisiana', 'ky': 'kentucky', 'or': 'oregon', 'ok': 'oklahoma',
                        'ct': 'connecticut', 'ut': 'utah', 'ia': 'iowa', 'nv': 'nevada',
                        'ar': 'arkansas', 'ms': 'mississippi', 'ks': 'kansas', 'nm': 'new_mexico',
                        'ne': 'nebraska', 'wv': 'west_virginia', 'id': 'idaho', 'hi': 'hawaii',
                        'nh': 'new_hampshire', 'me': 'maine', 'ri': 'rhode_island', 'mt': 'montana',
                        'de': 'delaware', 'sd': 'south_dakota', 'nd': 'north_dakota', 'ak': 'alaska',
                        'vt': 'vermont', 'wy': 'wyoming'
                    }
                    
                    # Convert state code to full name if it's a 2-letter code
                    if len(state_clean) == 2 and state_clean in state_mapping:
                        full_state_name = state_mapping[state_clean]
                        log.info(f"✅ Found patient state: {state_clean} → {full_state_name}")
                        return full_state_name
                    else:
                        log.info(f"✅ Found patient state: {state_clean}")
                        return state_clean
            
            log.info("No address with state information found for patient")
            return None
                
        except Exception as e:
            log.error(f"Error getting patient state: {e}")
            return None
    
    def _get_covid_test_results(self, lab_report) -> list[dict]:
        """Extract COVID test results from the lab report using Canvas structure."""
        results = []
        
        try:
            # Canvas lab reports have values.all() containing the test results
            if hasattr(lab_report, 'values'):
                for value in lab_report.values.all():
                    log.info(f"Processing value: {value.value} {getattr(value, 'units', '')}")
                    
                    # Check each coding to see if it's a COVID test
                    for coding in value.codings.all():
                        log.info(f"Checking coding: {coding.system} | {coding.name} | {coding.code}")
                        
                        # Check if this is a COVID LOINC code
                        if (hasattr(coding, 'system') and 
                            'loinc' in coding.system.lower() and 
                            hasattr(coding, 'code') and 
                            coding.code in self.TARGET_LOINC_CODES):
                            
                            log.info(f"✅ Found COVID test: {coding.code} - {coding.name}")
                            
                            result = {
                                'loinc_code': coding.code,
                                'value': value.value,
                                'test_name': coding.name,
                                'units': getattr(value, 'units', ''),
                                'system': coding.system
                            }
                            results.append(result)
                            log.info(f"Added COVID result: {result}")
                            break  # Found COVID test for this value, move to next value
            
            log.info(f"Total COVID results found: {len(results)}")
            
        except Exception as e:
            log.error(f"Error extracting COVID results from Canvas lab report: {e}")
            
        return results
    
    # Removed old helper methods - now using Canvas structure directly
    
    def _is_covid_detected(self, result_value: str) -> bool:
        """
        Determine if COVID is detected based on the result value.
        Returns True for positive/detected results, False for negative/not detected.
        """
        if not result_value:
            return False
        
        # Convert to lowercase for case-insensitive comparison
        value_lower = str(result_value).lower().strip()
        
        # Positive indicators
        positive_indicators = [
            'detected', 'positive', 'pos', 'present', 'reactive', 
            'abnormal', 'elevated', 'high', 'yes', 'true', '+'
        ]
        
        # Negative indicators  
        negative_indicators = [
            'not detected', 'negative', 'neg', 'not present', 'absent',
            'non-reactive', 'normal', 'low', 'no', 'false', '-'
        ]
        
        # Check for positive indicators
        for indicator in positive_indicators:
            if indicator in value_lower:
                return True
        
        # Check for negative indicators
        for indicator in negative_indicators:
            if indicator in value_lower:
                return False
        
        # If we can't determine, log it and return False (assume negative)
        log.warning(f"Could not determine COVID detection status from value: '{result_value}'")
        return False