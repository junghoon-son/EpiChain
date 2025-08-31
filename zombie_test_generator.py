#!/usr/bin/env python3
"""
🧟 Zombie Virus Test Generator for EpiChain

Creates fake zombie virus test results for demonstration purposes.
Because who doesn't want to track zombie outbreaks on the blockchain? 🧟‍♂️
"""

import random
import time
from datetime import datetime, timedelta
from epichain.reporter import DiseaseReporter
from epichain.wallet import LabWallet
from epichain.config import CDCConfig

class ZombieTestGenerator:
    """Generate zombie virus test results for blockchain reporting."""
    
    def __init__(self):
        """Initialize the zombie test generator."""
        self.config = CDCConfig()
        self.wallet = LabWallet()
        self.reporter = DiseaseReporter(self.wallet, self.config)
        
        # Zombie test scenarios
        self.zombie_scenarios = [
            {
                "disease_type": "zombie_detected",
                "test_name": "Zombie Virus RNA Detection",
                "loinc_code": "99999-1",
                "possible_results": ["DETECTED", "NOT DETECTED", "INCONCLUSIVE"],
                "severity_levels": ["LOW", "MEDIUM", "HIGH", "CRITICAL"],
                "patient_types": ["patient_zero", "survivor", "infected_civilian", "military_personnel"]
            },
            {
                "disease_type": "zombie_bite",
                "test_name": "Zombie Bite Infection Marker",
                "loinc_code": "99999-3", 
                "possible_results": ["INFECTED", "HEALING", "NECROTIC", "CLEAN"],
                "severity_levels": ["MINOR_BITE", "DEEP_WOUND", "SEVERE_TRAUMA", "AMPUTATION_REQUIRED"],
                "patient_types": ["bite_victim", "first_responder", "evacuee", "quarantine_breach"]
            },
            {
                "disease_type": "zombie_cure",
                "test_name": "Zombie Cure Effectiveness Test",
                "loinc_code": "99999-4",
                "possible_results": ["EFFECTIVE", "PARTIAL", "INEFFECTIVE", "ADVERSE_REACTION"],
                "severity_levels": ["FULL_RECOVERY", "IMPROVING", "STABLE", "DETERIORATING"],
                "patient_types": ["test_subject", "volunteer", "critical_case", "control_group"]
            }
        ]
    
    def generate_zombie_outbreak(self, num_cases: int = 5, delay_seconds: float = 2.0):
        """Generate a zombie outbreak with multiple test results."""
        print("🧟 ZOMBIE OUTBREAK DETECTED! Generating test results...")
        print("=" * 60)
        
        for i in range(num_cases):
            scenario = random.choice(self.zombie_scenarios)
            
            # Generate test result
            result = self._generate_test_result(scenario)
            
            print(f"\n🧟 Case #{i+1}: {result['patient_id']}")
            print(f"   Test: {result['test_name']}")
            print(f"   Result: {result['result_value']}")
            print(f"   Severity: {result['severity']}")
            print(f"   Containment: {result['containment_level']}")
            
            try:
                # Send to blockchain
                tx_hash = self.reporter.report_disease(
                    disease_type=result['disease_type'],
                    patient_id=result['patient_id'],
                    test_result=result['result_value'],
                    lab_id=result['lab_id']
                )
                
                print(f"   ✅ Blockchain TX: {tx_hash[:10]}...")
                
            except Exception as e:
                print(f"   ❌ Blockchain error: {e}")
            
            # Wait between cases for dramatic effect
            if i < num_cases - 1:
                print(f"   ⏳ Next case in {delay_seconds} seconds...")
                time.sleep(delay_seconds)
        
        print(f"\n🚨 OUTBREAK COMPLETE: {num_cases} zombie cases reported to CDC blockchain!")
    
    def generate_single_test(self, scenario_type: str = None):
        """Generate a single zombie test result."""
        if scenario_type:
            scenario = next((s for s in self.zombie_scenarios if s['disease_type'] == scenario_type), None)
            if not scenario:
                print(f"❌ Unknown scenario type: {scenario_type}")
                return
        else:
            scenario = random.choice(self.zombie_scenarios)
        
        result = self._generate_test_result(scenario)
        
        print(f"🧟 Generating zombie test: {result['test_name']}")
        print(f"   Patient: {result['patient_id']}")
        print(f"   Result: {result['result_value']}")
        print(f"   Disease Type: {result['disease_type']}")
        
        try:
            tx_hash = self.reporter.report_disease(
                disease_type=result['disease_type'],
                patient_id=result['patient_id'],
                test_result=result['result_value'],
                lab_id=result['lab_id']
            )
            
            print(f"   ✅ Sent to blockchain: {tx_hash}")
            return tx_hash
            
        except Exception as e:
            print(f"   ❌ Failed to send: {e}")
            return None
    
    def _generate_test_result(self, scenario: dict) -> dict:
        """Generate a realistic zombie test result."""
        timestamp = datetime.now()
        
        # Generate patient ID based on scenario
        patient_type = random.choice(scenario['patient_types'])
        patient_number = random.randint(1000, 9999)
        patient_id = f"{patient_type}_{patient_number}"
        
        # Generate lab ID
        lab_facilities = ["CDC_ATLANTA", "USAMRIID", "ZOMBIE_RESEARCH_LAB", "FIELD_HOSPITAL", "QUARANTINE_FACILITY"]
        lab_id = random.choice(lab_facilities)
        
        result = {
            "disease_type": scenario['disease_type'],
            "test_name": scenario['test_name'],
            "loinc_code": scenario['loinc_code'],
            "result_value": random.choice(scenario['possible_results']),
            "severity": random.choice(scenario['severity_levels']),
            "patient_id": patient_id,
            "lab_id": lab_id,
            "timestamp": timestamp.isoformat(),
            "containment_level": self._get_containment_level(scenario['disease_type']),
            "location": self._get_random_location(),
            "notes": self._generate_zombie_notes(scenario['disease_type'])
        }
        
        return result
    
    def _get_containment_level(self, disease_type: str) -> str:
        """Get appropriate containment level for zombie type."""
        containment_map = {
            "zombie_detected": "LEVEL_4_BIOHAZARD",
            "zombie_bite": "LEVEL_3_QUARANTINE", 
            "zombie_cure": "LEVEL_1_MONITORING"
        }
        return containment_map.get(disease_type, "LEVEL_2_PRECAUTION")
    
    def _get_random_location(self) -> str:
        """Generate random outbreak location."""
        locations = [
            "Raccoon_City", "Silent_Hill", "Haddonfield", "Sleepy_Hollow",
            "Mystic_Falls", "Hawkins", "Twin_Peaks", "Beacon_Hills",
            "Gotham_City", "Arkham", "Salem", "Sunnydale"
        ]
        return random.choice(locations)
    
    def _generate_zombie_notes(self, disease_type: str) -> str:
        """Generate appropriate notes for zombie test."""
        notes_map = {
            "zombie_detected": [
                "Patient exhibits classic zombie symptoms: pale skin, slow movement, craving for brains",
                "Viral RNA detected in blood sample - immediate quarantine recommended",
                "Patient unresponsive to normal stimuli, shows aggressive behavior",
                "Recommend immediate administration of experimental cure ZOM-B-GONE"
            ],
            "zombie_bite": [
                "Fresh bite wound on left arm, signs of infection spreading",
                "Bite mark consistent with human teeth, unusual depth and tearing",
                "Patient reports attack by 'person acting strangely'", 
                "Wound shows signs of necrosis, amputation may be necessary"
            ],
            "zombie_cure": [
                "Patient showing positive response to ZOM-B-GONE treatment",
                "Cognitive function returning to normal levels",
                "Viral load decreasing, recommend continued treatment",
                "Patient no longer craves human flesh - cure appears effective"
            ]
        }
        
        return random.choice(notes_map.get(disease_type, ["Standard zombie protocol applied"]))

def main():
    """Main function for zombie test generation."""
    print("🧟 Welcome to the Zombie Virus Test Generator! 🧟‍♂️")
    print("=" * 50)
    
    generator = ZombieTestGenerator()
    
    while True:
        print("\nChoose your zombie scenario:")
        print("1. 🧟 Single zombie detection")
        print("2. 🧟‍♂️ Single zombie bite")
        print("3. 💉 Single zombie cure test")
        print("4. 🚨 Full zombie outbreak (5 cases)")
        print("5. 💀 Massive outbreak (10 cases)")
        print("6. 🏃 Exit (run for your life!)")
        
        choice = input("\nEnter your choice (1-6): ").strip()
        
        if choice == "1":
            generator.generate_single_test("zombie_detected")
        elif choice == "2":
            generator.generate_single_test("zombie_bite")
        elif choice == "3":
            generator.generate_single_test("zombie_cure")
        elif choice == "4":
            generator.generate_zombie_outbreak(5, 2.0)
        elif choice == "5":
            generator.generate_zombie_outbreak(10, 1.0)
        elif choice == "6":
            print("🏃 Stay safe out there! The zombies are coming...")
            break
        else:
            print("❌ Invalid choice. Try again!")

if __name__ == "__main__":
    main()
