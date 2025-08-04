import logging
from flask import render_template, request, redirect, url_for, flash, jsonify
from app import app, trade_signals
from forms import TradeSignalForm
from models import TradeSignal
from price_monitor import price_monitor

logger = logging.getLogger(__name__)

@app.route('/')
def index():
    """
    Home page displaying all trade signals
    """
    # Convert trade signals to formatted data for display
    formatted_signals = []
    for signal in reversed(trade_signals):  # Show newest first
        formatted_signals.append(signal.format_signal())
    
    return render_template('index.html', signals=formatted_signals)

@app.route('/new-trade', methods=['GET', 'POST'])
def new_trade():
    """
    Create a new trade signal
    """
    form = TradeSignalForm()
    
    if form.validate_on_submit():
        # Create new trade signal
        signal = TradeSignal(
            pair=form.pair.data,
            trade_type=form.trade_type.data,
            stop_loss=float(form.stop_loss.data) if form.stop_loss.data else 0.0,
            take_profit_1=float(form.take_profit_1.data) if form.take_profit_1.data else 0.0,
            take_profit_2=float(form.take_profit_2.data) if form.take_profit_2.data else 0.0,
            take_profit_3=float(form.take_profit_3.data) if form.take_profit_3.data else 0.0
        )
        
        # Add to in-memory storage
        trade_signals.append(signal)
        
        # Send initial Telegram notification and capture message ID
        try:
            signal_data = signal.format_signal()
            initial_message = f"{signal_data['title']}\n\n{signal_data['pair']}\n{signal_data['trade_type']}\n{signal_data['stop_loss']}\n{signal_data['take_profit_1']}\n{signal_data['take_profit_2']}\n{signal_data['take_profit_3']}"
            
            message_id = price_monitor.send_telegram_message(initial_message)
            if message_id:
                signal.telegram_message_id = message_id
                logger.info(f"Initial Telegram message sent for {signal.pair}, message ID: {message_id}")
        except Exception as e:
            logger.error(f"Failed to send initial Telegram message: {e}")
        
        # Start monitoring this signal
        try:
            price_monitor.add_signal_to_monitor(signal)
            signal.monitoring_active = True
            flash(f'Trade signal for {signal.pair} posted and monitoring started!', 'success')
        except Exception as e:
            flash(f'Trade signal posted but monitoring failed: {str(e)}', 'warning')
        
        return redirect(url_for('index'))
    
    # If form has errors, flash them
    if form.errors:
        for field, errors in form.errors.items():
            for error in errors:
                field_name = str(field).replace("_", " ").title()
                flash(f'{field_name}: {error}', 'danger')
    
    return render_template('new_trade.html', form=form)

@app.route('/signal/<int:signal_id>')
def view_signal(signal_id):
    """
    View individual signal details
    """
    signal = None
    for s in trade_signals:
        if s.id == signal_id:
            signal = s
            break
    
    if not signal:
        flash('Signal not found', 'danger')
        return redirect(url_for('index'))
    
    return render_template('view_signal.html', signal=signal.format_signal())

@app.route('/monitoring')
def monitoring_dashboard():
    """
    Monitoring dashboard page
    """
    status = price_monitor.get_monitoring_status()
    return render_template('monitoring.html', status=status)

@app.route('/api/monitoring/status')
def api_monitoring_status():
    """
    API endpoint for monitoring status
    """
    return jsonify(price_monitor.get_monitoring_status())

@app.route('/api/monitoring/toggle/<int:signal_id>', methods=['POST'])
def api_toggle_monitoring(signal_id):
    """
    Toggle monitoring for a specific signal
    """
    signal = None
    for s in trade_signals:
        if s.id == signal_id:
            signal = s
            break
    
    if not signal:
        return jsonify({'error': 'Signal not found'}), 404
    
    if signal.monitoring_active:
        price_monitor.remove_signal_from_monitor(signal_id)
        signal.monitoring_active = False
        message = f'Monitoring stopped for {signal.pair}'
    else:
        try:
            price_monitor.add_signal_to_monitor(signal)
            signal.monitoring_active = True
            message = f'Monitoring started for {signal.pair}'
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    return jsonify({'message': message, 'monitoring_active': signal.monitoring_active})

@app.route('/api/monitoring/messages', methods=['GET', 'POST'])
def api_message_templates():
    """
    Get or update message templates
    """
    if request.method == 'GET':
        return jsonify(price_monitor.message_templates)
    
    elif request.method == 'POST':
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        for template_name, template_text in data.items():
            price_monitor.update_message_template(template_name, template_text)
        
        return jsonify({'message': 'Templates updated successfully'})
    
    # Fallback return for any other method (should not happen due to route definition)
    return jsonify({'error': 'Method not allowed'}), 405

@app.errorhandler(404)
def page_not_found(e):
    """Handle 404 errors"""
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_server_error(e):
    """Handle 500 errors"""
    return render_template('500.html'), 500
