# EpiChain Outbreak Simulation

A realistic disease outbreak simulator that combines COVID-19 and zombie outbreak scenarios with geographic spread patterns across the United States.

## Overview

The outbreak simulation creates realistic disease spread patterns by:

- **COVID-19**: Starts in California and spreads to neighboring states (Nevada, Arizona, Oregon)
- **Zombie Outbreak**: Starts in New York and Boston (Massachusetts), spreading northeast and along the Atlantic coast
- **Hotspots**: New York and San Francisco (California) act as outbreak hotspots with accelerated spread rates
- **Real-time Simulation**: Configurable timer between simulation days for live monitoring

## Features

### Disease Simulation
- 🦠 **COVID-19 Testing**: PCR tests, rapid antigen tests, positive/negative/mixed scenarios
- 🧟 **Zombie Testing**: Virus RNA detection, bite infections, antibody tests, cure effectiveness
- 📊 **Canvas Integration**: Automatically posts test results to Canvas Medical API
- 🗺️ **Geographic Spread**: Realistic state-by-state disease transmission patterns

### Simulation Controls
- ⏱️ **Parametrizable Timer**: Set custom intervals between simulation days (seconds)
- 📅 **Configurable Duration**: Run simulations for any number of days
- 📈 **Real-time Monitoring**: Live status updates during simulation
- 💾 **Data Logging**: Comprehensive logging and result export

## Quick Start

### 1. Run the Demo
```bash
python demo_outbreak.py
```

This runs a 5-day simulation with 3-second intervals and real-time updates.

### 2. Basic Simulation
```bash
python outbreak_simulation.py --days 7 --timer 5
```

### 3. Advanced Options
```bash
python outbreak_simulation.py \
  --days 10 \
  --timer 2 \
  --real-time \
  --save-results \
  --verbose \
  --log-file my_outbreak.log
```

## Command Line Options

| Option | Default | Description |
|--------|---------|-------------|
| `--days` | 7 | Number of simulation days |
| `--timer` | 5 | Seconds between simulation days |
| `--bearer-token` | auto | Canvas API bearer token (auto-fetched if not provided) |
| `--log-file` | `outbreak_simulation.log` | Log file for simulation output |
| `--save-results` | False | Save detailed results to JSON file |
| `--verbose` | False | Verbose logging to console |
| `--real-time` | False | Show real-time status updates |

## Outbreak Patterns

### COVID-19 Spread (Starting in California)
```
Day 0: California
Day 1: → Nevada, Arizona, Oregon
Day 2: → Utah, Colorado, Washington, Idaho
Day 3: → New Mexico, Wyoming, Montana
...
```

### Zombie Outbreak (Starting in NY & Boston)
```
Day 0: New York, Massachusetts
Day 1: → Vermont, Connecticut, New Jersey, Pennsylvania
Day 2: → New Hampshire, Rhode Island, Delaware, Maryland
Day 3: → Maine, Virginia, West Virginia
...
```

### Hotspot Behavior
- **New York**: 2x spread rate, 2-4x more infections per day
- **California**: 2x spread rate, 2-4x more infections per day
- **Adjacent States**: 1.5x more likely to be infected by hotspots

## Disease Testing Scenarios

### COVID-19 Test Types
- **PCR Tests**: LOINC code 94531-1, 4-hour result time
- **Rapid Antigen**: LOINC code 94558-4, 15-minute result time
- **Scenarios**: Positive sequence, negative sequence, mixed results

### Zombie Test Types
- **Virus RNA**: LOINC code 99999-1, 6-hour result time
- **Bite Infection**: LOINC code 99999-3, 2-hour result time  
- **Antibodies**: LOINC code 99999-2, 4-hour result time
- **Cure Effectiveness**: LOINC code 99999-4, 8-hour result time

## File Outputs

### Log Files
- **Main Log**: `outbreak_simulation.log` - All simulation events and API calls
- **Detailed Results**: `outbreak_simulation_YYYYMMDD_HHMMSS.log` - Complete JSON results (with `--save-results`)

