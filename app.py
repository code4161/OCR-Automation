from scripts.dataExtractor import DataExtractor
from flask import Flask, jsonify, request, g, make_response
from flask_restx import Api, Resource, Namespace
import os
import sys
from utils import DBConnection
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Load environment variables from .env file
from dotenv import load_dotenv
load_dotenv()

extractor = DataExtractor()


app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET')

api = Api(
		app,
		version="1.0",
		title="Transform API",
		description="Swagger documentation for the key transform API",
		doc="/swagger"
)

# Create a namespace for OCR endpoints
dataExtractionNamespace = Namespace('extractdata', description=' Extract data from PDF invoice', path="/api")

api.add_namespace(dataExtractionNamespace)

upload_parser = dataExtractionNamespace.parser()
upload_parser.add_argument(
		'file',
		location='files',
		type='file',
		required=True,
		help='PDF file to extract data'
)

# Database
mongo_uri = os.getenv('MONGO_URI')
mongo_db_name = os.getenv('MONGO_DB_NAME')
mongo_collection_name = os.getenv('MONGO_COLLECTION_NAME')

# Mongo
db = DBConnection(mongo_uri, mongo_db_name, mongo_collection_name)

# Store the db connection in Flask's g object
@app.before_request
def before_request():
    g.db = db

@dataExtractionNamespace.route('/extract')
class AnalyseData(Resource):
		@dataExtractionNamespace.expect(upload_parser)
		@dataExtractionNamespace.doc(description="Extracted data from invoice and save to DB")
		def post(self):
				try:
					file = request.files['file']
					if not file.filename.endswith('.pdf'):
							return make_response(jsonify({'status': "ERROR", 'data': 'Invalid file type. Please upload a PDF.'}), 400)
					# Extract invoice data
					extracted_data = extractor.process_file(file)
					
					return jsonify({
							'status': 'SUCCESS',
							'data': extracted_data
					})
				
				except Exception as e:
						return jsonify({
							'status': 'ERROR',
							'data': e
					})


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
