#!/usr/bin/env python3
"""
🗺️ State-Based Disease Test Generator for EpiChain

Generates COVID-19 and Zombie test results for specific US states and international locations.
Perfect for testing the geographic monitoring dashboard!
"""

import random
import time
import json
from datetime import datetime, timedelta
from epichain.reporter import DiseaseReporter
from epichain.wallet import LabWallet
from epichain.config import CDCConfig

class StateTestGenerator:
    """Generate disease test results for specific geographic locations."""
    
    def __init__(self):
        """Initialize the state test generator."""
        self.config = CDCConfig()
        self.wallet = LabWallet()
        self.reporter = DiseaseReporter(self.wallet, self.config)
        
        # US States with their full addresses
        self.us_states = {
            'alabama': 'Alabama', 'alaska': 'Alaska', 'arizona': 'Arizona', 'arkansas': 'Arkansas',
            'california': 'California', 'colorado': 'Colorado', 'connecticut': 'Connecticut',
            'delaware': 'Delaware', 'florida': 'Florida', 'georgia': 'Georgia', 'hawaii': 'Hawaii',
            'idaho': 'Idaho', 'illinois': 'Illinois', 'indiana': 'Indiana', 'iowa': 'Iowa',
            'kansas': 'Kansas', 'kentucky': 'Kentucky', 'louisiana': 'Louisiana', 'maine': 'Maine',
            'maryland': 'Maryland', 'massachusetts': 'Massachusetts', 'michigan': 'Michigan',
            'minnesota': 'Minnesota', 'mississippi': 'Mississippi', 'missouri': 'Missouri',
            'montana': 'Montana', 'nebraska': 'Nebraska', 'nevada': 'Nevada',
            'new_hampshire': 'New Hampshire', 'new_jersey': 'New Jersey', 'new_mexico': 'New Mexico',
            'new_york': 'New York', 'north_carolina': 'North Carolina', 'north_dakota': 'North Dakota',
            'ohio': 'Ohio', 'oklahoma': 'Oklahoma', 'oregon': 'Oregon', 'pennsylvania': 'Pennsylvania',
            'rhode_island': 'Rhode Island', 'south_carolina': 'South Carolina', 'south_dakota': 'South Dakota',
            'tennessee': 'Tennessee', 'texas': 'Texas', 'utah': 'Utah', 'vermont': 'Vermont',
            'virginia': 'Virginia', 'washington': 'Washington', 'west_virginia': 'West Virginia',
            'wisconsin': 'Wisconsin', 'wyoming': 'Wyoming'
        }
        
        # International locations
        self.international = {
            'canada': 'Canada', 'mexico': 'Mexico', 'united_kingdom': 'United Kingdom',
            'france': 'France', 'germany': 'Germany', 'italy': 'Italy', 'spain': 'Spain',
            'japan': 'Japan', 'south_korea': 'South Korea', 'australia': 'Australia'
        }
        
        # Disease scenarios
        self.disease_scenarios = {
            'covid_positive': {
                'results': ['DETECTED', 'POSITIVE', 'CONFIRMED'],
                'severity': ['MILD', 'MODERATE', 'SEVERE', 'CRITICAL'],
                'symptoms': ['fever', 'cough', 'shortness_of_breath', 'loss_of_taste']
            },
            'covid_negative': {
                'results': ['NOT DETECTED', 'NEGATIVE', 'CLEAR'],
                'severity': ['NONE', 'ASYMPTOMATIC'],
                'symptoms': ['none', 'mild_cold_symptoms']
            },
            'zombie_detected': {
                'results': ['INFECTED', 'ZOMBIE_VIRUS_POSITIVE', 'UNDEAD_CONFIRMED'],
                'severity': ['STAGE_1', 'STAGE_2', 'STAGE_3', 'FULL_ZOMBIE'],
                'symptoms': ['pale_skin', 'slow_movement', 'craving_brains', 'aggressive_behavior']
            }
        }
    
    def generate_state_outbreak(self, state_key: str, disease_type: str, num_cases: int = 5):
        """Generate an outbreak in a specific state."""
        state_name = self.us_states.get(state_key) or self.international.get(state_key)
        
        if not state_name:
            print(f"❌ Unknown location: {state_key}")
            return
        
        print(f"🚨 Generating {disease_type} outbreak in {state_name}...")
        print("=" * 60)
        
        # Check if we have addresses for this state
        address_key = f"{state_key}_{disease_type}"
        if address_key not in self.config.addresses:
            print(f"⚠️ No address configured for {address_key}")
            print(f"Using global {disease_type} address instead")
            address_key = disease_type
        
        for i in range(num_cases):
            case_data = self._generate_case(state_key, state_name, disease_type)
            
            print(f"\n📍 Case #{i+1} in {state_name}:")
            print(f"   Patient: {case_data['patient_id']}")
            print(f"   Result: {case_data['result']}")
            print(f"   Severity: {case_data['severity']}")
            print(f"   Location: {case_data['location']}")
            
            try:
                # Send to blockchain
                tx_hash = self.reporter.report_disease(
                    disease_type=address_key,
                    patient_id=case_data['patient_id'],
                    test_result=case_data['result'],
                    lab_id=case_data['lab_id']
                )
                
                print(f"   ✅ Blockchain TX: {tx_hash[:10]}...")
                
            except Exception as e:
                print(f"   ❌ Blockchain error: {e}")
            
            # Small delay between cases
            time.sleep(1)
        
        print(f"\n🎯 {state_name} outbreak complete: {num_cases} {disease_type} cases reported!")
    
    def generate_multi_state_outbreak(self, disease_type: str, num_states: int = 5):
        """Generate outbreaks across multiple random states."""
        print(f"🌍 Generating multi-state {disease_type} outbreak...")
        print("=" * 60)
        
        # Select random states
        selected_states = random.sample(list(self.us_states.keys()), min(num_states, len(self.us_states)))
        
        for state_key in selected_states:
            num_cases = random.randint(1, 8)
            self.generate_state_outbreak(state_key, disease_type, num_cases)
            print(f"\n⏳ Moving to next state in 2 seconds...")
            time.sleep(2)
        
        print(f"\n🚨 MULTI-STATE OUTBREAK COMPLETE!")
        print(f"   Affected states: {len(selected_states)}")
        print(f"   Disease type: {disease_type}")
    
    def generate_international_outbreak(self, disease_type: str):
        """Generate outbreaks in international locations."""
        print(f"🌎 Generating international {disease_type} outbreak...")
        print("=" * 60)
        
        for country_key, country_name in self.international.items():
            num_cases = random.randint(1, 5)
            
            print(f"\n🌍 {country_name} outbreak:")
            
            for i in range(num_cases):
                case_data = self._generate_case(country_key, country_name, disease_type)
                
                print(f"   Case #{i+1}: {case_data['patient_id']} - {case_data['result']}")
                
                try:
                    # Use international address if available
                    address_key = f"{country_key}_{disease_type}"
                    if address_key not in self.config.addresses:
                        address_key = disease_type
                    
                    tx_hash = self.reporter.report_disease(
                        disease_type=address_key,
                        patient_id=case_data['patient_id'],
                        test_result=case_data['result'],
                        lab_id=case_data['lab_id']
                    )
                    
                    print(f"   ✅ TX: {tx_hash[:10]}...")
                    
                except Exception as e:
                    print(f"   ❌ Error: {e}")
            
            time.sleep(1.5)
        
        print(f"\n🌍 International outbreak complete!")
    
    def generate_hotspot_simulation(self):
        """Simulate disease hotspots in major population centers."""
        hotspots = {
            'california': {'covid_positive': 15, 'zombie_detected': 3},
            'new_york': {'covid_positive': 12, 'zombie_detected': 2},
            'texas': {'covid_positive': 10, 'zombie_detected': 1},
            'florida': {'covid_positive': 8, 'zombie_detected': 4},
            'illinois': {'covid_positive': 6, 'zombie_detected': 1}
        }
        
        print("🔥 Simulating disease hotspots in major population centers...")
        print("=" * 60)
        
        for state, diseases in hotspots.items():
            state_name = self.us_states[state]
            print(f"\n🔥 HOTSPOT: {state_name}")
            
            for disease_type, case_count in diseases.items():
                print(f"   Generating {case_count} {disease_type} cases...")
                self.generate_state_outbreak(state, disease_type, case_count)
                time.sleep(1)
        
        print(f"\n🔥 Hotspot simulation complete!")
    
    def _generate_case(self, location_key: str, location_name: str, disease_type: str) -> dict:
        """Generate a single test case for a location."""
        scenario = self.disease_scenarios.get(disease_type, {})
        
        # Generate patient ID
        patient_number = random.randint(1000, 9999)
        patient_id = f"{location_key}_{patient_number}"
        
        # Generate lab ID based on location
        if location_key in self.us_states:
            lab_facilities = [
                f"{location_name}_State_Lab",
                f"{location_name}_Public_Health",
                f"{location_name}_Medical_Center",
                "CDC_Regional_Lab"
            ]
        else:
            lab_facilities = [
                f"{location_name}_National_Lab",
                f"{location_name}_Health_Ministry",
                "WHO_Reference_Lab"
            ]
        
        return {
            'patient_id': patient_id,
            'result': random.choice(scenario.get('results', ['POSITIVE'])),
            'severity': random.choice(scenario.get('severity', ['MODERATE'])),
            'symptoms': random.choice(scenario.get('symptoms', ['standard'])),
            'location': location_name,
            'lab_id': random.choice(lab_facilities),
            'timestamp': datetime.now().isoformat()
        }
    
    def list_available_locations(self):
        """List all available states and countries."""
        print("🗺️ Available Locations for Testing:")
        print("=" * 50)
        
        print("\n🇺🇸 US States:")
        for key, name in sorted(self.us_states.items()):
            print(f"   {key} -> {name}")
        
        print("\n🌍 International:")
        for key, name in sorted(self.international.items()):
            print(f"   {key} -> {name}")
        
        print(f"\nTotal: {len(self.us_states)} states + {len(self.international)} countries")

