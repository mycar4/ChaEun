# Overview

This is a Korean chatbot web application that simulates conversations with "차은수" (Cha Eun-soo), a fictional 2nd-year student at Seoul Arts High School majoring in Stage Design. The chatbot is designed to discuss the student's artwork, particularly focusing on a piece titled "모든 가치의 전복 (Transvaluation of All Values)" inspired by Nietzschean philosophy. The application provides an interactive chat interface where users can engage with the AI persona to learn about stage design, the student's artistic philosophy, and their creative work.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Frontend Architecture
- **Technology Stack**: Pure HTML, CSS, and JavaScript with no frontend framework
- **UI Framework**: Tailwind CSS for rapid styling with custom CSS variables for consistent theming
- **Design Pattern**: Single-page application with real-time chat interface
- **Responsive Design**: Mobile-first approach with flexible layout containers
- **Asset Management**: Static files served through Flask's built-in static file handling

## Backend Architecture
- **Framework**: Flask (Python) with minimal dependencies for lightweight operation
- **Architecture Pattern**: Simple request-response model with RESTful API design
- **Error Handling**: Comprehensive try-catch blocks with user-friendly error messages in Korean
- **Logging**: Built-in Python logging for debugging and monitoring
- **CORS**: Enabled for potential frontend separation or API access

## API Structure
- **Main Routes**:
  - `GET /` - Serves the main chat interface
  - `POST /chat` - Processes chat messages and returns AI responses
- **Request Format**: JSON payload with message field
- **Response Format**: JSON with response content and status indicators
- **Error Responses**: Structured error messages with appropriate HTTP status codes

## AI Integration
- **Service**: Google Gemini 2.5 Flash model for natural language generation
- **Persona System**: Detailed system prompt defining the character's background, personality, and knowledge base
- **Configuration**: Customizable temperature and token limits for response generation
- **Fallback Handling**: Graceful error handling when AI service is unavailable

# External Dependencies

## AI/ML Services
- **Google Gemini API**: Primary AI service for generating contextual responses as the student persona
- **API Authentication**: Environment variable-based API key management

## Frontend Libraries
- **Tailwind CSS**: CDN-delivered utility-first CSS framework for styling
- **Google Fonts**: Noto Sans KR font family for Korean typography
- **Font Awesome**: Icon library for UI elements and visual enhancements

## Python Packages
- **Flask**: Core web framework for backend services
- **Flask-CORS**: Cross-origin resource sharing support
- **google-genai**: Official Google Gemini API client library

## Environment Configuration
- **Environment Variables**: 
  - `GEMINI_API_KEY`: Authentication for Google Gemini API
  - `SESSION_SECRET`: Flask session security key
- **Development Settings**: Debug mode enabled with hot reload functionality
- **Hosting Configuration**: Configured for 0.0.0.0 host binding on port 5000

## Asset Dependencies
- **Static Assets**: CSS and JavaScript files served locally
- **External Images**: Google Cloud Storage integration for artwork images
- **Font Resources**: Google Fonts CDN for Korean language support