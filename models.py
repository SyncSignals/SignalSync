from datetime import datetime

class TradeSignal:
    """
    In-memory model for trade signals
    """
    def __init__(self, pair, entry_price, stop_loss, take_profit):
        self.id = self._generate_id()
        self.pair = pair.upper()
        self.entry_price = entry_price
        self.stop_loss = stop_loss
        self.take_profit = take_profit
        self.created_at = datetime.now()
    
    def _generate_id(self):
        """Generate a simple incremental ID"""
        from app import trade_signals
        return len(trade_signals) + 1
    
    def to_dict(self):
        """Convert to dictionary for easy templating"""
        return {
            'id': self.id,
            'pair': self.pair,
            'entry_price': self.entry_price,
            'stop_loss': self.stop_loss,
            'take_profit': self.take_profit,
            'created_at': self.created_at
        }
    
    def format_signal(self):
        """Format signal similar to Telegram bot output"""
        return {
            'title': '📊 New Trade Alert!',
            'pair': f'📈 Pair: {self.pair}',
            'entry': f'🎯 Entry: {self.entry_price}',
            'stop_loss': f'🛑 Stop Loss: {self.stop_loss}',
            'take_profit': f'✅ Take Profit: {self.take_profit}',
            'timestamp': self.created_at.strftime('%Y-%m-%d %H:%M:%S')
        }
