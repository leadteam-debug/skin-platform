"""Live monitoring of technical pipeline performance"""
import time
import json
from dataclasses import dataclass, asdict
from typing import Dict, List

@dataclass
class MetricPoint:
    timestamp: float
    value: float
    unit: str

class TechnicalMonitor:
    """Track pipeline performance metrics over time"""
    
    def __init__(self):
        self.metrics: Dict[str, List[MetricPoint]] = {}
    
    def record(self, name: str, value: float, unit: str = ""):
        """Record a metric"""
        if name not in self.metrics:
            self.metrics[name] = []
        self.metrics[name].append(MetricPoint(time.time(), value, unit))
    
    def get_stats(self, name: str) -> dict:
        """Get statistics for a metric"""
        if name not in self.metrics:
            return {}
        values = [m.value for m in self.metrics[name]]
        return {
            "min": min(values),
            "max": max(values),
            "mean": sum(values) / len(values),
            "count": len(values),
            "latest": values[-1]
        }
    
    def export(self, filepath: str):
        """Export metrics to JSON for dashboard"""
        data = {name: [asdict(m) for m in points] 
                for name, points in self.metrics.items()}
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
        print(f"📊 Metrics exported to {filepath}")
    
    def generate_html_dashboard(self, filepath: str):
        """Create live HTML dashboard"""
        html = """
        <!DOCTYPE html>
        <html>
        <head><title>SKIN Technical Monitor</title>
        <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
        </head>
        <body>
        <h1>Technical Pipeline Monitor</h1>
        <div id="plot"></div>
        <script>
        fetch('metrics.json')
            .then(r => r.json())
            .then(data => {
                for (var metric in data) {
                    var trace = {
                        x: data[metric].map(p => new Date(p.timestamp * 1000)),
                        y: data[metric].map(p => p.value),
                        mode: 'lines',
                        name: metric
                    };
                    Plotly.newPlot('plot', [trace]);
                }
            });
        </script>
        </body>
        </html>
        """
        with open(filepath, 'w') as f:
            f.write(html)
        print(f"📊 Dashboard created at {filepath}")
