from canvas_sdk.events import EventType
from canvas_sdk.protocols import BaseProtocol
from canvas_sdk.utils import Http
from canvas_sdk.v1.data.patient import Patient, PatientAddress

from logger import log
import json

# EpiChain API service configuration
EPICHAIN_API_URL = "https://75ac96a58289.ngrok-free.app"  # Update with your ngrok URL


class ZombieDetectionProtocol(BaseProtocol):
    """A protocol that detects zombie virus outbreaks from lab results."""

    # Respond to lab report creation events
    RESPONDS_TO = EventType.Name(EventType.LAB_REPORT_CREATED)
    
    # Define zombie-related LOINC codes (fictional for fun!)
    TARGET_LOINC_CODES = {
        "99999-1",  # Zombie Virus RNA [Presence] in Blood
        "99999-2",  # Zombie Antibodies [Titer] in Serum
        "99999-3",  # Zombie Bite Infection Marker [Presence] in Wound
        "99999-4",  # Zombie Cure Effectiveness [Ratio] in Blood
    }
    
    def __init__(self, event, secrets=None, environment=None):
        """Initialize the zombie protocol."""
        super().__init__(event)
        self.secrets = secrets
        self.environment = environment
        log.info("🧟 Zombie Detection Protocol initialized - monitoring for zombie outbreaks!")

    def compute(self):
        """
        This method is called when a LAB_REPORT_CREATED event is fired.
        Checks for zombie virus markers and bite infections.
        """
        
        # Get the lab report instance
        if not (hasattr(self.event.target, 'instance') and self.event.target.instance):
            log.info("No lab report instance available")
            return
            
        lab_report = self.event.target.instance
        event_context = self.event.context
        patient_id = event_context.get('patient').get('id')
        log.info(f"Patient id: {patient_id}")

        patient = Patient.objects.get(id=patient_id)
        log.info(f"Patient: {patient}")

        log.info(f"Found patient: {patient.first_name} {patient.last_name} (ID: {patient.id})")
        patient_addresses = patient.addresses.all()
        address = PatientAddress.objects.get(id=patient_addresses.first().id)
        log.info(f"Patient address: {address.street}, {address.city}, {address.state_code}, {address.zip_code}")

        # Check if this lab report contains any zombie-related tests
        zombie_results = self._get_zombie_test_results(lab_report)
        log.info(f"🧟 Zombie test results: {zombie_results}")
        
        if zombie_results:
            for result in zombie_results:
                loinc_code = result['loinc_code']
                result_value = result['value']
                test_name = result['test_name']
                
                # Determine zombie status
                zombie_type = self._classify_zombie_result(loinc_code, result_value)
                log.info(f"Results: {result}")
                
                # Get patient state for geographic reporting
                patient = self.event.context.patient.id
                patient_state = self._get_patient_state_from_event()
                log.info(f"State: {patient_state}")
                log.info(f"Patient: {patient}")
                
                if zombie_type:
                    log.info(f"🧟 ZOMBIE ALERT: {test_name} (LOINC: {loinc_code}) = {result_value}")
                    log.info(f"🚨 Zombie classification: {zombie_type}")
                    log.info(f"Patient state: {patient_state}")
                    
                    # Send to overall zombie address
                    self._send_zombie_report(zombie_type, result, "overall")
                    
                    # Send to state-specific address if state is available
                    if patient_state:
                        state_disease_type = f"{patient_state.lower()}_{zombie_type}"
                        self._send_zombie_report(state_disease_type, result, "state", patient_state)
                    
                else:
                    log.info(f"✅ No zombie threat: {test_name} (LOINC: {loinc_code}) = {result_value}")
        else:
            # Log that we ignored this update
            log.debug(f"Lab report {self.event.target.id} created but no zombie LOINC codes found")
    
    def _send_zombie_report(self, zombie_type: str, result: dict, report_type: str = "overall", state: str = None):
        """Send a zombie detection report to EpiChain API service."""
        try:
            # Prepare report data
            report_data = {
                "disease_type": zombie_type,
                "loinc_code": result['loinc_code'],
                "result_value": result['value'],
                "test_name": result['test_name'],
                "timestamp": self._get_current_timestamp(),
                "lab_id": "zombie_lab",
                "report_type": report_type,  # "overall" or "state"
                "patient_state": state if state else "unknown",
                "severity": self._get_zombie_severity(result['value']),
                "containment_level": self._get_containment_level(zombie_type)
            }
            
            log.info(f"🧟 Sending zombie report to EpiChain API: {zombie_type} ({report_type})")
            if state:
                log.info(f"🗺️ Geographic report for state: {state}")
            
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
            
            log.info(f"🚨 ZOMBIE ALERT sent to API - Type: {zombie_type} ({report_type})")
            
        except Exception as e:
            log.error(f"❌ Failed to send zombie report: {e}")
    
    def _get_zombie_test_results(self, lab_report) -> list[dict]:
        """Extract zombie test results from the lab report using Canvas structure."""
        results = []
        
        try:
            # Canvas lab reports have values.all() containing the test results
            if hasattr(lab_report, 'values'):
                for value in lab_report.values.all():
                    log.info(f"Processing value: {value.value} {getattr(value, 'units', '')}")
                    
                    # Check each coding to see if it's a zombie test
                    for coding in value.codings.all():
                        log.info(f"Checking coding: {coding.system} | {coding.name} | {coding.code}")
                        
                        # Check if this is a zombie LOINC code
                        if (hasattr(coding, 'system') and 
                            'loinc' in coding.system.lower() and 
                            hasattr(coding, 'code') and 
                            coding.code in self.TARGET_LOINC_CODES):
                            
                            log.info(f"🧟 Found zombie test: {coding.code} - {coding.name}")
                            
                            result = {
                                'loinc_code': coding.code,
                                'value': value.value,
                                'test_name': coding.name,
                                'units': getattr(value, 'units', ''),
                                'system': coding.system
                            }
                            results.append(result)
                            log.info(f"Added zombie result: {result}")
                            break  # Found zombie test for this value, move to next value
            
            log.info(f"Total zombie results found: {len(results)}")
            
        except Exception as e:
            log.error(f"Error extracting zombie results from Canvas lab report: {e}")
            
        return results
    
    def _classify_zombie_result(self, loinc_code: str, result_value: str) -> str:
        """Classify the type of zombie detection based on LOINC code and result."""
        if not result_value:
            return None
        
        value_lower = str(result_value).lower().strip()
        
        # Zombie virus detection
        if loinc_code == "99999-1":  # Zombie Virus RNA
            if any(indicator in value_lower for indicator in ['detected', 'positive', 'present']):
                return "zombie_detected"
        
        # Zombie bite infection
        elif loinc_code == "99999-3":  # Zombie Bite Infection
            if any(indicator in value_lower for indicator in ['infected', 'positive', 'present']):
                return "zombie_bite"
        
        # Zombie cure effectiveness
        elif loinc_code == "99999-4":  # Zombie Cure
            if any(indicator in value_lower for indicator in ['effective', 'cured', 'successful']):
                return "zombie_cure"
        
        # Zombie antibodies (could indicate immunity or infection)
        elif loinc_code == "99999-2":  # Zombie Antibodies
            try:
                # Try to parse as a number (titer level)
                titer = float(value_lower.replace('>', '').replace('<', ''))
                if titer > 100:  # High antibody levels
                    return "zombie_detected"
            except:
                if any(indicator in value_lower for indicator in ['high', 'elevated', 'positive']):
                    return "zombie_detected"
        
        return None
    
    def _get_zombie_severity(self, result_value: str) -> str:
        """Determine zombie threat severity."""
        value_lower = str(result_value).lower()
        
        if any(word in value_lower for word in ['severe', 'critical', 'outbreak']):
            return "CRITICAL"
        elif any(word in value_lower for word in ['moderate', 'elevated']):
            return "HIGH"
        elif any(word in value_lower for word in ['mild', 'low']):
            return "MEDIUM"
        else:
            return "LOW"
    
    def _get_containment_level(self, zombie_type: str) -> str:
        """Determine required containment level."""
        if zombie_type == "zombie_detected":
            return "LEVEL_4_BIOHAZARD"
        elif zombie_type == "zombie_bite":
            return "LEVEL_3_QUARANTINE"
        elif zombie_type == "zombie_cure":
            return "LEVEL_1_MONITORING"
        else:
            return "LEVEL_2_PRECAUTION"
    
    def _get_current_timestamp(self) -> str:
        """Get current timestamp (Canvas-compatible)."""
        return "2025-08-31T00:00:00Z"  # You might want to get this from the event
    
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
