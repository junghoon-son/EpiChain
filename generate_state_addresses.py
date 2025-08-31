#!/usr/bin/env python3
"""
Generate blockchain addresses for US states and international locations.
"""

import secrets
import json

def generate_ethereum_address():
    """Generate a random Ethereum-style address."""
    # Generate 20 random bytes and format as hex address
    random_bytes = secrets.token_bytes(20)
    address = "0x" + random_bytes.hex()
    return address

def generate_state_addresses():
    """Generate addresses for all 50 US states plus international locations."""
    
    # All 50 US states
    us_states = [
        "Alabama", "Alaska", "Arizona", "Arkansas", "California", "Colorado", 
        "Connecticut", "Delaware", "Florida", "Georgia", "Hawaii", "Idaho", 
        "Illinois", "Indiana", "Iowa", "Kansas", "Kentucky", "Louisiana", 
        "Maine", "Maryland", "Massachusetts", "Michigan", "Minnesota", 
        "Mississippi", "Missouri", "Montana", "Nebraska", "Nevada", 
        "New_Hampshire", "New_Jersey", "New_Mexico", "New_York", 
        "North_Carolina", "North_Dakota", "Ohio", "Oklahoma", "Oregon", 
        "Pennsylvania", "Rhode_Island", "South_Carolina", "South_Dakota", 
        "Tennessee", "Texas", "Utah", "Vermont", "Virginia", "Washington", 
        "West_Virginia", "Wisconsin", "Wyoming"
    ]
    
    # International locations
    international = [
        "Canada", "Mexico", "United_Kingdom", "France", "Germany", 
        "Italy", "Spain", "Japan", "South_Korea", "Australia"
    ]
    
    # Generate addresses for each location
    addresses = {}
    
    print("🌍 Generating addresses for US states...")
    for state in us_states:
        covid_positive = generate_ethereum_address()
        covid_negative = generate_ethereum_address()
        zombie_detected = generate_ethereum_address()
        
        addresses[state] = {
            "covid_positive": covid_positive,
            "covid_negative": covid_negative, 
            "zombie_detected": zombie_detected
        }
        
        print(f"✅ {state}: {covid_positive[:10]}... (COVID+), {zombie_detected[:10]}... (Zombie)")
    
    print(f"\n🌎 Generating addresses for international locations...")
    for country in international:
        covid_positive = generate_ethereum_address()
        covid_negative = generate_ethereum_address()
        zombie_detected = generate_ethereum_address()
        
        addresses[country] = {
            "covid_positive": covid_positive,
            "covid_negative": covid_negative,
            "zombie_detected": zombie_detected
        }
        
        print(f"✅ {country}: {covid_positive[:10]}... (COVID+), {zombie_detected[:10]}... (Zombie)")
    
    return addresses

def save_addresses_to_config_format(addresses):
    """Format addresses for the config.py file."""
    
    print(f"\n📝 Generating config.py format...")
    
    config_text = '''    # Geographic addresses organized by location
    DEFAULT_ADDRESSES = {
        "infectious_disease": {
            # Original addresses
            "covid_positive": "0x0A51daAdb4bB621Ffc1A3EBD962E7c4C60A43b32",
            "covid_negative": "0xe1423AB0f0c22E0986708bEf9a8Af9f403d33672",
            "flu_positive": "0x651aeD774dFeC2455283e6D85f4B783bDeF58C11",
            "strep_positive": "0xEfaacec157D7D189F73FB3F283cb5f4B16C32145",
        },
        "metabolic": {
            "a1c_high": "0x7c0C6a72CC08933Cf23961e05cDF7697df0Bd172",
        },
        "zombie": {
            "zombie_detected": "0x1234567890123456789012345678901234567890",
            "zombie_bite": "0x2345678901234567890123456789012345678901",
            "zombie_cure": "0x3456789012345678901234567890123456789012",
        },'''
    
    # Add US states
    config_text += '\n        # US States\n'
    us_states = [k for k in addresses.keys() if k not in ["Canada", "Mexico", "United_Kingdom", "France", "Germany", "Italy", "Spain", "Japan", "South_Korea", "Australia"]]
    
    for state in us_states:
        state_key = state.lower().replace(' ', '_').replace('-', '_')
        config_text += f'        "{state_key}_covid_positive": "{addresses[state]["covid_positive"]}",\n'
        config_text += f'        "{state_key}_covid_negative": "{addresses[state]["covid_negative"]}",\n'
        config_text += f'        "{state_key}_zombie_detected": "{addresses[state]["zombie_detected"]}",\n'
    
    # Add international
    config_text += '\n        # International\n'
    international = ["Canada", "Mexico", "United_Kingdom", "France", "Germany", "Italy", "Spain", "Japan", "South_Korea", "Australia"]
    
    for country in international:
        if country in addresses:
            country_key = country.lower().replace(' ', '_').replace('-', '_')
            config_text += f'        "{country_key}_covid_positive": "{addresses[country]["covid_positive"]}",\n'
            config_text += f'        "{country_key}_covid_negative": "{addresses[country]["covid_negative"]}",\n'
            config_text += f'        "{country_key}_zombie_detected": "{addresses[country]["zombie_detected"]}",\n'
    
    config_text += '    }'
    
    return config_text

