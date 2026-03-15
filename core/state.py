import json
import os
from datetime import datetime
from typing import Dict, List, Optional

class StateManager:
    def __init__(self, state_file: str):
        self.state_file = state_file
        self.state = self.load()
    
    def load(self) -> Dict:
        if os.path.exists(self.state_file):
            try:
                with open(self.state_file, 'r') as f:
                    return json.load(f)
            except:
                pass
        return {'positions': [], 'total_pnl': 0, 'trades': [], 'last_heartbeat': None}
    
    def save(self):
        with open(self.state_file, 'w') as f:
            json.dump(self.state, f, indent=2, default=str)
    
    def update_position(self, pos: Dict):
        self.state['positions'].append(pos)
        self.save()
    
    def remove_position(self, pos_id: str):
        self.state['positions'] = [p for p in self.state['positions'] if p['id'] != pos_id]
        self.save()
    
    def add_trade(self, trade: Dict):
        self.state['trades'].append(trade)
        self.save()
    
    def set_heartbeat(self):
        self.state['last_heartbeat'] = datetime.now().isoformat()
        self.save()
    
    def get_status(self) -> Dict:
        return self.state
