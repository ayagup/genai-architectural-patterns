"""
Pattern 101: Sensor Agent Pattern

Specialized agent that monitors and collects data from various sources (APIs, files, sensors).
Uses LangChain for processing sensor data and LangGraph for sensor orchestration.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, Any, List, Optional, Callable
from enum import Enum
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
import time


class SensorType(Enum):
    """Types of sensors."""
    TEMPERATURE = "temperature"
    HUMIDITY = "humidity"
    PRESSURE = "pressure"
    MOTION = "motion"
    LIGHT = "light"
    API = "api"
    FILE = "file"
    DATABASE = "database"


@dataclass
class SensorReading:
    """Represents a sensor reading."""
    sensor_id: str
    sensor_type: SensorType
    value: Any
    unit: str
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)
    

@dataclass
class SensorAlert:
    """Alert triggered by sensor threshold violation."""
    sensor_id: str
    reading: SensorReading
    threshold_type: str  # "above", "below", "equal"
    threshold_value: float
    severity: str  # "low", "medium", "high", "critical"
    message: str
    timestamp: datetime = field(default_factory=datetime.now)


class SensorAgent:
    """Agent that monitors a specific sensor and generates alerts."""
    
    def __init__(
        self,
        sensor_id: str,
        sensor_type: SensorType,
        read_function: Callable[[], Any],
        unit: str = "",
        model_name: str = "gpt-4"
    ):
        self.sensor_id = sensor_id
        self.sensor_type = sensor_type
        self.read_function = read_function
        self.unit = unit
        self.llm = ChatOpenAI(model=model_name, temperature=0.3)
        
        self.readings: List[SensorReading] = []
        self.alerts: List[SensorAlert] = []
        self.thresholds: Dict[str, float] = {}
        
    def read_sensor(self) -> SensorReading:
        """Read from the sensor and create a reading."""
        value = self.read_function()
        reading = SensorReading(
            sensor_id=self.sensor_id,
            sensor_type=self.sensor_type,
            value=value,
            unit=self.unit
        )
        self.readings.append(reading)
        self._check_thresholds(reading)
        return reading
    
    def set_threshold(self, threshold_type: str, value: float):
        """Set a threshold for alerts."""
        self.thresholds[threshold_type] = value
    
    def _check_thresholds(self, reading: SensorReading):
        """Check if reading violates any thresholds."""
        value = float(reading.value)
        
        if "above" in self.thresholds and value > self.thresholds["above"]:
            self._create_alert(reading, "above", self.thresholds["above"])
        
        if "below" in self.thresholds and value < self.thresholds["below"]:
            self._create_alert(reading, "below", self.thresholds["below"])
    
    def _create_alert(self, reading: SensorReading, threshold_type: str, threshold_value: float):
        """Create an alert for threshold violation."""
        # Use LLM to determine severity and generate message
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a sensor monitoring system. Analyze the sensor reading and threshold violation."),
            ("human", """Sensor: {sensor_id} ({sensor_type})
Reading: {value} {unit}
Threshold: {threshold_type} {threshold_value}
Recent history: {history}

Determine:
1. Severity level (low/medium/high/critical)
2. Alert message (concise, actionable)

Format: SEVERITY|Message""")
        ])
        
        history = [f"{r.value}{r.unit}" for r in self.readings[-5:]]
        
        chain = prompt | self.llm
        response = chain.invoke({
            "sensor_id": self.sensor_id,
            "sensor_type": self.sensor_type.value,
            "value": reading.value,
            "unit": self.unit,
            "threshold_type": threshold_type,
            "threshold_value": threshold_value,
            "history": ", ".join(history)
        })
        
        # Parse response
        parts = str(response.content).split("|", 1)
        severity = parts[0].strip().lower()
        message = parts[1].strip() if len(parts) > 1 else "Threshold violation detected"
        
        alert = SensorAlert(
            sensor_id=self.sensor_id,
            reading=reading,
            threshold_type=threshold_type,
            threshold_value=threshold_value,
            severity=severity,
            message=message
        )
        self.alerts.append(alert)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics about sensor readings."""
        if not self.readings:
            return {"count": 0}
        
        values = [float(r.value) for r in self.readings]
        return {
            "sensor_id": self.sensor_id,
            "sensor_type": self.sensor_type.value,
            "count": len(self.readings),
            "min": min(values),
            "max": max(values),
            "avg": sum(values) / len(values),
            "latest": values[-1],
            "alerts": len(self.alerts)
        }