def main():
    """Main function for state-based test generation."""
    print("🗺️ Welcome to the State-Based Disease Test Generator! 🦠")
    print("=" * 60)
    
    generator = StateTestGenerator()
    
    while True:
        print("\nChoose your scenario:")
        print("1. 🏛️ Single state outbreak")
        print("2. 🌊 Multi-state outbreak") 
        print("3. 🌍 International outbreak")
        print("4. 🔥 Hotspot simulation")
        print("5. 🧟 Zombie pandemic")
        print("6. 📋 List available locations")
        print("7. 🚪 Exit")
        
        choice = input("\nEnter your choice (1-7): ").strip()
        
        if choice == "1":
            generator.list_available_locations()
            state = input("\nEnter state/country key: ").strip().lower()
            disease = input("Enter disease type (covid_positive/covid_negative/zombie_detected): ").strip()
            cases = int(input("Enter number of cases (1-20): ") or "5")
            generator.generate_state_outbreak(state, disease, cases)
            
        elif choice == "2":
            disease = input("Enter disease type (covid_positive/covid_negative/zombie_detected): ").strip()
            states = int(input("Enter number of states (1-10): ") or "5")
            generator.generate_multi_state_outbreak(disease, states)
            
        elif choice == "3":
            disease = input("Enter disease type (covid_positive/covid_negative/zombie_detected): ").strip()
            generator.generate_international_outbreak(disease)
            
        elif choice == "4":
            generator.generate_hotspot_simulation()
            
        elif choice == "5":
            print("🧟 Initiating zombie pandemic across multiple states...")
            generator.generate_multi_state_outbreak("zombie_detected", 8)
            
        elif choice == "6":
            generator.list_available_locations()
            
        elif choice == "7":
            print("🗺️ Stay safe out there! Monitor the map for outbreaks...")
            break
            
        else:
            print("❌ Invalid choice. Try again!")

if __name__ == "__main__":
    main()
