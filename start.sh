echo "Starting Beerdle API..."
beerdle_api_venv\Scripts\activate
pip install -r requirements.txt
echo "Installing dependencies..."
echo "Starting server..."
uvicorn src.main:app --reload