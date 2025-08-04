import os
import time
import threading
import requests
import telebot
import logging
from datetime import datetime
from typing import Dict, List, Optional

# Set up logging
logger = logging.getLogger(__name__)

class PriceMonitor:
    """
    Live price monitoring system using TwelveData API
    """
    
    def __init__(self):
        self.api_key = os.environ.get('TWELVEDATA_API_KEY')
        self.bot_token = os.environ.get('TELEGRAM_BOT_TOKEN')
        self.channel_username = os.environ.get('TELEGRAM_CHANNEL_USERNAME')
        
        # Log missing environment variables but don't raise error
        missing_vars = []
        if not self.api_key:
            missing_vars.append('TWELVEDATA_API_KEY')
        if not self.bot_token:
            missing_vars.append('TELEGRAM_BOT_TOKEN')
        if not self.channel_username:
            missing_vars.append('TELEGRAM_CHANNEL_USERNAME')
        
        if missing_vars:
            logger.warning(f"Missing environment variables: {', '.join(missing_vars)}. Some features will be disabled.")
        
        self.bot = telebot.TeleBot(self.bot_token) if self.bot_token else None
        self.monitoring = False
        self.monitored_signals = {}
        self.monitor_thread = None
        
        # Default message templates (customizable)
        self.message_templates = {
            'tp1_hit': "🎯 **Take Profit 1 HIT!** 🎯\n\n📈 Pair: {pair}\n💰 TP1 Price: {tp1}\n📊 Current Price: {current_price}\n\nCongratulations! 🎉",
            'tp2_hit': "🎯 **Take Profit 2 HIT!** 🎯\n\n📈 Pair: {pair}\n💰 TP2 Price: {tp2}\n📊 Current Price: {current_price}\n\nExcellent progress! 🚀",
            'tp3_hit': "🎯 **Take Profit 3 HIT!** 🎯\n\n📈 Pair: {pair}\n💰 TP3 Price: {tp3}\n📊 Current Price: {current_price}\n\nFull target achieved! 🏆",
            'sl_hit': "🛑 **Stop Loss HIT** 🛑\n\n📈 Pair: {pair}\n❌ SL Price: {sl}\n📊 Current Price: {current_price}\n\nTrade closed. Better luck next time! 💪"
        }
    
    def get_live_price(self, symbol: str) -> Optional[float]:
        """
        Fetch live price from TwelveData API
        """
        if not self.api_key:
            logger.warning("TwelveData API key not configured, returning None")
            return None
            
        try:
            url = f"https://api.twelvedata.com/price"
            params = {
                'symbol': symbol,
                'apikey': self.api_key
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            if 'price' in data:
                return float(data['price'])
            else:
                logger.error(f"No price data for {symbol}: {data}")
                return None
                
        except Exception as e:
            logger.error(f"Error fetching price for {symbol}: {e}")
            return None
    
    def send_telegram_message(self, message: str, reply_to_message_id: Optional[int] = None):
        """
        Send message to Telegram channel, optionally as a reply
        """
        try:
            if self.bot and self.channel_username:
                sent_message = self.bot.send_message(
                    chat_id=self.channel_username,
                    text=message,
                    parse_mode='Markdown',
                    reply_to_message_id=reply_to_message_id
                )
                logger.info(f"Message sent to {self.channel_username}")
                return sent_message.message_id
            else:
                logger.warning("Bot or channel username not configured, message not sent")
                return None
        except Exception as e:
            logger.error(f"Error sending Telegram message: {e}")
            return None
    
    def add_signal_to_monitor(self, signal):
        """
        Add a trade signal to monitoring list
        """
        signal_id = signal.id
        self.monitored_signals[signal_id] = {
            'signal': signal,
            'tp1_hit': False,
            'tp2_hit': False,
            'tp3_hit': False,
            'sl_hit': False,
            'active': True
        }
        
        logger.info(f"Added signal {signal_id} ({signal.pair}) to monitoring")
        
        # Start monitoring if not already running
        if not self.monitoring:
            self.start_monitoring()
    
    def remove_signal_from_monitor(self, signal_id: int):
        """
        Remove a signal from monitoring
        """
        if signal_id in self.monitored_signals:
            del self.monitored_signals[signal_id]
            logger.info(f"Removed signal {signal_id} from monitoring")
    
    def check_signal_targets(self, signal_data: Dict):
        """
        Check if any targets have been hit for a signal
        """
        signal = signal_data['signal']
        current_price = self.get_live_price(signal.pair)
        
        if current_price is None:
            return
        
        # Check Take Profit levels
        if not signal_data['tp1_hit'] and current_price >= signal.take_profit_1:
            message = self.message_templates['tp1_hit'].format(
                pair=signal.pair,
                tp1=signal.take_profit_1,
                current_price=current_price
            )
            self.send_telegram_message(message, reply_to_message_id=signal.telegram_message_id)
            signal_data['tp1_hit'] = True
            signal.tp1_hit = True
            logger.info(f"TP1 hit for {signal.pair} at {current_price}")
        
        if not signal_data['tp2_hit'] and current_price >= signal.take_profit_2:
            message = self.message_templates['tp2_hit'].format(
                pair=signal.pair,
                tp2=signal.take_profit_2,
                current_price=current_price
            )
            self.send_telegram_message(message, reply_to_message_id=signal.telegram_message_id)
            signal_data['tp2_hit'] = True
            signal.tp2_hit = True
            logger.info(f"TP2 hit for {signal.pair} at {current_price}")
        
        if not signal_data['tp3_hit'] and current_price >= signal.take_profit_3:
            message = self.message_templates['tp3_hit'].format(
                pair=signal.pair,
                tp3=signal.take_profit_3,
                current_price=current_price
            )
            self.send_telegram_message(message, reply_to_message_id=signal.telegram_message_id)
            signal_data['tp3_hit'] = True
            signal.tp3_hit = True
            logger.info(f"TP3 hit for {signal.pair} at {current_price}")
        
        # Check Stop Loss
        if not signal_data['sl_hit'] and current_price <= signal.stop_loss:
            message = self.message_templates['sl_hit'].format(
                pair=signal.pair,
                sl=signal.stop_loss,
                current_price=current_price
            )
            self.send_telegram_message(message, reply_to_message_id=signal.telegram_message_id)
            signal_data['sl_hit'] = True
            signal.sl_hit = True
            signal_data['active'] = False  # Deactivate signal after SL hit
            logger.info(f"SL hit for {signal.pair} at {current_price}")
        
        # Deactivate signal if all TPs hit
        if signal_data['tp1_hit'] and signal_data['tp2_hit'] and signal_data['tp3_hit']:
            signal_data['active'] = False
            logger.info(f"All TPs hit for {signal.pair}, deactivating signal")
    
    def monitoring_loop(self):
        """
        Main monitoring loop that runs in background thread
        """
        logger.info("Price monitoring started")
        
        while self.monitoring:
            try:
                # Check each active signal
                active_signals = {k: v for k, v in self.monitored_signals.items() if v['active']}
                
                if not active_signals:
                    time.sleep(30)  # Wait longer if no active signals
                    continue
                
                for signal_id, signal_data in active_signals.items():
                    self.check_signal_targets(signal_data)
                    time.sleep(2)  # Small delay between signals to avoid rate limiting
                
                # Remove inactive signals
                self.monitored_signals = {k: v for k, v in self.monitored_signals.items() if v['active']}
                
                # Wait before next monitoring cycle (adjust based on API limits)
                time.sleep(60)  # Check every minute
                
            except Exception as e:
                logger.error(f"Error in monitoring loop: {e}")
                time.sleep(30)  # Wait before retrying
    
    def start_monitoring(self):
        """
        Start the background monitoring thread
        """
        if not self.monitoring:
            self.monitoring = True
            self.monitor_thread = threading.Thread(target=self.monitoring_loop, daemon=True)
            self.monitor_thread.start()
            logger.info("Price monitoring thread started")
    
    def stop_monitoring(self):
        """
        Stop the background monitoring
        """
        self.monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=5)
        logger.info("Price monitoring stopped")
    
    def update_message_template(self, template_name: str, new_template: str):
        """
        Update a message template
        """
        if template_name in self.message_templates:
            self.message_templates[template_name] = new_template
            logger.info(f"Updated message template: {template_name}")
        else:
            logger.error(f"Unknown template name: {template_name}")
    
    def get_monitoring_status(self) -> Dict:
        """
        Get current monitoring status
        """
        active_count = len([s for s in self.monitored_signals.values() if s['active']])
        return {
            'monitoring': self.monitoring,
            'total_signals': len(self.monitored_signals),
            'active_signals': active_count,
            'signals': self.monitored_signals
        }

# Global price monitor instance
price_monitor = PriceMonitor()