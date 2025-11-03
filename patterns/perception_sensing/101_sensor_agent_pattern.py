"""
Pattern 101: Sensor Agent Pattern

Agents that perceive and collect data from environment through sensors.
Processes raw sensor data into meaningful information.
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import random
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


class SensorType(Enum):
    """Types of sensors."""
    TEMPERATURE = "temperature"
    HUMIDITY = "humidity"
    PRESSURE = "pressure"
    LIGHT = "light"
    MOTION = "motion"
    PROXIMITY = "proximity"
    TEXT = "text"
    IMAGE = "image"


@dataclass
class SensorReading:
    """Single sensor reading."""
    sensor_id: str
    sensor_type: SensorType
    value: Any
    unit: str
    timestamp: datetime = field(default_factory=datetime.now)
    confidence: float = 1.0


@dataclass
class SensorData:
    """Processed sensor data."""
    readings: List[SensorReading]
    analysis: str
    anomalies: List[str] = field(default_factory=list)


class Sensor:
    """Individual sensor component."""
    
    def __init__(self, sensor_id: str, sensor_type: SensorType, unit: str):
        self.sensor_id = sensor_id
        self.sensor_type = sensor_type
        self.unit = unit
        self.readings: List[SensorReading] = []
    
    def read(self) -> SensorReading:
        """Simulate sensor reading."""
        # Simulate different sensor types
        if self.sensor_type == SensorType.TEMPERATURE:
            value = round(random.uniform(18, 28), 1)
        elif self.sensor_type == SensorType.HUMIDITY:
            value = round(random.uniform(30, 70), 1)
        elif self.sensor_type == SensorType.LIGHT:
            value = round(random.uniform(100, 1000), 0)
        elif self.sensor_type == SensorType.MOTION:
            value = random.choice([True, False])
        else:
            value = round(random.uniform(0, 100), 2)
        
        reading = SensorReading(
            sensor_id=self.sensor_id,
            sensor_type=self.sensor_type,
            value=value,
            unit=self.unit
        )
        self.readings.append(reading)
        return reading


class SensorAgent:
    """Agent that manages and processes sensors."""
    
    def __init__(self, name: str, model_name: str = "gpt-4"):
        self.name = name
        self.llm = ChatOpenAI(model=model_name, temperature=0.3)
        self.sensors: Dict[str, Sensor] = {}
    
    def add_sensor(self, sensor: Sensor):
        """Add a sensor to the agent."""
        self.sensors[sensor.sensor_id] = sensor
        print(f"Sensor added: {sensor.sensor_id} ({sensor.sensor_type.value})")
    
    def read_all_sensors(self) -> List[SensorReading]:
        """Read all sensors."""
        return [sensor.read() for sensor in self.sensors.values()]
    
    def analyze_readings(self, readings: List[SensorReading]) -> str:
        """Analyze sensor readings using LLM."""
        readings_text = "\n".join([
            f"- {r.sensor_id} ({r.sensor_type.value}): {r.value} {r.unit}"
            for r in readings
        ])
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a sensor data analyst. Analyze the sensor readings and provide insights."),
            ("human", "Sensor Readings:\n{readings}\n\nProvide analysis:")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({"readings": readings_text})
        return str(response.content)
    
    def detect_anomalies(self, readings: List[SensorReading]) -> List[str]:
        """Detect anomalies in sensor data."""
        anomalies = []
        
        for reading in readings:
            if reading.sensor_type == SensorType.TEMPERATURE:
                if reading.value < 15 or reading.value > 30:
                    anomalies.append(f"Temperature out of range: {reading.value}°C")
            elif reading.sensor_type == SensorType.HUMIDITY:
                if reading.value < 20 or reading.value > 80:
                    anomalies.append(f"Humidity out of range: {reading.value}%")
        
        return anomalies


class SensorAgentPattern:
    """
    Sensor Agent Pattern - Multi-sensor perception system.
    """
    
    def __init__(self, model_name: str = "gpt-4"):
        self.model_name = model_name
        self.agents: Dict[str, SensorAgent] = {}
    
    def create_agent(self, name: str) -> SensorAgent:
        """Create a sensor agent."""
        agent = SensorAgent(name, self.model_name)
        self.agents[name] = agent
        return agent
    
    def run(self, agent_name: str) -> Dict[str, Any]:
        """Execute sensor reading and analysis."""
        if agent_name not in self.agents:
            return {"error": f"Agent {agent_name} not found"}
        
        agent = self.agents[agent_name]
        
        # Read all sensors
        readings = agent.read_all_sensors()
        
        # Analyze readings
        analysis = agent.analyze_readings(readings)
        
        # Detect anomalies
        anomalies = agent.detect_anomalies(readings)
        
        return {
            "agent": agent_name,
            "readings": [
                {
                    "sensor": r.sensor_id,
                    "type": r.sensor_type.value,
                    "value": r.value,
                    "unit": r.unit,
                    "timestamp": r.timestamp.isoformat()
                }
                for r in readings
            ],
            "analysis": analysis,
            "anomalies": anomalies,
            "total_sensors": len(agent.sensors)
        }


# Example usage
if __name__ == "__main__":
    # Create pattern
    pattern = SensorAgentPattern()
    
    # Create agent
    agent = pattern.create_agent("EnvironmentMonitor")
    
    # Add sensors
    agent.add_sensor(Sensor("temp_001", SensorType.TEMPERATURE, "°C"))
    agent.add_sensor(Sensor("humid_001", SensorType.HUMIDITY, "%"))
    agent.add_sensor(Sensor("light_001", SensorType.LIGHT, "lux"))
    agent.add_sensor(Sensor("motion_001", SensorType.MOTION, "boolean"))
    
    print("\n=== Sensor Agent Pattern Demo ===\n")
    
    # Run multiple cycles
    for i in range(3):
        print(f"--- Reading Cycle {i+1} ---")
        result = pattern.run("EnvironmentMonitor")
        
        print(f"\nSensor Readings:")
        for reading in result['readings']:
            print(f"  {reading['sensor']}: {reading['value']} {reading['unit']}")
        
        print(f"\nAnalysis:\n{result['analysis'][:200]}...")
        
        if result['anomalies']:
            print(f"\n⚠ Anomalies Detected:")
            for anomaly in result['anomalies']:
                print(f"  - {anomaly}")
        else:
            print("\n✓ No anomalies detected")
        
        print("\n")
