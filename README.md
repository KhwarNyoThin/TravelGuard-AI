TravelGuard AI
Course: Generative AI (417621-001)

TravelGuard AI is a conversational travel assistant that generates personalized itineraries and replans existing itineraries based on user-reported disruptions, such as bad weather and attraction closures.
1. Requirements
- Python 3.11
- Google Gemini API key
- Internet connection
- Langflow, Streamlit, Pydantic, Requests and python-dotenv (installed through requirements.txt)

2. Installation
Download or clone the repository and open a terminal in the project directory.

2.1 Create a virtual environment:
    python -m venv .venv

2.2 Activate it on macOS/Linux:
    source .venv/bin/activate
    On Windows:
    .venv\Scripts\Activate.ps1

2.3 Install dependencies:
    pip install -r requirements.txt

3. Configuration
3.1 Configure the local Langflow username and password. Add required information in .env file.
    .env example
    LLM_API_KEY="LLM API key"
    LANGFLOW_AUTO_LOGIN=false
    LANGFLOW_SUPERUSER="your_langflow_user_name"
    LANGFLOW_SUPERUSER_PASSWORD="your_langflow_pwd"
    DO_NOT_TRACK=true


3.2 Start Langflow from the project root: macOS
    export PYTHONPATH="$PWD:$PYTHONPATH"
    langflow run --env-file .env

    Windows:
    $env:PYTHONPATH = "$PWD;$env:PYTHONPATH"
    langflow run --env-file .env
    
3.3 Open http://localhost:7860 and:
  - Import the Coordinator, Planning and Replanning workflow JSON files from workflows/.
  - Configure a valid Gemini API key in each workflow and ensure the selected model is available.
  - Generate a Langflow API key and obtain the IDs of the imported workflows.
  - Update the following variables in .env:
    
    LANGFLOW_BASE_URL=http://127.0.0.1:7860
    LANGFLOW_API_KEY=your_langflow_api_key
    COORDINATOR_FLOW_ID=your_coordinator_flow_id
    PLANNING_FLOW_ID=your_planning_flow_id
    REPLANNING_FLOW_ID=your_replanning_flow_id
    Do not share or commit the populated .env file.

4. Run the Application
Keep Langflow running. Open a second terminal in the project directory, activate the same virtual environment, and run:
streamlit run app.py
Open http://localhost:8501.

