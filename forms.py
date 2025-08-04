from flask_wtf import FlaskForm
from wtforms import StringField, DecimalField, SubmitField, RadioField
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
    
    trade_type = RadioField(
        'Trade Type',
        choices=[('buy', 'BUY'), ('sell', 'SELL')],
        validators=[DataRequired(message='Please select BUY or SELL')],
        default='buy'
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
    
    take_profit_1 = DecimalField(
        'Take Profit 1',
        validators=[
            DataRequired(message='Take profit 1 is required'),
            NumberRange(min=0.00001, message='Take profit 1 must be greater than 0')
        ],
        places=5,
        render_kw={
            'placeholder': 'e.g., 1.13000',
            'class': 'form-control',
            'step': '0.00001'
        }
    )
    
    take_profit_2 = DecimalField(
        'Take Profit 2',
        validators=[
            DataRequired(message='Take profit 2 is required'),
            NumberRange(min=0.00001, message='Take profit 2 must be greater than 0')
        ],
        places=5,
        render_kw={
            'placeholder': 'e.g., 1.13500',
            'class': 'form-control',
            'step': '0.00001'
        }
    )
    
    take_profit_3 = DecimalField(
        'Take Profit 3',
        validators=[
            DataRequired(message='Take profit 3 is required'),
            NumberRange(min=0.00001, message='Take profit 3 must be greater than 0')
        ],
        places=5,
        render_kw={
            'placeholder': 'e.g., 1.14000',
            'class': 'form-control',
            'step': '0.00001'
        }
    )
    
    submit = SubmitField(
        'Post Trade Signal',
        render_kw={'class': 'btn btn-primary btn-lg w-100'}
    )
    
    def validate(self, extra_validators=None):
        """Custom validation to ensure trading logic makes sense"""
        rv = FlaskForm.validate(self, extra_validators)
        if not rv:
            return False
        
        # Additional validation logic can be added here
        # For example, checking if take profit levels are in proper order
        
        return True