def save_geographic_mapping(addresses):
    """Save geographic mapping for the monitor dashboard."""
    
    # US state coordinates (approximate centers)
    state_coords = {
        "Alabama": {"lat": 32.806671, "lng": -86.791130, "abbr": "AL"},
        "Alaska": {"lat": 61.370716, "lng": -152.404419, "abbr": "AK"},
        "Arizona": {"lat": 33.729759, "lng": -111.431221, "abbr": "AZ"},
        "Arkansas": {"lat": 34.969704, "lng": -92.373123, "abbr": "AR"},
        "California": {"lat": 36.116203, "lng": -119.681564, "abbr": "CA"},
        "Colorado": {"lat": 39.059811, "lng": -105.311104, "abbr": "CO"},
        "Connecticut": {"lat": 41.597782, "lng": -72.755371, "abbr": "CT"},
        "Delaware": {"lat": 39.318523, "lng": -75.507141, "abbr": "DE"},
        "Florida": {"lat": 27.766279, "lng": -81.686783, "abbr": "FL"},
        "Georgia": {"lat": 33.040619, "lng": -83.643074, "abbr": "GA"},
        "Hawaii": {"lat": 21.094318, "lng": -157.498337, "abbr": "HI"},
        "Idaho": {"lat": 44.240459, "lng": -114.478828, "abbr": "ID"},
        "Illinois": {"lat": 40.349457, "lng": -88.986137, "abbr": "IL"},
        "Indiana": {"lat": 39.849426, "lng": -86.258278, "abbr": "IN"},
        "Iowa": {"lat": 42.011539, "lng": -93.210526, "abbr": "IA"},
        "Kansas": {"lat": 38.526600, "lng": -96.726486, "abbr": "KS"},
        "Kentucky": {"lat": 37.668140, "lng": -84.670067, "abbr": "KY"},
        "Louisiana": {"lat": 31.169546, "lng": -91.867805, "abbr": "LA"},
        "Maine": {"lat": 44.693947, "lng": -69.381927, "abbr": "ME"},
        "Maryland": {"lat": 39.063946, "lng": -76.802101, "abbr": "MD"},
        "Massachusetts": {"lat": 42.230171, "lng": -71.530106, "abbr": "MA"},
        "Michigan": {"lat": 43.326618, "lng": -84.536095, "abbr": "MI"},
        "Minnesota": {"lat": 45.694454, "lng": -93.900192, "abbr": "MN"},
        "Mississippi": {"lat": 32.741646, "lng": -89.678696, "abbr": "MS"},
        "Missouri": {"lat": 38.572954, "lng": -92.189283, "abbr": "MO"},
        "Montana": {"lat": 47.052952, "lng": -110.454353, "abbr": "MT"},
        "Nebraska": {"lat": 41.125370, "lng": -98.268082, "abbr": "NE"},
        "Nevada": {"lat": 38.313515, "lng": -117.055374, "abbr": "NV"},
        "New_Hampshire": {"lat": 43.452492, "lng": -71.563896, "abbr": "NH"},
        "New_Jersey": {"lat": 40.298904, "lng": -74.521011, "abbr": "NJ"},
        "New_Mexico": {"lat": 34.840515, "lng": -106.248482, "abbr": "NM"},
        "New_York": {"lat": 42.165726, "lng": -74.948051, "abbr": "NY"},
        "North_Carolina": {"lat": 35.630066, "lng": -79.806419, "abbr": "NC"},
        "North_Dakota": {"lat": 47.528912, "lng": -99.784012, "abbr": "ND"},
        "Ohio": {"lat": 40.388783, "lng": -82.764915, "abbr": "OH"},
        "Oklahoma": {"lat": 35.565342, "lng": -96.928917, "abbr": "OK"},
        "Oregon": {"lat": 44.931109, "lng": -123.029159, "abbr": "OR"},
        "Pennsylvania": {"lat": 40.590752, "lng": -77.209755, "abbr": "PA"},
        "Rhode_Island": {"lat": 41.680893, "lng": -71.511780, "abbr": "RI"},
        "South_Carolina": {"lat": 33.856892, "lng": -80.945007, "abbr": "SC"},
        "South_Dakota": {"lat": 44.299782, "lng": -99.438828, "abbr": "SD"},
        "Tennessee": {"lat": 35.747845, "lng": -86.692345, "abbr": "TN"},
        "Texas": {"lat": 31.054487, "lng": -97.563461, "abbr": "TX"},
        "Utah": {"lat": 40.150032, "lng": -111.862434, "abbr": "UT"},
        "Vermont": {"lat": 44.045876, "lng": -72.710686, "abbr": "VT"},
        "Virginia": {"lat": 37.769337, "lng": -78.169968, "abbr": "VA"},
        "Washington": {"lat": 47.400902, "lng": -121.490494, "abbr": "WA"},
        "West_Virginia": {"lat": 38.491226, "lng": -80.954570, "abbr": "WV"},
        "Wisconsin": {"lat": 44.268543, "lng": -89.616508, "abbr": "WI"},
        "Wyoming": {"lat": 42.755966, "lng": -107.302490, "abbr": "WY"}
    }
    
    # Create geographic mapping
    geographic_data = {
        "states": {},
        "international": {},
        "coordinates": state_coords
    }
    
    # Map addresses to states
    for state, coords in state_coords.items():
        if state in addresses:
            geographic_data["states"][state] = {
                "addresses": addresses[state],
                "coordinates": coords,
                "name": state.replace('_', ' '),
                "type": "state"
            }
    
    # Map international locations
    international_coords = {
        "Canada": {"lat": 56.130366, "lng": -106.346771},
        "Mexico": {"lat": 23.634501, "lng": -102.552784},
        "United_Kingdom": {"lat": 55.378051, "lng": -3.435973},
        "France": {"lat": 46.227638, "lng": 2.213749},
        "Germany": {"lat": 51.165691, "lng": 10.451526},
        "Italy": {"lat": 41.871940, "lng": 12.567380},
        "Spain": {"lat": 40.463667, "lng": -3.749220},
        "Japan": {"lat": 36.204824, "lng": 138.252924},
        "South_Korea": {"lat": 35.907757, "lng": 127.766922},
        "Australia": {"lat": -25.274398, "lng": 133.775136}
    }
    
    for country, coords in international_coords.items():
        if country in addresses:
            geographic_data["international"][country] = {
                "addresses": addresses[country],
                "coordinates": coords,
                "name": country.replace('_', ' '),
                "type": "country"
            }
    
    # Save to JSON file
    with open('geographic_mapping.json', 'w') as f:
        json.dump(geographic_data, f, indent=2)
    
    print(f"✅ Saved geographic mapping to geographic_mapping.json")
    return geographic_data

