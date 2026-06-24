from .agent_framework import CoordinatorAgent, AgentMessage, PRIORITY_VALUES
from .specialized_agents import ResearchAgent, CreativeAgent, TechnicalAgent
import time

class AgentSystem:
    def __init__(self):
        self.agents: dict = {}
        self.coordinator = CoordinatorAgent()
        self.system_stop = False

    def register_agent(self, agent_id: str, agent_type: str, 
                       capabilities: list):
        self.coordinator.register_agent(
            agent_id, agent_type, capabilities)
        self.agents[agent_id] = {
            'type': agent_type,
            'capabilities': capabilities
        }

    def start_system(self):
        print("Starting multi-agent system...")
        
        # Register agents with coordinator
        self.register_agent(
            "research-1", "ResearchAgent", 
            ["research", "analysis", "data_finding"])
        
        self.register_agent(
            "creative-1", "CreativeAgent", 
            ["creative","writing","design","generation"])
            
        self.register_agent(
            "technical-1", "TechnicalAgent",
            ["technical","debugging","coding","optimization"])

    def submit_task(self, task_definition: dict) -> str:
        print(f"Submitting task: {task_definition}")
        return self.coordinator.submit_task(task_definition)

    def shutdown(self):
        self.system_stop = True
        print("Shutting down multi-agent system...")

    def run_test_cycle(self): 
        """Demonstrate system capabilities"""
        
        # Submit different task types
        tasks = [
            {
                "title": "Research Task", 
                "description": "Research market trends for AI agents",
                "type": "research", 
                "sub_type": "market",
                "priority": "medium" 
            },
            {
                "title": "Creative Task", 
                "description": "Generate creative writing prompt results",
                "type": "creative", 
                "sub_type": "writing", 
                "priority": "low"
            },
            {
                "title": "Technical Task",
                "description": "Debug and optimize existing codebase",
                "type": "technical",
                "sub_type": "optimization",
                "priority": "high"
            }
        ]
        
        task_ids = [self.submit_task(task) for task in tasks]
        
        return task_ids

def main():
    system = AgentSystem()
    system.start_system()
    
    try:
        print("Running test cycle...")
        task_ids = system.run_test_cycle()
        print(f"Submitted tasks: {task_ids}")
        
        # Simulate running system
        print("Agents working on tasks...")
        time.sleep(5.0)
        
        print("Multi-agent system operational!")
        
    except KeyboardInterrupt:
        system.shutdown()

if __name__ == "__main__":
    main()