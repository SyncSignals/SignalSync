from datetime import datetime
from typing import Optional

class TradeSignal:
    """
    In-memory model for trade signals
    """
    def __init__(self, pair, trade_type, stop_loss, take_profit_1, take_profit_2, take_profit_3):
        self.id = self._generate_id()
        self.pair = pair.upper()
        self.trade_type = trade_type.upper()
        self.stop_loss = stop_loss
        self.take_profit_1 = take_profit_1
        self.take_profit_2 = take_profit_2
        self.take_profit_3 = take_profit_3
        self.created_at = datetime.now()
        self.monitoring_active = False
        self.tp1_hit = False
        self.tp2_hit = False
        self.tp3_hit = False
        self.sl_hit = False
        self.telegram_message_id: Optional[int] = None  # Store original post ID for threading
    
    def _generate_id(self):
        """Generate a simple incremental ID"""
        from app import trade_signals
        return len(trade_signals) + 1
    
    def to_dict(self):
        """Convert to dictionary for easy templating"""
        return {
            'id': self.id,
            'pair': self.pair,
            'trade_type': self.trade_type,
            'stop_loss': self.stop_loss,
            'take_profit_1': self.take_profit_1,
            'take_profit_2': self.take_profit_2,
            'take_profit_3': self.take_profit_3,
            'created_at': self.created_at,
            'monitoring_active': self.monitoring_active,
            'tp1_hit': self.tp1_hit,
            'tp2_hit': self.tp2_hit,
            'tp3_hit': self.tp3_hit,
            'sl_hit': self.sl_hit,
            'telegram_message_id': self.telegram_message_id
        }
    
    def format_signal(self):
        """Format signal similar to Telegram bot output"""
        trade_emoji = '🟢' if self.trade_type == 'BUY' else '🔴'
        return {
            'title': f'📊 New Trade Alert! {trade_emoji}',
            'pair': f'📈 Pair: {self.pair}',
            'trade_type': f'{trade_emoji} Type: {self.trade_type}',
            'stop_loss': f'🛑 Stop Loss: {self.stop_loss}',
            'take_profit_1': f'✅ Take Profit 1: {self.take_profit_1}',
            'take_profit_2': f'✅ Take Profit 2: {self.take_profit_2}',
            'take_profit_3': f'✅ Take Profit 3: {self.take_profit_3}',
            'timestamp': self.created_at.strftime('%Y-%m-%d %H:%M:%S')
        }
