# Financial Assistance Chatbot

This project is a Streamlit-based chatbot application designed to assist users with financial queries. It loads data, analyzes user input, and provides responses using an LLM (Large Language Model) backend.

## Features
- Chatbot interface with real-time status messages (e.g., "Generating response", "Analyzing query")
- Chat input disabled while waiting for bot response
- Green border for chat messages
- Logout button positioned at the extreme right
- Well-commented code for easy understanding

## Setup Instructions

1. **Clone the repository:**
   ```bash
   git clone <your-repo-url>
   cd imobilothon-financial-assistance
   ```

2. **Create and activate a Python 3 virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip3 install -r requirements.txt
   ```

4. **Run the Streamlit app:**
   ```bash
   streamlit run app.py
   ```

## File Structure
- `app.py`: Main Streamlit application
- `chatbot.py`: Chatbot logic and LLM integration
- `data_filter.py`: Data filtering utilities
- `llm.py`: LLM backend functions
- `login.py`: User authentication
- `BudgetAnalyzerSet_Expanded.csv`, `users.csv`: Data files
- `requirements.txt`: Python dependencies
- `README.md`: Project documentation


## Dummy Users for Login
    Below are the dummy user credentials that can be used to log in to the system:

    username    password
   
    salesadmin  password123 
    itadmin     password123 
    hradmin     assword123 

    
## License
MIT License
