# Cybersecurity Virtual Assistant

A Django-based cybersecurity awareness and training platform developed as a Final Year Project. The application provides educational content, a chatbot assistant, encryption/decryption tools, and security-related modules to help users learn about common web vulnerabilities and safe digital practices.

## Features

- Cybersecurity awareness pages and educational content
- Interactive chatbot assistant for guidance and Q&A
- Encryption and decryption tool demonstrations
- Vulnerability and penetration testing learning modules
- User authentication and role-based access flow
- Responsive frontend with Bootstrap-based templates

## Tech Stack

- Python 3.10+
- Django 5.x
- SQLite (default development database)
- Bootstrap and custom static assets
- OpenAI, LangChain, and related AI libraries
- OpenCV, NumPy, Pillow, and Cryptography for multimedia and security utilities

## Project Structure

- Project/ - Django project settings and routing
- work/ - main application logic, views, models, and forms
- templates/ - HTML templates for the web UI
- static/ - frontend CSS, JavaScript, and media assets
- code_fles/ - supporting scripts and data-processing modules
- cybersecurity_data/ - sample datasets and content files

## Installation

1. Clone the repository
2. Create and activate a virtual environment
3. Install dependencies:

   pip install -r requirements.txt

4. Apply database migrations:

   python manage.py migrate

5. Run the development server:

   python manage.py runserver

## Usage

Open the local server in your browser and explore the educational modules, chatbot, and encryption tools.

## Notes

This project is intended for educational and awareness purposes. Some modules may require additional API configuration or environment variables depending on your deployment setup.

## License

This project is for academic and demonstration purposes.
