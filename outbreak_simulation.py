"""
Disease Outbreak Simulation for EpiChain.
Simulates COVID and zombie outbreaks with geographic spread patterns.
"""

import json
import os
import sys
import time
import random
import logging
import argparse
import csv
from datetime import datetime
from typing import Dict, Any, List, Tuple
from dotenv import load_dotenv

# Import disease populators
try:
    from epichain.covid_test_populator import CovidTestPopulator
    from epichain.zombie_outbreak_populator import ZombieOutbreakPopulator
    from epichain.auth import get_canvas_bearer_token
except ImportError:
    # Handle case when running as script directly
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    try:
        from epichain.covid_test_populator import CovidTestPopulator
        from epichain.zombie_outbreak_populator import ZombieOutbreakPopulator
        from epichain.auth import get_canvas_bearer_token
    except ImportError as e:
        print(f"❌ Failed to import required modules: {e}")
        print("💡 Make sure all dependencies are installed:")
        print("   pip install -r requirements.txt")
        sys.exit(1)


class OutbreakSimulation:
    """Simulates disease outbreaks with geographic spread patterns."""
    
    def __init__(self):
        """Initialize the outbreak simulation."""
        load_dotenv()
        
        # Initialize populators
        self.covid_populator = CovidTestPopulator()
        self.zombie_populator = ZombieOutbreakPopulator()
        
        # Load geographic and patient data
        self.geographic_data = self._load_geographic_data()
        self.patient_data = self._load_patient_data()
        
        # Define state adjacencies for spread patterns
        self.state_adjacencies = self._define_state_adjacencies()
        
        # Simulation state
        self.current_day = 0
        self.infected_states = {
            'covid': set(),
            'zombie': set()
        }
        self.hotspots = {'New_York', 'California'}  # NY and SF (CA) are hotspots
        
        # Track simulation statistics
        self.stats = {
            'covid': {'total_cases': 0, 'by_state': {}},
            'zombie': {'total_cases': 0, 'by_state': {}},
            'simulation_start': datetime.now()
        }
    
    def _load_geographic_data(self) -> Dict[str, Any]:
        """Load geographic mapping data."""
        try:
            with open('geographic_mapping.json', 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            logging.error("Geographic mapping file not found")
            return {'states': {}}
    
    def _load_patient_data(self) -> List[Dict[str, Any]]:
        """Load patient data from CSV file."""
        try:
            with open('patient_tracking_submitted.csv', 'r', encoding='utf-8') as f:
                csv_reader = csv.DictReader(f)
                patients = []
                for row in csv_reader:
                    if row['success'] == 'True' and row['patient_id']:  # Only successful patients
                        # Convert to format expected by outbreak simulation
                        patient = {
                            'id': row['patient_id'],
                            'name': row['full_name'],
                            'address': [{
                                'state': row['state'],  # Keep abbreviation from CSV
                                'city': row['city'],
                                'postal_code': row['postal_code']
                            }],
                            'canvas_created': True
                        }
                        patients.append(patient)
                logging.info(f"Loaded {len(patients)} patients from CSV")
                return patients
        except FileNotFoundError:
            logging.error("Patient CSV file not found - looking for patient_tracking_submitted.csv")
            return []
    
    def _define_state_adjacencies(self) -> Dict[str, List[str]]:
        """Define which states border each other for spread patterns."""
        return {
            'California': ['Nevada', 'Arizona', 'Oregon'],
            'Nevada': ['California', 'Arizona', 'Utah', 'Idaho', 'Oregon'],
            'Arizona': ['California', 'Nevada', 'Utah', 'Colorado', 'New_Mexico'],
            'Oregon': ['California', 'Nevada', 'Idaho', 'Washington'],
            'Utah': ['Nevada', 'Arizona', 'Colorado', 'Wyoming', 'Idaho'],
            'Colorado': ['Arizona', 'Utah', 'Wyoming', 'Nebraska', 'Kansas', 'Oklahoma', 'New_Mexico'],
            'New_Mexico': ['Arizona', 'Colorado', 'Oklahoma', 'Texas'],
            'Idaho': ['Oregon', 'Nevada', 'Utah', 'Wyoming', 'Montana', 'Washington'],
            'Washington': ['Oregon', 'Idaho'],
            'Wyoming': ['Utah', 'Colorado', 'Nebraska', 'South_Dakota', 'Montana', 'Idaho'],
            'Montana': ['Idaho', 'Wyoming', 'South_Dakota', 'North_Dakota'],
            
            # Northeast spread from NY
            'New_York': ['Vermont', 'Massachusetts', 'Connecticut', 'New_Jersey', 'Pennsylvania'],
            'Massachusetts': ['Vermont', 'New_Hampshire', 'Rhode_Island', 'Connecticut', 'New_York'],
            'Vermont': ['New_Hampshire', 'Massachusetts', 'New_York'],
            'New_Hampshire': ['Vermont', 'Massachusetts', 'Maine'],
            'Maine': ['New_Hampshire'],
            'Rhode_Island': ['Massachusetts', 'Connecticut'],
            'Connecticut': ['Massachusetts', 'Rhode_Island', 'New_York'],
            'New_Jersey': ['New_York', 'Pennsylvania', 'Delaware'],
            'Pennsylvania': ['New_York', 'New_Jersey', 'Delaware', 'Maryland', 'West_Virginia', 'Ohio'],
            'Delaware': ['New_Jersey', 'Pennsylvania', 'Maryland'],
            'Maryland': ['Delaware', 'Pennsylvania', 'West_Virginia', 'Virginia'],
            
            # Atlantic coast spread
            'Virginia': ['Maryland', 'West_Virginia', 'Kentucky', 'Tennessee', 'North_Carolina'],
            'North_Carolina': ['Virginia', 'Tennessee', 'Georgia', 'South_Carolina'],
            'South_Carolina': ['North_Carolina', 'Georgia'],
            'Georgia': ['North_Carolina', 'South_Carolina', 'Florida', 'Alabama', 'Tennessee'],
            'Florida': ['Georgia', 'Alabama'],
            'Alabama': ['Georgia', 'Florida', 'Mississippi', 'Tennessee'],
            'Tennessee': ['Virginia', 'Kentucky', 'North_Carolina', 'Georgia', 'Alabama', 'Mississippi', 'Arkansas', 'Missouri'],
            'Kentucky': ['Virginia', 'West_Virginia', 'Ohio', 'Indiana', 'Illinois', 'Missouri', 'Tennessee'],
            'West_Virginia': ['Maryland', 'Pennsylvania', 'Ohio', 'Kentucky', 'Virginia'],
            'Ohio': ['Pennsylvania', 'West_Virginia', 'Kentucky', 'Indiana', 'Michigan'],
            'Indiana': ['Ohio', 'Kentucky', 'Illinois', 'Michigan'],
            'Illinois': ['Indiana', 'Kentucky', 'Missouri', 'Iowa', 'Wisconsin'],
            'Michigan': ['Ohio', 'Indiana', 'Wisconsin'],
            'Wisconsin': ['Michigan', 'Illinois', 'Iowa', 'Minnesota'],
            'Minnesota': ['Wisconsin', 'Iowa', 'South_Dakota', 'North_Dakota'],
            'Iowa': ['Illinois', 'Missouri', 'Arkansas', 'Nebraska', 'South_Dakota', 'Minnesota', 'Wisconsin'],
            'Missouri': ['Kentucky', 'Tennessee', 'Arkansas', 'Oklahoma', 'Kansas', 'Nebraska', 'Iowa', 'Illinois'],
            'Arkansas': ['Tennessee', 'Mississippi', 'Louisiana', 'Texas', 'Oklahoma', 'Missouri'],
            'Mississippi': ['Alabama', 'Tennessee', 'Arkansas', 'Louisiana'],
            'Louisiana': ['Mississippi', 'Arkansas', 'Texas'],
            'Texas': ['New_Mexico', 'Oklahoma', 'Arkansas', 'Louisiana'],
            'Oklahoma': ['Colorado', 'New_Mexico', 'Texas', 'Arkansas', 'Missouri', 'Kansas'],
            'Kansas': ['Colorado', 'Oklahoma', 'Missouri', 'Nebraska'],
            'Nebraska': ['Wyoming', 'Colorado', 'Kansas', 'Missouri', 'Iowa', 'South_Dakota'],
            'South_Dakota': ['Wyoming', 'Montana', 'North_Dakota', 'Minnesota', 'Iowa', 'Nebraska'],
            'North_Dakota': ['Montana', 'South_Dakota', 'Minnesota']
        }
    
    def get_patients_by_state(self, state: str, count: int = None) -> List[Dict[str, Any]]:
        """Get patients from a specific state."""
        # Convert full state name to abbreviation for patient lookup
        state_abbrev_map = {
            'California': 'CA', 'Nevada': 'NV', 'Arizona': 'AZ', 'Oregon': 'OR',
            'Utah': 'UT', 'Colorado': 'CO', 'New_Mexico': 'NM', 'Idaho': 'ID',
            'Washington': 'WA', 'Wyoming': 'WY', 'Montana': 'MT', 'Texas': 'TX',
            'New_York': 'NY', 'Massachusetts': 'MA', 'Vermont': 'VT', 'New_Hampshire': 'NH',
            'Maine': 'ME', 'Rhode_Island': 'RI', 'Connecticut': 'CT', 'New_Jersey': 'NJ',
            'Pennsylvania': 'PA', 'Delaware': 'DE', 'Maryland': 'MD', 'Virginia': 'VA',
            'West_Virginia': 'WV', 'North_Carolina': 'NC', 'South_Carolina': 'SC',
            'Georgia': 'GA', 'Florida': 'FL', 'Alabama': 'AL', 'Mississippi': 'MS',
            'Tennessee': 'TN', 'Kentucky': 'KY', 'Ohio': 'OH', 'Indiana': 'IN',
            'Illinois': 'IL', 'Michigan': 'MI', 'Wisconsin': 'WI', 'Minnesota': 'MN',
            'Iowa': 'IA', 'Missouri': 'MO', 'Arkansas': 'AR', 'Louisiana': 'LA',
            'Oklahoma': 'OK', 'Kansas': 'KS', 'Nebraska': 'NE', 'South_Dakota': 'SD',
            'North_Dakota': 'ND'
        }
        
        state_abbrev = state_abbrev_map.get(state, state)
        state_patients = [p for p in self.patient_data if p.get('address', [{}])[0].get('state') == state_abbrev]
        
        if count:
            return random.sample(state_patients, min(count, len(state_patients)))
        return state_patients
    
    def calculate_spread_probability(self, disease: str, from_state: str, to_state: str, day: int) -> float:
        """Calculate probability of disease spreading to adjacent state."""
        base_probability = 0.3  # 30% base chance per day
        
        # Increase probability over time
        time_factor = min(day * 0.1, 0.5)  # Up to 50% increase over 5 days
        
        # Hotspot amplification
        hotspot_factor = 1.0
        if from_state in self.hotspots:
            hotspot_factor = 2.0  # Double spread rate from hotspots
        if to_state in self.hotspots:
            hotspot_factor *= 1.5  # 50% more likely to spread to hotspots
        
        # Disease-specific factors
        disease_factor = 1.0
        if disease == 'zombie':
            disease_factor = 1.5  # Zombies spread faster
        
        return min(base_probability + time_factor, 0.8) * hotspot_factor * disease_factor
    
    def get_infection_count(self, state: str, disease: str, day: int) -> int:
        """Calculate number of new infections for a state on a given day."""
        base_count = random.randint(1, 3)
        
        # Hotspot amplification
        if state in self.hotspots:
            base_count *= random.randint(2, 4)
        
        # Disease progression over time
        if day > 5:
            base_count += random.randint(1, 2)
        if day > 10:
            base_count += random.randint(2, 4)
        
        # Disease-specific factors
        if disease == 'zombie':
            base_count = int(base_count * 1.3)  # Zombies infect more people
        
        return min(base_count, 10)  # Cap at 10 per day per state
    
    def simulate_disease_spread(self, disease: str, day: int) -> List[Tuple[str, int]]:
        """Simulate disease spread for one day."""
        new_infections = []
        
        # Check for spread from currently infected states
        currently_infected = list(self.infected_states[disease])
        
        # Initial seeding
        if day == 0 and disease == 'covid':
            # COVID starts in California and spreads to states bordering California
            self.infected_states[disease].add('California')
            new_infections.append(('California', self.get_infection_count('California', disease, day)))
        elif day == 0 and disease == 'zombie':
            # Zombies start in NY and Boston (Massachusetts), spreads to northeast and Atlantic coast
            self.infected_states[disease].add('New_York')
            self.infected_states[disease].add('Massachusetts')
            new_infections.append(('New_York', self.get_infection_count('New_York', disease, day)))
            new_infections.append(('Massachusetts', self.get_infection_count('Massachusetts', disease, day)))
        
        # Continue infections in already infected states
        for state in currently_infected:
            infection_count = self.get_infection_count(state, disease, day)
            new_infections.append((state, infection_count))
        
        # Spread to adjacent states
        for infected_state in currently_infected:
            adjacent_states = self.state_adjacencies.get(infected_state, [])
            
            for adjacent_state in adjacent_states:
                if adjacent_state not in self.infected_states[disease]:
                    spread_prob = self.calculate_spread_probability(disease, infected_state, adjacent_state, day)
                    
                    if random.random() < spread_prob:
                        self.infected_states[disease].add(adjacent_state)
                        infection_count = self.get_infection_count(adjacent_state, disease, day)
                        new_infections.append((adjacent_state, infection_count))
                        logging.info("🦠 %s spread from %s to %s (Day %d)", disease.upper(), infected_state, adjacent_state, day)
        
        return new_infections
    
    def generate_infections(self, state: str, disease: str, count: int, bearer_token: str) -> List[Dict[str, Any]]:
        """Generate infections for a specific state and disease."""
        patients = self.get_patients_by_state(state, count)
        if not patients:
            logging.warning(f"No patients found for state {state}")
            return []
        
        logging.info(f"Generating {len(patients)} {disease} infections in {state}")
        results = []
        
        for patient in patients:
            try:
                # Extract patient ID from Canvas CSV data
                patient_id = patient.get('id')
                if not patient_id:
                    logging.warning(f"Patient missing ID: {patient}")
                    continue
                
                patient_name = patient.get('name', 'Unknown Patient')
                logging.debug(f"Processing {disease} infection for {patient_name} (ID: {patient_id})")
                
                if disease == 'covid':
                    # Generate COVID test
                    scenario = random.choice(['positive_sequence', 'negative_sequence', 'mixed_results'])
                    responses = self.covid_populator.populate_patient_covid_tests(
                        patient_id, scenario, bearer_token
                    )
                    results.extend(responses)
                
                elif disease == 'zombie':
                    # Generate zombie test
                    scenario = random.choice(['initial_infection', 'bite_spread', 'cure_testing', 'immunity_check'])
                    responses = self.zombie_populator.populate_patient_zombie_tests(
                        patient_id, scenario, bearer_token
                    )
                    results.extend(responses)
                
            except (ValueError, KeyError) as e:
                logging.error("Error generating %s infection for patient in %s: %s", disease, state, e)
                continue
        
        return results
    
    def run_simulation_day(self, day: int, bearer_token: str) -> Dict[str, Any]:
        """Run one day of outbreak simulation."""
        logging.info(f"\n📅 === SIMULATION DAY {day} ===")
        
        day_results = {
            'day': day,
            'covid_infections': [],
            'zombie_infections': [],
            'newly_infected_states': {'covid': [], 'zombie': []},
            'timestamp': datetime.now().isoformat()
        }
        
        # Track newly infected states per day
        covid_states_today = []
        zombie_states_today = []
        
        # Simulate COVID spread
        covid_spread = self.simulate_disease_spread('covid', day)
        for state, count in covid_spread:
            if state not in covid_states_today:
                day_results['newly_infected_states']['covid'].append(state)
                covid_states_today.append(state)
            
            infections = self.generate_infections(state, 'covid', count, bearer_token)
            day_results['covid_infections'].extend(infections)
            
            # Update stats
            self.stats['covid']['total_cases'] += len(infections)
            if state not in self.stats['covid']['by_state']:
                self.stats['covid']['by_state'][state] = 0
            self.stats['covid']['by_state'][state] += len(infections)
        
        # Simulate zombie spread
        zombie_spread = self.simulate_disease_spread('zombie', day)
        for state, count in zombie_spread:
            if state not in zombie_states_today:
                day_results['newly_infected_states']['zombie'].append(state)
                zombie_states_today.append(state)
            
            infections = self.generate_infections(state, 'zombie', count, bearer_token)
            day_results['zombie_infections'].extend(infections)
            
            # Update stats
            self.stats['zombie']['total_cases'] += len(infections)
            if state not in self.stats['zombie']['by_state']:
                self.stats['zombie']['by_state'][state] = 0
            self.stats['zombie']['by_state'][state] += len(infections)
        
        # Log day summary
        covid_new_states = len(day_results['newly_infected_states']['covid'])
        zombie_new_states = len(day_results['newly_infected_states']['zombie'])
        covid_infections = len(day_results['covid_infections'])
        zombie_infections = len(day_results['zombie_infections'])
        
        logging.info("🦠 COVID: %d infections, %d new states", covid_infections, covid_new_states)
        logging.info("🧟 ZOMBIE: %d infections, %d new states", zombie_infections, zombie_new_states)
        logging.info("📊 Total infected states - COVID: %d, ZOMBIE: %d", len(self.infected_states['covid']), len(self.infected_states['zombie']))
        
        return day_results
    
    def print_status(self, day: int):
        """Print current simulation status."""
        print(f"\n📊 === OUTBREAK STATUS - DAY {day} ===")
        print(f"🦠 COVID-19 Outbreak:")
        print(f"   • Infected States: {len(self.infected_states['covid'])}")
        print(f"   • States: {', '.join(sorted(self.infected_states['covid']))}")
        print(f"   • Total Cases: {self.stats['covid']['total_cases']}")
        
        print(f"\n🧟 Zombie Outbreak:")
        print(f"   • Infected States: {len(self.infected_states['zombie'])}")
        print(f"   • States: {', '.join(sorted(self.infected_states['zombie']))}")
        print(f"   • Total Cases: {self.stats['zombie']['total_cases']}")
        
        print(f"\n🔥 Hotspots: {', '.join(self.hotspots)}")
        
        # Show top 5 most infected states for each disease
        if self.stats['covid']['by_state']:
            top_covid = sorted(self.stats['covid']['by_state'].items(), key=lambda x: x[1], reverse=True)[:5]
            print(f"\n📈 Top COVID States: {', '.join([f'{s}({c})' for s, c in top_covid])}")
        
        if self.stats['zombie']['by_state']:
            top_zombie = sorted(self.stats['zombie']['by_state'].items(), key=lambda x: x[1], reverse=True)[:5]
            print(f"📈 Top Zombie States: {', '.join([f'{s}({c})' for s, c in top_zombie])}")
    
    def save_simulation_log(self, results: List[Dict[str, Any]], filename: str = None):
        """Save simulation results to file."""
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'outbreak_simulation_{timestamp}.log'
        
        # Convert datetime objects to ISO strings for JSON serialization
        final_stats = {
            'covid': self.stats['covid'].copy(),
            'zombie': self.stats['zombie'].copy(),
            'simulation_start': self.stats['simulation_start'].isoformat()
        }
        
        log_data = {
            'simulation_metadata': {
                'start_time': self.stats['simulation_start'].isoformat(),
                'end_time': datetime.now().isoformat(),
                'total_days': len(results),
                'hotspots': list(self.hotspots)
            },
            'final_stats': final_stats,
            'daily_results': results
        }
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(log_data, f, indent=2)
        
        logging.info("📝 Simulation log saved to: %s", filename)
        return filename


def main():
    """CLI entry point for outbreak simulation."""
    parser = argparse.ArgumentParser(description='🦠🧟 EpiChain Disease Outbreak Simulation')
    parser.add_argument('--days', type=int, default=7, help='Number of simulation days (default: 7)')
    parser.add_argument('--timer', type=int, default=5, help='Seconds between simulation days (default: 5)')
    parser.add_argument('--bearer-token', help='Bearer token for Canvas API (optional, will auto-fetch if not provided)')
    parser.add_argument('--log-file', help='Log file for simulation output (default: outbreak_simulation.log)')
    parser.add_argument('--save-results', action='store_true', help='Save detailed simulation results to JSON file')
    parser.add_argument('--verbose', '-v', action='store_true', help='Verbose logging to console')
    parser.add_argument('--real-time', action='store_true', help='Show real-time status updates during simulation')
    
    args = parser.parse_args()
    
    # Setup logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    log_format = '%(asctime)s - %(levelname)s - %(message)s'
    
    log_file = args.log_file or 'outbreak_simulation.log'
    logging.basicConfig(
        level=log_level,
        format=log_format,
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler() if args.verbose else logging.NullHandler()
        ]
    )
    
    print("🦠🧟 === EpiChain Disease Outbreak Simulation ===")
    print(f"📅 Simulating {args.days} days with {args.timer} second intervals")
    print(f"📝 Logging to: {log_file}")
    
    try:
        # Initialize simulation
        simulation = OutbreakSimulation()
        
        # Get bearer token
        bearer_token = args.bearer_token
        if not bearer_token:
            try:
                bearer_token = get_canvas_bearer_token()
                print("🔑 Automatically retrieved Canvas API token")
            except Exception as e:
                print(f"❌ Failed to get bearer token: {e}")
                return 1
        
        # Run simulation
        all_results = []
        
        print("\n🚀 Starting outbreak simulation...")
        
        for day in range(args.days):
            # Run simulation day
            day_results = simulation.run_simulation_day(day, bearer_token)
            all_results.append(day_results)
            
            # Show real-time status
            if args.real_time:
                simulation.print_status(day)
            
            # Wait before next day (except last day)
            if day < args.days - 1:
                if args.real_time:
                    print(f"\n⏳ Waiting {args.timer} seconds until Day {day + 1}...")
                time.sleep(args.timer)
        
        # Final summary
        print("\n🏁 === SIMULATION COMPLETE ===")
        simulation.print_status(args.days - 1)
        
        print(f"\n📊 Final Statistics:")
        print(f"   🦠 Total COVID cases: {simulation.stats['covid']['total_cases']}")
        print(f"   🧟 Total Zombie cases: {simulation.stats['zombie']['total_cases']}")
        print(f"   🗺️  COVID spread to {len(simulation.infected_states['covid'])} states")
        print(f"   🗺️  Zombie spread to {len(simulation.infected_states['zombie'])} states")
        
        # Save results if requested
        if args.save_results:
            results_file = simulation.save_simulation_log(all_results)
            print(f"💾 Detailed results saved to: {results_file}")
        
        print(f"\n📝 Full simulation log available at: {log_file}")
        
        return 0
        
    except KeyboardInterrupt:
        print("\n⚠️ Simulation interrupted by user")
        return 1
    except Exception as e:
        print(f"❌ Simulation error: {e}")
        logging.exception("Simulation failed")
        return 1


if __name__ == "__main__":
    exit(main())