def main():
    """Generate all addresses and mappings."""
    print("🌍 Generating 60+ blockchain addresses for geographic monitoring...")
    print("=" * 60)
    
    # Generate addresses
    addresses = generate_state_addresses()
    
    # Save config format
    config_text = save_addresses_to_config_format(addresses)
    
    with open('state_addresses_config.txt', 'w') as f:
        f.write(config_text)
    
    print(f"\n✅ Saved config format to state_addresses_config.txt")
    
    # Save geographic mapping
    geographic_data = save_geographic_mapping(addresses)
    
    # Save raw addresses
    with open('all_addresses.json', 'w') as f:
        json.dump(addresses, f, indent=2)
    
    print(f"✅ Saved raw addresses to all_addresses.json")
    
    # Summary
    total_addresses = sum(len(addr_dict) for addr_dict in addresses.values())
    print(f"\n📊 Summary:")
    print(f"   • Generated {len(addresses)} locations")
    print(f"   • Total addresses: {total_addresses}")
    print(f"   • US States: {len([k for k in addresses.keys() if k not in ['Canada', 'Mexico', 'United_Kingdom', 'France', 'Germany', 'Italy', 'Spain', 'Japan', 'South_Korea', 'Australia']])}")
    print(f"   • International: 10")
    print(f"\n🗺️ Ready for geographic disease monitoring!")

if __name__ == "__main__":
    main()