class SensorAgentPattern:
    """
    Coordinates multiple sensor agents for comprehensive monitoring.
    Implements sensor fusion and multi-sensor analysis.
    """
    
    def __init__(self, model_name: str = "gpt-4"):
        self.llm = ChatOpenAI(model=model_name, temperature=0.5)
        self.sensors: Dict[str, SensorAgent] = {}
        self.monitoring_active = False
        
    def register_sensor(self, sensor: SensorAgent):
        """Register a sensor agent."""
        self.sensors[sensor.sensor_id] = sensor
        
    def read_all_sensors(self) -> Dict[str, SensorReading]:
        """Read from all registered sensors."""
        readings = {}
        for sensor_id, sensor in self.sensors.items():
            readings[sensor_id] = sensor.read_sensor()
        return readings
    
    def get_all_alerts(self) -> List[SensorAlert]:
        """Get all alerts from all sensors."""
        alerts = []
        for sensor in self.sensors.values():
            alerts.extend(sensor.alerts)
        return sorted(alerts, key=lambda a: a.timestamp, reverse=True)
    
    def analyze_environment(self) -> str:
        """Analyze overall environment based on all sensors."""
        stats = {sid: s.get_statistics() for sid, s in self.sensors.items()}
        alerts = self.get_all_alerts()
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are an environmental monitoring AI. Analyze sensor data and provide insights."),
            ("human", """Sensor Statistics:
{stats}

Recent Alerts:
{alerts}

Provide:
1. Overall environmental status
2. Any concerning patterns
3. Recommendations for action""")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({
            "stats": "\n".join([f"{k}: {v}" for k, v in stats.items()]),
            "alerts": "\n".join([f"- {a.severity.upper()}: {a.message}" for a in alerts[:5]])
        })
        
        return str(response.content)
    
    def monitor_continuous(self, duration_seconds: int, interval_seconds: int = 1):
        """Continuously monitor sensors for specified duration."""
        self.monitoring_active = True
        start_time = time.time()
        
        print(f"Starting continuous monitoring for {duration_seconds} seconds...")
        
        while self.monitoring_active and (time.time() - start_time) < duration_seconds:
            readings = self.read_all_sensors()
            
            # Check for alerts
            new_alerts = self.get_all_alerts()
            if new_alerts and new_alerts[0].timestamp.timestamp() > (time.time() - interval_seconds):
                print(f"⚠️  ALERT: {new_alerts[0].message}")
            
            time.sleep(interval_seconds)
        
        print("Monitoring stopped.")
    
    def stop_monitoring(self):
        """Stop continuous monitoring."""
        self.monitoring_active = False


def main():
    """Example usage of Sensor Agent Pattern."""
    print("=" * 80)
    print("Sensor Agent Pattern - Environmental Monitoring Demo")
    print("=" * 80)
    
    # Create sensor pattern
    pattern = SensorAgentPattern()
    
    # Simulate sensor functions
    import random
    
    temp_base = 22.0
    humid_base = 60.0
    
    def read_temperature():
        return round(temp_base + random.uniform(-2, 5), 1)
    
    def read_humidity():
        return round(humid_base + random.uniform(-10, 15), 1)
    
    def read_light():
        return random.randint(100, 1000)
    
    # Create sensor agents
    temp_sensor = SensorAgent(
        sensor_id="temp-001",
        sensor_type=SensorType.TEMPERATURE,
        read_function=read_temperature,
        unit="°C"
    )
    temp_sensor.set_threshold("above", 25.0)
    temp_sensor.set_threshold("below", 18.0)
    
    humid_sensor = SensorAgent(
        sensor_id="humid-001",
        sensor_type=SensorType.HUMIDITY,
        read_function=read_humidity,
        unit="%"
    )
    humid_sensor.set_threshold("above", 70.0)
    humid_sensor.set_threshold("below", 40.0)
    
    light_sensor = SensorAgent(
        sensor_id="light-001",
        sensor_type=SensorType.LIGHT,
        read_function=read_light,
        unit="lux"
    )
    light_sensor.set_threshold("below", 200)
    
    # Register sensors
    pattern.register_sensor(temp_sensor)
    pattern.register_sensor(humid_sensor)
    pattern.register_sensor(light_sensor)
    
    # Read sensors multiple times
    print("\n📊 Reading sensors (10 samples)...")
    for i in range(10):
        readings = pattern.read_all_sensors()
        print(f"\nSample {i+1}:")
        for sensor_id, reading in readings.items():
            print(f"  {sensor_id}: {reading.value}{reading.unit}")
        time.sleep(0.1)
    
    # Show statistics
    print("\n" + "=" * 80)
    print("📈 Sensor Statistics")
    print("=" * 80)
    for sensor_id, sensor in pattern.sensors.items():
        stats = sensor.get_statistics()
        print(f"\n{sensor_id}:")
        for key, value in stats.items():
            print(f"  {key}: {value}")
    
    # Show alerts
    print("\n" + "=" * 80)
    print("⚠️  Alerts")
    print("=" * 80)
    alerts = pattern.get_all_alerts()
    if alerts:
        for alert in alerts[:10]:
            print(f"\n[{alert.severity.upper()}] {alert.sensor_id}")
            print(f"  Value: {alert.reading.value}{alert.reading.unit}")
            print(f"  Threshold: {alert.threshold_type} {alert.threshold_value}")
            print(f"  Message: {alert.message}")
    else:
        print("No alerts generated.")
    
    # Environment analysis
    print("\n" + "=" * 80)
    print("🌍 Environment Analysis")
    print("=" * 80)
    analysis = pattern.analyze_environment()
    print(analysis)


if __name__ == "__main__":
    main()
