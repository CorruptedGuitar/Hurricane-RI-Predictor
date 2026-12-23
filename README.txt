Hurricane RI Predictor
Keep app.py, requirements.txt, hurricane_ri_models.joblib and .streamlit/config.toml together. Deploy app.py on Streamlit Community Cloud with Python 3.11.
Enter a storm center place and click Find storm center. The geocoder supplies coordinates to the models. Offshore points may not be searchable; a coastal place is only an approximation, not the actual storm center. Search text is sent to OpenStreetMap Nominatim.
Educational demo only, not an official forecast. Only load trusted model files.