### Result Structure
```json
{
  "simulation_metadata": {
    "start_time": "2024-01-15T10:30:00.000Z",
    "end_time": "2024-01-15T10:35:00.000Z",
    "total_days": 5,
    "hotspots": ["New_York", "California"]
  },
  "final_stats": {
    "covid": {
      "total_cases": 127,
      "by_state": {"California": 45, "Nevada": 23, ...}
    },
    "zombie": {
      "total_cases": 89,
      "by_state": {"New_York": 34, "Massachusetts": 21, ...}
    }
  },
  "daily_results": [...]
}
```

## Configuration Requirements

### Environment Setup
Ensure these files exist in the project root:
- `geographic_mapping.json` - State coordinates and addresses
- `states_patients.json` - Patient data by state
- `.env` - Canvas API credentials

### Canvas API Setup
Required environment variables:
```bash
CANVAS_URL=https://your-canvas-instance.canvasmedical.com
CANVAS_CLIENT_ID=your_client_id
CANVAS_CLIENT_SECRET=your_client_secret
```

## Example Usage Scenarios

### 1. Quick 3-Day Test
```bash
python outbreak_simulation.py --days 3 --timer 1 --real-time
```

### 2. Extended 14-Day Pandemic Simulation
```bash
python outbreak_simulation.py --days 14 --timer 10 --save-results --verbose
```

### 3. Rapid Testing (30-second intervals)
```bash
python outbreak_simulation.py --days 5 --timer 0.5 --real-time
```

### 4. Production Monitoring (5-minute intervals)
```bash
python outbreak_simulation.py --days 30 --timer 300 --save-results
```

## Monitoring Output

### Console Output (--real-time)
```
📊 === OUTBREAK STATUS - DAY 3 ===
🦠 COVID-19 Outbreak:
   • Infected States: 6
   • States: Arizona, California, Colorado, Nevada, Oregon, Utah
   • Total Cases: 87

🧟 Zombie Outbreak:
   • Infected States: 8
   • States: Connecticut, Maine, Massachusetts, New_Hampshire, New_Jersey, New_York, Pennsylvania, Vermont
   • Total Cases: 76

🔥 Hotspots: New_York, California
📈 Top COVID States: California(34), Nevada(12), Arizona(11), Oregon(10), Utah(8)
📈 Top Zombie States: New_York(23), Massachusetts(15), Pennsylvania(9), Connecticut(8), New_Jersey(7)
```

### Log Output
```
2024-01-15 10:32:15 - INFO - 🦠 COVID spread from California to Nevada (Day 1)
2024-01-15 10:32:16 - INFO - 🧟 ZOMBIE spread from New_York to Connecticut (Day 1)
2024-01-15 10:32:18 - INFO - 🦠 COVID: 23 infections, 2 new states
2024-01-15 10:32:18 - INFO - 🧟 ZOMBIE: 18 infections, 3 new states
```

## Troubleshooting

### Common Issues

1. **Missing Geographic Data**
   ```
   ERROR - Geographic mapping file not found
   ```
   - Ensure `geographic_mapping.json` exists in project root

2. **No Patient Data**
   ```
   WARNING - No patients found for state California
   ```
   - Verify `states_patients.json` contains patient records with state information

3. **Canvas API Authentication**
   ```
   ERROR - Failed to get bearer token
   ```
   - Check `.env` file has correct Canvas API credentials
   - Verify Canvas instance is accessible

4. **File Permissions**
   ```
   PermissionError: [Errno 13] Permission denied
   ```
   - Ensure write permissions for log file directory
   - Check disk space availability

### Performance Notes

- Each simulation day processes 1-10 infections per active state
- API calls are throttled by Canvas Medical rate limits
- Large simulations (30+ days) may take several minutes
- Memory usage scales with number of infected states and days

## Development

### Code Structure
- `OutbreakSimulation` - Main simulation class
- `CovidTestPopulator` - COVID-19 test generation
- `ZombieOutbreakPopulator` - Zombie test generation
- State adjacency mapping for realistic spread patterns

### Extending the Simulation
- Add new disease types by creating additional populators
- Modify `state_adjacencies` for different geographic patterns
- Adjust spread probabilities in `calculate_spread_probability()`
- Add international spread by extending geographic data

## License

Part of the EpiChain epidemiological monitoring system.
