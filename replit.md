# Trading Signals Dashboard

## Overview

A Flask-based web application for creating and displaying trading signals with live price monitoring and automated Telegram notifications. The system allows users to create trade signals with stop loss and multiple take profit levels, automatically monitors live prices using TwelveData API, and sends customizable notifications to Telegram channels when targets are hit. This is an MVP implementation using in-memory storage for simplicity.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Backend Architecture
- **Framework**: Flask web framework with Python
- **Application Structure**: Modular design with separate files for routes, models, forms, and main application
- **Session Management**: Flask sessions with configurable secret key
- **Proxy Support**: ProxyFix middleware for deployment behind reverse proxies
- **Error Handling**: Built-in Flask error handling with flash messages

### Frontend Architecture
- **Template Engine**: Jinja2 templating with Flask
- **UI Framework**: Bootstrap 5 with Replit dark theme
- **Icons**: Font Awesome for consistent iconography
- **Responsive Design**: Mobile-first responsive layout
- **Styling**: Custom CSS for trading-specific UI components

### Data Storage
- **Storage Type**: In-memory Python list (MVP approach)
- **Data Model**: TradeSignal class with properties for trading pairs, stop loss, three take profit levels, and monitoring status
- **Data Persistence**: Session-based (data lost on server restart)
- **Live Monitoring**: Background thread system for continuous price monitoring

### Live Price Monitoring
- **API Integration**: TwelveData API for real-time forex/commodity price data
- **Background Processing**: Multi-threaded monitoring system running independently
- **Target Detection**: Automatic detection when Stop Loss or Take Profit levels are hit
- **Notification System**: Telegram integration for instant alerts via pyTelegramBotAPI

### Form Handling
- **Validation**: Flask-WTF with WTForms for server-side validation
- **Input Types**: Specialized fields for decimal precision (5 decimal places for forex)
- **User Experience**: Real-time validation feedback with Bootstrap styling

### Application Flow
- **Route Structure**: RESTful-style routes for viewing and creating signals
- **Navigation**: Bootstrap navbar with intuitive navigation
- **Display Logic**: Newest signals first with formatted trading information

## External Dependencies

### Python Packages
- **Flask**: Core web framework
- **Flask-WTF**: Form handling and CSRF protection
- **WTForms**: Form validation and rendering
- **Werkzeug**: WSGI utilities and proxy support
- **pyTelegramBotAPI**: Telegram bot integration for notifications
- **requests**: HTTP client for TwelveData API integration
- **threading**: Background monitoring processes

### Frontend Libraries
- **Bootstrap 5**: UI framework with Replit dark theme customization
- **Font Awesome 6.4.0**: Icon library for trading-related icons

### Development Tools
- **Logging**: Python logging for debugging
- **Debug Mode**: Flask development server with hot reload

### Deployment Considerations
- **Host Configuration**: Configured for 0.0.0.0 to accept external connections
- **Port**: Default port 5000 for Flask development
- **Environment Variables**: SESSION_SECRET for production security