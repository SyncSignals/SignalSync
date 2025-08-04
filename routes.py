from flask import render_template, request, redirect, url_for, flash
from app import app, trade_signals
from forms import TradeSignalForm
from models import TradeSignal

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
            stop_loss=float(form.stop_loss.data) if form.stop_loss.data else 0.0,
            take_profit_1=float(form.take_profit_1.data) if form.take_profit_1.data else 0.0,
            take_profit_2=float(form.take_profit_2.data) if form.take_profit_2.data else 0.0,
            take_profit_3=float(form.take_profit_3.data) if form.take_profit_3.data else 0.0
        )
        
        # Add to in-memory storage
        trade_signals.append(signal)
        
        flash(f'Trade signal for {signal.pair} posted successfully!', 'success')
        return redirect(url_for('index'))
    
    # If form has errors, flash them
    if form.errors:
        for field, errors in form.errors.items():
            for error in errors:
                flash(f'{field.replace("_", " ").title()}: {error}', 'danger')
    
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

@app.errorhandler(404)
def page_not_found(e):
    """Handle 404 errors"""
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_server_error(e):
    """Handle 500 errors"""
    return render_template('500.html'), 500
