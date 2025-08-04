from flask_wtf import FlaskForm
from wtforms import StringField, DecimalField, SubmitField
from wtforms.validators import DataRequired, NumberRange, Regexp, Length

class TradeSignalForm(FlaskForm):
    """
    Form for creating new trade signals
    """
    pair = StringField(
        'Trading Pair',
        validators=[
            DataRequired(message='Trading pair is required'),
            Length(min=6, max=10, message='Trading pair must be 6-10 characters'),
            Regexp(r'^[A-Za-z]{6,10}$', message='Trading pair must contain only letters (e.g., XAUUSD)')
        ],
        render_kw={
            'placeholder': 'e.g., XAUUSD, EURUSD, GBPJPY',
            'class': 'form-control'
        }
    )
    
    entry_price = DecimalField(
        'Entry Price',
        validators=[
            DataRequired(message='Entry price is required'),
            NumberRange(min=0.00001, message='Entry price must be greater than 0')
        ],
        places=5,
        render_kw={
            'placeholder': 'e.g., 1.12345',
            'class': 'form-control',
            'step': '0.00001'
        }
    )
    
    stop_loss = DecimalField(
        'Stop Loss',
        validators=[
            DataRequired(message='Stop loss is required'),
            NumberRange(min=0.00001, message='Stop loss must be greater than 0')
        ],
        places=5,
        render_kw={
            'placeholder': 'e.g., 1.12000',
            'class': 'form-control',
            'step': '0.00001'
        }
    )
    
    take_profit = DecimalField(
        'Take Profit',
        validators=[
            DataRequired(message='Take profit is required'),
            NumberRange(min=0.00001, message='Take profit must be greater than 0')
        ],
        places=5,
        render_kw={
            'placeholder': 'e.g., 1.13000',
            'class': 'form-control',
            'step': '0.00001'
        }
    )
    
    submit = SubmitField(
        'Post Trade Signal',
        render_kw={'class': 'btn btn-primary btn-lg w-100'}
    )
    
    def validate(self, **kwargs):
        """Custom validation to ensure trading logic makes sense"""
        rv = FlaskForm.validate(self, **kwargs)
        if not rv:
            return False
        
        # Additional validation logic can be added here
        # For example, checking if stop loss and take profit make sense relative to entry
        # This would depend on whether it's a buy or sell signal
        
        return True
